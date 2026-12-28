import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import owl

MODEL = "tiny:test"
TAGS = {"models": [{"name": MODEL, "digest": "example"}]}


def reply(output):
    return {"message": {"content": json.dumps(output)}, "done": True,
            "eval_count": 10, "eval_duration": 500_000_000}


class Toolkit(unittest.TestCase):
    def test_size(self):
        self.assertAlmostEqual(owl.weights(8, 4), 3.72529, places=5)
        for args in [(0, 4), (7, 0), (float("nan"), 8)]:
            with self.assertRaises(ValueError):
                owl.weights(*args)

    def test_validation(self):
        for invalid in [[], {}, {"owner": 1, "due": None},
                        {"owner": "Jo", "due": None, "more": 1},
                        {"owner": None, "due": "Friday"},
                        {"owner": "Ron", "due": None}]:
            with self.assertRaises(ValueError):
                owl.validate(invalid, "Jo will close by Friday.")

    def test_complete_replay(self):
        notes = owl.read("notes.json")
        replies = owl.read("replay.json")
        self.assertEqual(len(notes), 12)
        self.assertEqual([x["id"] for x in notes], [x["id"] for x in replies])
        with redirect_stdout(io.StringIO()) as out, patch("owl.call") as request:
            self.assertEqual(owl.benchmark(), 0)
            request.assert_not_called()
        self.assertIn("match 8 | invented 1 | missed 1 | owner 1 | deadline 1 | error 0", out.getvalue())
        self.assertIn("515 ms (n=11)", out.getvalue())

    @patch("owl.call", return_value=TAGS)
    def test_local_inventory(self, call):
        self.assertEqual(owl.installed(MODEL), "example")
        for model in ["absent", "example:cloud"]:
            with self.assertRaises(ValueError):
                owl.installed(model)
        call.return_value = {"models": [dict(TAGS["models"][0], remote_host="elsewhere")]}
        with self.assertRaises(ValueError):
            owl.installed(MODEL)

    @patch("owl.call")
    def test_speed_and_prompt(self, call):
        case = owl.read("notes.json")[0]
        call.return_value = reply(case["expected"])
        row = owl.extract(MODEL, case["note"])
        self.assertEqual(row["tokens_s"], 20)
        payload = call.call_args.args[1]
        self.assertEqual(payload["messages"][-1]["content"], case["note"])
        self.assertFalse(payload["stream"])
        self.assertNotIn("expected", payload)

    @patch("owl.call")
    def test_truncation(self, call):
        call.return_value = dict(reply({"owner": None, "due": None}), done_reason="length")
        with self.assertRaises(ValueError):
            owl.extract(MODEL, "Anything?")

    @patch("owl.call")
    def test_invalid_is_an_error(self, call):
        cases = owl.read("notes.json")
        responses = [reply(x["expected"]) for x in cases]
        responses[2] = reply({"wrong": "shape"})
        call.side_effect = [TAGS] + responses
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(owl.benchmark(MODEL), 2)
        self.assertIn("match 11", out.getvalue())
        self.assertIn("error 1", out.getvalue())

    @patch("owl.http.client.HTTPConnection")
    def test_no_redirects(self, conn):
        conn.return_value.getresponse.return_value.status = 302
        with self.assertRaises(ValueError):
            owl.call("tags")
        conn.assert_called_once_with("127.0.0.1", 11434, timeout=120)
        conn.return_value.close.assert_called_once()
