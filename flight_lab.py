"""四旋翼小角度姿态闭环实验。只在内存里计算虚拟推力，无硬件接口。

Python 3.10+ 标准库。从 simulate() 开始读，先理解一步，再看整条曲线。
所有增益、时间常数和噪声都是教学假设，不来自原项目实测。
"""
import argparse
import csv
import json
from dataclasses import dataclass
from math import atan2, cos, degrees, exp, hypot, isfinite, radians, sin, sqrt
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
DT = 0.005             # 200 Hz，步长单位秒
DURATION = 8.0
SEED = 2025
CASES = {
    "normal": ("阶跃跟踪", 1.02, "1 秒时给横滚一个 10° 的目标。先看左右推力如何分开，再看角度如何跟上。"),
    "slow": ("减小增益", 1.45, "把姿态外环增益降至基准的四分之一。对照灰线，看看响应速度有何变化。"),
    "gust": ("阵风扰动", 3.35, "3.00 至 3.35 秒给机体一个额外的滚转力矩。目标没变，为什么左右推力又分开了？"),
    "drift": ("仅用陀螺仪", 7.60, "关闭加速度计校正，保留同样的陀螺零偏。估计值和机体真值能一起回零吗？"),
    "limit": ("推力受限", 1.05, "将总推力基准从 0.50 提到 0.95。四路差动可用的余量变小，比较初始斜率和限幅时长。"),
    "fault": ("测量故障", 3.20, "3.20 秒注入一个无效陀螺读数。实验立即中止，后续区域没有数据，不能当成姿态归零。"),
}


def bound(x, lo, hi):
    return min(hi, max(lo, x))


class Body:
    """近水平、小角度、各轴解耦的虚拟机体。控制器看不到真实角度或角速度。"""
    def __init__(self, base):
        self.angle = [0.0, 0.0, 0.0]   # 横滚、俯仰、偏航，单位 °
        self.rate = [0.0, 0.0, 0.0]    # 单位 °/s，近似为欧拉角导数
        self.thrust = [base] * 4        # 虚拟执行器的实际推力，归一化

    def read_imu(self, rng):
        roll, pitch = map(radians, self.angle[:2])
        # 把静止时的比力反向，模拟指向地面的重力方向，单位 g。
        gravity = (-sin(pitch), sin(roll) * cos(pitch), cos(roll) * cos(pitch))
        accel = tuple(v + rng.gauss(0, 0.008) for v in gravity)
        bias = (0.65, -0.25, 0.12)      # 故意留一点残余零偏，便于观察漂移
        gyro = tuple(v + b + rng.gauss(0, 0.10) for v, b in zip(self.rate, bias))
        return gyro, accel

    def advance(self, command, gust):
        lag = 1 - exp(-DT / 0.035)      # 一阶滞后，时间常数 35 ms
        for i in range(4):
            self.thrust[i] += lag * (command[i] - self.thrust[i])
        r, p, y = unmix(self.thrust)
        # 力矩 / 转动惯量等效为角加速度增益，另加线性阻尼。
        acceleration = (1800 * r + gust, 1800 * p, 700 * y)
        for i in range(3):
            self.rate[i] += (acceleration[i] - 1.8 * self.rate[i]) * DT
            self.angle[i] += self.rate[i] * DT


class BadSample(ValueError):
    """中止本轮教学实验，绝不把无效读数当作零。"""


def estimate(last, gyro, accel, correct):
    """先积分，再用重力方向缓慢纠偏。简化模型初始姿态已知为水平。"""
    if not all(isfinite(v) for v in (*gyro, *accel)) or hypot(*accel) < 1e-6:
        raise BadSample("IMU 样本无效")
    x, y, z = accel
    tilt = (degrees(atan2(y, z)), degrees(atan2(-x, hypot(y, z))))
    alpha = 0.32 / (0.32 + DT) if correct else 1.0
    return tuple(alpha * (last[i] + gyro[i] * DT) + (1 - alpha) * tilt[i]
                 for i in range(2))


class RatePID:
    """角速度内环。微分只作用于测量值，避免目标阶跃触发微分尖峰。"""
    def __init__(self, kp, ki, kd):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = 0.0             # 存储乘过 Ki 的积分贡献
        self.previous = None
        self.slope = 0.0

    def output(self, error, measured):
        if self.previous is not None:
            derivative = (measured - self.previous) / DT
            self.slope += DT / (0.025 + DT) * (derivative - self.slope)
        self.previous = measured
        return self.kp * error + self.integral - self.kd * self.slope

    def integrate(self, error, limited):
        if not limited:                 # 教学用保守策略，任一通道受限则冻结所有积分
            self.integral = bound(self.integral + self.ki * error * DT, -0.10, 0.10)


def mix(base, r, p, y):
    """X 架，俯视顺序为右前、右后、左后、左前。按相同比例缩小差动。"""
    delta = (-r + p + y, -r - p - y, r - p + y, r + p - y)
    scale = 1.0
    for v in delta:
        if v > 0:
            scale = min(scale, (1 - base) / v)
        elif v < 0:
            scale = min(scale, -base / v)
    return tuple(bound(base + scale * v, 0, 1) for v in delta), scale


