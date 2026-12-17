import unittest
import tempfile
import os
import threading
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from contextlib import ExitStack
import booking
from server import make_server
from reception import post


class System(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        tmp = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(patch.dict(os.environ, DB_PATH=tmp+"/test.db", TEAM_KEY="demo"))
        booking.init()
        for role in ["core", "web", "manager"]:
            http = make_server(role, "127.0.0.1", 0)
            threading.Thread(target=http.serve_forever, daemon=True).start()
            stack.callback(http.server_close)
            stack.callback(http.shutdown)
            url = "http://127.0.0.1:" + str(http.server_port)
            if role == "core":
                os.environ["CORE_URL"] = url
            elif role == "web":
                self.web = url
            else:
                self.manager = url
        day = datetime.now().date() + timedelta(days=1)
        while day.weekday() >= 5:
            day += timedelta(days=1)
        self.slot = dict(customer="Bryan", date=str(day), time="14:00")

    def test_flow(self):
        slot = self.slot
        self.assertTrue(post(self.manager+"/check", slot, {"X-Team-Key":"demo"})["available"])
        result = post(self.web+"/chat", dict(customer="Bryan", message=slot["date"]+" at 2 PM"))
        self.assertEqual(result["time"], "14:00")
        self.assertEqual(post(self.web+"/list", {})["rows"], [])
        with ThreadPoolExecutor(2) as pool:
            replies = list(pool.map(lambda name: post(self.web+"/book", dict(slot, customer=name)),
                                    ["Bryan", "Alex"]))
        self.assertEqual(sorted(r["reason"] for r in replies), ["available", "taken"])
        rows = post(self.web+"/list", {})["rows"]
        self.assertEqual(len(rows), 1)
        ident = rows[0]["id"]
        other = post(self.web+"/book", dict(slot, time="15:00"))
        self.assertFalse(post(self.web+"/reschedule", dict(slot,id=ident,time="15:00"))["available"])
        self.assertEqual(post(self.web+"/list", {})["rows"][0]["time"], "14:00")
        post(self.web+"/cancel", {"id":other["id"]})
        self.assertEqual(post(self.web+"/reschedule", dict(slot,id=ident,time="15:00"))["id"], ident)
        self.assertTrue(post(self.web+"/check", slot)["available"])


if __name__ == "__main__":
    unittest.main()
