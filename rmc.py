"""解析单条 NMEA RMC 常用定位字段，默认运行人工构造的示例。Python 3.10+。"""
import argparse
from dataclasses import asdict, dataclass
from datetime import date
import json
import re
import sys


# 只接受显式的 $ ... *HH 帧。教学版把载荷上限设为 150 个可打印 ASCII 字符。
FRAME = re.compile(r"\$([\x20-\x23\x25-\x29\x2b-\x7e]{1,150})\*([0-9A-Fa-f]{2})")
UTC = re.compile(r"([01][0-9]|2[0-3])[0-5][0-9][0-5][0-9](\.[0-9]+)?")
EXAMPLE_BODY = "GNRMC,120000.000,A,1230.0000,N,04515.0000,E,0.0,0.0,010100,,,A"


@dataclass(frozen=True)
class Fix:
    talker: str
    utc: str
    date_ddmmyy: str
    latitude_deg: float
    longitude_deg: float


def checksum(body: str) -> str:
    """从 $ 后第一个字符到 * 前最后一个字符，逐字节异或。"""
    value = 0
    for byte in body.encode("ascii"):
        value ^= byte
    return f"{value:02X}"


EXAMPLE = "$" + EXAMPLE_BODY + "*" + checksum(EXAMPLE_BODY)


def coordinate(text: str, side: str, latitude: bool) -> float:
    """纬度采用 ddmm.mmmm，经度采用 dddmm.mmmm，南纬和西经取负。"""
    places, limit, hemispheres = (2, 90, ("N", "S")) if latitude else (3, 180, ("E", "W"))
    if side not in hemispheres:
        raise ValueError("方向标识无效")
    if not re.fullmatch(rf"[0-9]{{{places + 2}}}(\.[0-9]+)?", text):
        raise ValueError("度分字段格式无效")
    degrees = int(text[:places])
    minutes = float(text[places:])
    if minutes >= 60 or degrees > limit or (degrees == limit and minutes > 0):
        raise ValueError("坐标越界或分值不小于 60")
    result = degrees + minutes / 60
    return -result if side in ("S", "W") else result


def parse(sentence: str) -> Fix:
    """返回当前位置。无效时抛出 ValueError，不保存或复用上一帧。"""
    match = FRAME.fullmatch(sentence.strip())
    if not match or checksum(match[1]) != match[2].upper():
        raise ValueError("报文不完整或校验错误")
    fields = match[1].split(",")
    if len(fields) < 10 or not re.fullmatch("[A-Z]{2}RMC", fields[0]):
        raise ValueError("需要完整的 RMC 定位字段")
    if fields[2] != "A" or (len(fields) > 12 and fields[12] == "N"):
        raise ValueError("定位无效")
    if not UTC.fullmatch(fields[1]):
        raise ValueError("UTC 时间无效")
    stamp = fields[9]
    if not re.fullmatch("[0-9]{6}", stamp):
        raise ValueError("日期格式须为 ddmmyy")
    # 约定 2000–2099 年范围，仅用于检查每月天数，输出仍保留原始两位年份。
    try:
        date(2000 + int(stamp[4:]), int(stamp[2:4]), int(stamp[:2]))
    except ValueError as exc:
        raise ValueError("日期无效") from exc
    return Fix(
        talker=fields[0][:2],
        utc=fields[1],
        date_ddmmyy=stamp,
        latitude_deg=coordinate(fields[3], fields[4], True),
        longitude_deg=coordinate(fields[5], fields[6], False),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stdin", action="store_true", help="逐行读入 RMC，逐行输出 JSON")
    args = parser.parse_args()
    lines = sys.stdin if args.stdin else [EXAMPLE]
    failed = False
    for number, line in enumerate(lines, 1):
        try:
            result = asdict(parse(line))
        except ValueError as error:
            result = {"line": number, "error": str(error)}
            failed = True
        print(json.dumps(result, ensure_ascii=False))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