def unmix(m):
    fr, rr, rl, fl = m
    return ((-fr - rr + rl + fl) / 4, (fr - rr - rl + fl) / 4,
            (fr - rr + rl - fl) / 4)


class Controller:
    def __init__(self, base, gain, correct):
        self.base, self.gain, self.correct = base, gain, correct
        self.tilt = (0.0, 0.0)
        self.pids = [RatePID(0.011, 0.010, 0.00019) for _ in range(2)]
        self.pids.append(RatePID(0.015, 0.007, 0.00016))

    def step(self, target, gyro, accel):
        self.tilt = estimate(self.tilt, gyro, accel, self.correct)
        # 两个角度外环 P，外加偏航角速度目标 0。没有绝对航向观测。
        desired = [bound(self.gain * (a - b), -70, 70)
                   for a, b in zip(target, self.tilt)] + [0.0]
        errors = [a - b for a, b in zip(desired, gyro)]
        delta = [pid.output(e, w) for pid, e, w in zip(self.pids, errors, gyro)]
        command, scale = mix(self.base, *delta)
        for pid, e in zip(self.pids, errors):
            pid.integrate(e, scale < 1)
        return command, desired, scale


@dataclass
class Run:
    rows: list
    stop: str

    def measures(self):
        def rms(key):
            return sqrt(sum((v[key] - v["roll"]) ** 2 for v in self.rows) / len(self.rows))
        limited = sum(v["scale"] < 1 for v in self.rows)
        return {"track": rms("target"), "estimate": rms("estimate"),
                "limited": limited * DT}


def simulate(case="normal", gain=5.0, seed=SEED):
    """模型真值与估计值只在记录区同时出现。反馈只读取带噪声的模拟传感器。"""
    if case not in CASES or not isfinite(gain) or not 0 < gain <= 12:
        raise ValueError("请检查实验名和增益，允许 0 < gain ≤ 12")
    base = 0.95 if case == "limit" else 0.50
    body, rng = Body(base), Random(seed)
    control = Controller(base, gain / 4 if case == "slow" else gain, case != "drift")
    rows = []
    for n in range(round(DURATION / DT)):
        t = n * DT
        target = (10.0 if 1 <= t < 4 else 0.0, -6.0 if 2 <= t < 5 else 0.0)
        gust = 180.0 if case == "gust" and 3 <= t < 3.35 else 0.0
        gyro, accel = body.read_imu(rng)
        if case == "fault" and n == round(3.2 / DT):
            gyro = (float("nan"), gyro[1], gyro[2])
        try:
            u, desired, scale = control.step(target, gyro, accel)
        except BadSample as err:
            return Run(rows, f"{t:.2f} 秒中止 · {err}")
        rows.append(dict(t=t, target=target[0], roll=body.angle[0], estimate=control.tilt[0],
                         pitch_target=target[1], pitch=body.angle[1], pitch_est=control.tilt[1],
                         rate_ref=desired[0], gyro=gyro[0], yaw_rate=body.rate[2],
                         fr=u[0], rr=u[1], rl=u[2], fl=u[3], scale=scale, gust=gust))
        body.advance(u, gust)            # 施加本拍命令，得到下一拍机体状态
    return Run(rows, "")


def save_dashboard(gain, seed):
    data = {"dt": DT, "duration": DURATION, "gain": gain, "seed": seed, "cases": {}}
    for name, (title, seek, tip) in CASES.items():
        run = simulate(name, gain, seed)
        # 回放保留每个 5 ms 采样点，仅显示数据做舍入。统计使用原始浮点值。
        data["cases"][name] = dict(title=title, seek=seek, tip=tip, stop=run.stop,
            stats=run.measures(), series={key: [round(row[key], 5) for row in run.rows]
                for key in ("target", "roll", "estimate", "rate_ref", "gyro",
                            "fr", "rr", "rl", "fl", "scale")})
    source = (HERE / "dashboard.tpl").read_text(encoding="utf-8")
    packed = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    page = HERE / "attitude.html"
    page.write_text(source.replace("__EXPERIMENT_DATA__", packed), encoding="utf-8", newline="\n")
    print(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, default="normal", help="终端和 CSV 的实验")
    parser.add_argument("--gain", type=float, default=5, help="外环基准增益，范围 (0,12]")
    parser.add_argument("--seed", type=int, default=SEED, help="噪声种子")
    parser.add_argument("--csv", type=Path, help="新建 CSV 文件，已存在时停止")
    parser.add_argument("--html", action="store_true", help="用当前参数刷新全部回放")
    args = parser.parse_args()
    if not 0 < args.gain <= 12:
        parser.error("增益范围为 (0,12]")
    run = simulate(args.case, args.gain, args.seed)
    print(args.case, len(run.rows), "samples", run.stop)
    print("roll RMS {track:.3f} deg | estimate RMS {estimate:.3f} deg | limited {limited:.3f} s"
          .format(**run.measures()))
    if args.csv:
        with args.csv.open("x", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=run.rows[0])
            writer.writeheader()
            writer.writerows(run.rows)
    if args.html:
        save_dashboard(args.gain, args.seed)


if __name__ == "__main__":
    main()
