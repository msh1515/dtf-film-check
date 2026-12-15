from io import StringIO
import unittest
from check import HERE, evaluate


class FilmCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (HERE / "measurements.csv").read_text(encoding="utf-8")

    def run_data(self, text):
        return list(evaluate(StringIO(text)))

    def test_original(self):
        rows = self.run_data(self.text)
        self.assertEqual([row[5] for row in rows], ["46.00", "43.33", "44.67", "50.00", "35.33", "44.33"])
        self.assertEqual([row[6] for row in rows], ["54.00", "56.67", "55.33", "50.00", "64.67", "55.67"])
        self.assertTrue(all(row[7:] == ("true", "true") for row in rows))

    def test_boundaries(self):
        self.assertEqual(self.run_data(self.text.replace("1.30", "3.00"))[1][6:], ("0.00", "true", "false"))
        self.assertEqual(self.run_data(self.text.replace("1.30", "3.30"))[1][6:], ("-10.00", "false", "false"))
        self.assertEqual(self.run_data(self.text.replace("1.30", "1.50001"))[1][8], "false")

    def test_high_precision_margin(self):
        text = self.text.replace("1.30", "999999999999999999", 1).replace("3.00", "0.000000000001", 1)
        self.assertEqual(self.run_data(text)[1][6], "-99999999999999999899999999999900.00")

    def test_invalid(self):
        for old, new in [("0.69", "NaN"), ("1.30", "0.21"), ("0.67", "-0.1"), ("3.00", "0"),
                         ("2026-12-14", "2026-12-13"), ("CMY wΔCh", "K wΔL*"), ("0.53", ""),
                         ("0.53", "0,53"), ("1.33", "=2+2")]:
            with self.subTest(value=new), self.assertRaises(ValueError):
                self.run_data(self.text.replace(old, new, 1))
        with self.assertRaises(ValueError):
            self.run_data("\n".join(self.text.splitlines()[:-1]))


if __name__ == "__main__":
    unittest.main()

