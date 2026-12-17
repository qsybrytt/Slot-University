"""Same workflow as test_system, with HTTP replaced by direct calls."""
import unittest
from unittest.mock import patch
from contextlib import ExitStack
import os
import tempfile
import json
import test_system
import booking
from server import handle
from reception import parse


def route(url, data, headers=None):
    role, action = url.split("/")
    status, result = handle(role, "/" + action, json.dumps(data).encode(),
                            (headers or {}).get("X-Team-Key", ""))
    if status != 200:
        raise AssertionError(result)
    return result


class Local(test_system.System):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        tmp = stack.enter_context(tempfile.TemporaryDirectory())
        stack.enter_context(patch.dict(os.environ, DB_PATH=tmp+"/demo.db", TEAM_KEY="demo", CORE_URL="core"))
        stack.enter_context(patch("reception.post", route))
        stack.enter_context(patch("test_system.post", route))
        booking.init()
        self.manager, self.web = "manager", "web"
        day = test_system.datetime.now().date() + test_system.timedelta(days=1)
        while day.weekday() >= 5:
            day += test_system.timedelta(days=1)
        self.slot = dict(customer="Bryan", date=str(day), time="14:00")

    def test_spanish(self):
        self.assertEqual(parse(dict(customer="Bryan", message="mañana a las 2 PM"))[0]["time"], "14:00")

    def test_wrong_key(self):
        self.assertEqual(handle("core", "/list", b"{}", "wrong")[0], 403)


if __name__ == "__main__":
    unittest.main()
