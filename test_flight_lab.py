"""运行 py -m unittest -v，无需另装测试库。"""
import math
import unittest
from random import Random

import flight_lab as f


class Components(unittest.TestCase):
    def test_mix_round_trip_and_limits(self):
        rng = Random(8)
        for _ in range(300):
            base = rng.random()
            delta = [rng.uniform(-1, 1) for _ in range(3)]
            motors, scale = f.mix(base, *delta)
            self.assertTrue(all(0 <= v <= 1 for v in motors))
            self.assertTrue(0 <= scale <= 1)
            self.assertAlmostEqual(sum(motors) / 4, base)
            for actual, request in zip(f.unmix(motors), delta):
                self.assertAlmostEqual(actual, scale * request)

    def test_roll_sign(self):
        (fr, rr, rl, fl), scale = f.mix(0.5, 0.1, 0, 0)
        self.assertEqual(scale, 1)
        self.assertTrue(min(fl, rl) > max(fr, rr))
        body = f.Body(0.5)
        body.advance((fr, rr, rl, fl), 0)
        self.assertGreater(body.rate[0], 0)
        self.assertAlmostEqual(body.rate[1], 0)
        self.assertAlmostEqual(body.rate[2], 0)

    def test_accel_reference(self):
        r, p = map(math.radians, (7, -3))
        accel = (-math.sin(p), math.sin(r)*math.cos(p), math.cos(r)*math.cos(p))
        tilt = (0, 0)
        for _ in range(800):
            tilt = f.estimate(tilt, (0, 0, 0), accel, True)
        self.assertAlmostEqual(tilt[0], 7, places=3)
        self.assertAlmostEqual(tilt[1], -3, places=3)

    def test_invalid_measurement(self):
        for bad in (float("nan"), float("inf"), -float("inf")):
            with self.assertRaises(f.BadSample):
                f.estimate((0, 0), (0, 0, bad), (0, 0, 1), True)
        with self.assertRaises(f.BadSample):
            f.estimate((0, 0), (0, 0, 0), (0, 0, 0), True)

    def test_no_derivative_kick(self):
        pid = f.RatePID(0, 0, 1)
        pid.output(0, 0)
        self.assertEqual(pid.output(50, 0), 0)

    def test_integral_freeze_and_bound(self):
        pid = f.RatePID(0, 1, 0)
        pid.integrate(1, False)
        first = pid.integral
        pid.integrate(60, True)
        self.assertEqual(pid.integral, first)
        pid.integrate(60, False)
        self.assertAlmostEqual(pid.integral, 0.1)
        pid.integrate(-60, False)
        self.assertAlmostEqual(pid.integral, -0.1)


class ClosedLoop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {key: f.simulate(key) for key in f.CASES}

    def test_baseline_tracking(self):
        run = self.runs["normal"]
        self.assertFalse(run.stop)
        self.assertEqual(len(run.rows), 1600)
        self.assertLess(run.measures()["track"], 2.0)
        self.assertLess(run.measures()["estimate"], 0.3)
        row = run.rows[round(3 / f.DT)]
        self.assertAlmostEqual(row["roll"], 10.0, delta=0.5)
        self.assertAlmostEqual(row["pitch"], -6.0, delta=0.5)
        self.assertAlmostEqual(row["yaw_rate"], 0.0, delta=0.2)
        self.assertLess(abs(run.rows[-1]["roll"]), 0.5)

    def test_determinism(self):
        self.assertEqual(self.runs["normal"].rows, f.simulate().rows)
        self.assertNotEqual(self.runs["normal"].rows, f.simulate(seed=8).rows)

    def test_limited_authority_and_slow_response(self):
        base = self.runs["normal"].measures()
        self.assertGreater(self.runs["limit"].measures()["limited"], base["limited"] + 0.5)
        self.assertGreater(self.runs["slow"].measures()["track"], base["track"])

    def test_gust_and_recovery(self):
        gust = self.runs["gust"].rows
        nominal = self.runs["normal"].rows
        diff = lambda t: abs(gust[round(t / f.DT)]["roll"] - nominal[round(t / f.DT)]["roll"])
        self.assertAlmostEqual(diff(3.0), 0)
        self.assertGreater(diff(3.35), 1.0)
        self.assertLess(diff(3.95), 0.5)

    def test_unobserved_bias(self):
        drift = self.runs["drift"].rows[-1]
        self.assertLess(abs(drift["estimate"]), 0.05)
        self.assertLess(drift["roll"], -5.0)

    def test_fault_stop(self):
        fault = self.runs["fault"]
        self.assertTrue(fault.stop)
        self.assertEqual(len(fault.rows), 640)
        self.assertEqual(self.runs["normal"].rows[:640], fault.rows)
        self.assertTrue(all(math.isfinite(n) for r in fault.rows for n in r.values()))


if __name__ == "__main__":
    unittest.main()
