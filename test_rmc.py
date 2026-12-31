"""合成示例覆盖解析、拒收、边界和混合流。"""
import io
import json
from contextlib import redirect_stdout
import unittest
from unittest.mock import patch

from rmc import EXAMPLE, EXAMPLE_BODY, Fix, checksum, main, parse


def frame(body):
    return "$" + body + "*" + checksum(body)


def change(**edits):
    fields = EXAMPLE_BODY.split(",")
    for key, value in edits.items():
        fields[int(key[1:])] = value
    return frame(",".join(fields))


class TestRMC(unittest.TestCase):
    def test_synthetic_golden_frame(self):
        line = "$GNRMC,120000.000,A,1230.0000,N,04515.0000,E,0.0,0.0,010100,,,A*76"
        self.assertEqual(line, EXAMPLE)
        self.assertEqual(parse(line + "\r\n"), Fix("GN", "120000.000", "010100", 12.5, 45.25))

    def test_south_west(self):
        fix = parse(change(f4="S", f6="W"))
        self.assertEqual(fix.latitude_deg, -12.5)
        self.assertEqual(fix.longitude_deg, -45.25)

    def test_boundary(self):
        fix = parse(change(f3="9000.000", f5="18000.000"))
        self.assertEqual((fix.latitude_deg, fix.longitude_deg), (90, 180))
        self.assertEqual(parse(change(f3="0000", f5="00000")).longitude_deg, 0)

    def test_older_field_count(self):
        line = frame("GPRMC,000000,A,0030,N,00030,E,,,290200,,")
        self.assertEqual(parse(line), Fix("GP", "000000", "290200", 0.5, 0.5))

    def test_bad_frame(self):
        for line in ["", EXAMPLE[:-1], EXAMPLE[1:], EXAMPLE + "*AA",
                     EXAMPLE.replace("1230", "1231"), frame("GNRMC,120000,A"),
                     frame("X" * 151), change(f0="GNGGA"), change(f0="GNRMC$")]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse(line)

    def test_unavailable(self):
        for line in [change(f2="V"), change(f2=""), change(f12="N")]:
            with self.assertRaisesRegex(ValueError, "定位无效"):
                parse(line)

    def test_coordinate_format(self):
        for line in [change(f3="123"), change(f5="1234"), change(f3=""),
                     change(f4="E"), change(f4="NS"), change(f6="N"),
                     change(f5="0000x"), change(f3="-230.00")]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse(line)

    def test_out_of_range(self):
        for line in [change(f3="9000.001"), change(f3="9100.0"), change(f3="1260"),
                     change(f5="18000.001"), change(f5="04560.0"), change(f5="18100.0")]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse(line)

    def test_bad_time_or_date(self):
        for line in [change(f1="240000"), change(f1="126000"), change(f1="120060"),
                     change(f1=""), change(f9="290201"), change(f9="310400"), change(f9="1111")]:
            with self.subTest(line=line), self.assertRaises(ValueError):
                parse(line)

    def test_stream_does_not_reuse_a_fix(self):
        buffer = io.StringIO()
        source = io.StringIO("\n".join([EXAMPLE, change(f2="V"), change(f6="W")]))
        with patch("sys.stdin", source), patch("sys.argv", ["rmc.py", "--stdin"]), redirect_stdout(buffer):
            status = main()
        rows = [json.loads(x) for x in buffer.getvalue().splitlines()]
        self.assertEqual(status, 1)
        self.assertEqual(rows[0]["longitude_deg"], 45.25)
        self.assertEqual(rows[1], {"line": 2, "error": "定位无效"})
        self.assertEqual(rows[2]["longitude_deg"], -45.25)


if __name__ == "__main__":
    unittest.main()
