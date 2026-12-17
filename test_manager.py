import unittest
from datetime import datetime
from manager import check, Invalid


class ManagerTests(unittest.TestCase):
    def ask(self, time="16:30", date="2030-01-04", busy=()):
        return check(dict(customer="Bryan", date=date, time=time), set(busy), datetime(2030, 1, 1))

    def test_open(self):
        self.assertTrue(self.ask()["available"])

    def test_conflict_and_weekend(self):
        result = self.ask(busy=["2030-01-04 16:30", "2030-01-07 09:00"])
        self.assertEqual(result["reason"], "taken")
        self.assertEqual(result["alternatives"][0], "2030-01-07 09:30")

    def test_closed(self):
        for t in ["08:30", "17:00"]:
            self.assertEqual(self.ask(t)["reason"], "closed")
        self.assertFalse(self.ask(date="2030-01-05")["available"])

    def test_invalid(self):
        for t in ["17:15", "24:00", "abc"]:
            with self.assertRaises(Invalid):
                self.ask(t)
        for day in ["2029-12-31", "2030-02-30", "2031-01-01"]:
            with self.assertRaises(Invalid):
                self.ask(date=day)


if __name__ == "__main__":
    unittest.main()
