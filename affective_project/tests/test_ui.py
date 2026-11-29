"""Tests for the local 3D VAD test window (engine/ui)."""
import csv
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from engine.ui.server import STATIC, UiError, Workbench, make_server

ROOT = Path(__file__).resolve().parent.parent


def _fixture_ratings(folder):
    """A tiny rater file for conversation P4 (fixture values, not real ratings)."""
    path = Path(folder) / "R99.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("rater_id", "msg_id", "valence", "arousal", "dominance", "label", "action", "comment"))
        writer.writerow(("R99", "P4-01", 5, 5, 5, "neutral", "ANSWER", ""))
        writer.writerow(("R99", "P4-03", 9, 1, 9, "joy", "CLOSE_POSITIVE", ""))
    return folder


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.workbench = Workbench(ratings_dir=_fixture_ratings(self.folder.name))

    def tearDown(self):
        self.folder.cleanup()

    def test_meta_lists_prototypes_scenarios_and_rated_conversations(self):
        meta = self.workbench.meta()
        self.assertEqual(set(meta["prototypes"]), {
            "neutral", "calm", "joy", "anger", "frustration", "fear", "sadness"})
        self.assertEqual(len(meta["scenarios"]), 8)
        self.assertEqual([item["id"] for item in meta["conversations"]], ["P4"])
        self.assertEqual(meta["raters"], ["R99"])

    def test_process_returns_everything_the_window_draws(self):
        turn = self.workbench.process("This is so frustrating, nothing works!")
        for key in ("valence", "activity", "dominance", "confidence", "label",
                    "action", "reply", "flags", "rule", "reason", "state", "evidence"):
            self.assertIn(key, turn)
        self.assertLess(turn["valence"], 0)
        self.assertTrue(turn["evidence"])

    def test_conversation_memory_and_reset(self):
        self.workbench.process("I'm really annoyed, my refund hasn't come through!")
        second = self.workbench.process("ok")
        self.assertLess(second["state"]["valence"], 0)
        self.workbench.reset()
        fresh = self.workbench.process("ok")
        self.assertEqual(fresh["state"]["neg_streak"], 0)

    def test_rejects_unknown_audio_and_overlong_text(self):
        with self.assertRaises(UiError):
            self.workbench.process("hello", audio="../../secret.wav")
        with self.assertRaises(UiError):
            self.workbench.process("x" * 5001)

    def test_known_audio_clip_is_accepted(self):
        turn = self.workbench.process("Where is my parcel?", audio="calm_clean.wav")
        self.assertEqual(turn["audio"], "calm_clean.wav")

    def test_play_scenario_replays_every_turn_from_a_fresh_start(self):
        result = self.workbench.play_scenario("practice/P2_disappointed_customer")
        self.assertEqual(len(result["turns"]), 3)
        self.assertTrue(all(t["action"] == "ANSWER_EMPATHIC" for t in result["turns"]))
        with self.assertRaises(UiError):
            self.workbench.play_scenario("../../etc/passwd")

    def test_compare_attaches_the_human_rating_to_each_rated_turn(self):
        result = self.workbench.compare("P4")
        self.assertEqual(len(result["turns"]), 3)
        first, second, third = result["turns"]
        self.assertEqual(first["human"]["valence"], 0.0)
        self.assertNotIn("human", second)
        self.assertEqual(third["human"]["valence"], 1.0)
        self.assertEqual(third["human"]["label"], "joy")
        with self.assertRaises(UiError):
            self.workbench.compare("NOPE")


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.server = make_server(0, Workbench(ratings_dir=_fixture_ratings(cls.folder.name)))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.folder.cleanup()

    def _get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=5) as response:
            return response.status, response.read()

    def _post(self, path, payload):
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_listens_only_on_this_computer(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_serves_the_page_and_the_api(self):
        status, body = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn(b'<canvas id="graph"', body)
        status, body = self._get("/api/meta")
        self.assertEqual(len(json.loads(body.decode("utf-8"))["prototypes"]), 7)
        status, turn = self._post("/api/process", {"text": "Thank you, that solved it!"})
        self.assertEqual(status, 200)
        self.assertGreater(turn["valence"], 0)

    def test_bad_requests_get_clear_errors(self):
        status, payload = self._post("/api/process", {"text": "hi", "audio": "nope.wav"})
        self.assertEqual(status, 400)
        self.assertIn("Unknown audio", payload["error"])
        status, payload = self._post("/api/unknown", {})
        self.assertEqual(status, 404)


class OfflineAndScopeTests(unittest.TestCase):
    def test_page_loads_nothing_from_the_internet(self):
        page = (STATIC / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)

    def test_ui_never_reads_the_notes_folder(self):
        for path in (ROOT / "engine" / "ui").rglob("*"):
            if path.suffix in (".py", ".html"):
                self.assertNotIn("affective_project_notes", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
