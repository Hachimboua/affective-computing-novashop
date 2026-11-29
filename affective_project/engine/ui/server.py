"""Local 3D VAD test window for the engine.

Run from the project folder (``affective_project``):

    py -3.12 -m engine.ui            # opens http://127.0.0.1:8765 in the browser
    py -3.12 -m engine.ui --port 9000 --no-browser

The window runs entirely on this computer: the server only listens on
127.0.0.1, uses the Python standard library, and the page loads nothing from
the internet. It talks to the same ``Engine`` that the kit harness uses, so
what you see here is exactly what the evaluation and the scenarios see.

Besides free chat, it can replay the kit scenarios and compare the engine with
the human SAM ratings in ``engine/evaluation/ratings`` (averaged over raters).
"""
import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from engine import config
from engine.engine import Engine
from engine.evaluation import evaluate

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
STATIC = HERE / "static"
SCENARIOS_DIR = PROJECT / "scenarios"
AUDIO_DIR = PROJECT / "assets" / "audio"
DEFAULT_PORT = 8765
MAX_TEXT_LENGTH = 5000

LABEL_COLOURS = {
    "anger": "#d62728",
    "frustration": "#ff7f0e",
    "fear": "#9467bd",
    "sadness": "#1f77b4",
    "calm": "#17becf",
    "joy": "#2ca02c",
    "neutral": "#7f7f7f",
}


class UiError(ValueError):
    """A request the window cannot serve; shown to the user as a message."""


def _turn(text, result, audio=None):
    """Keep the parts of an engine result that the window draws or lists."""
    details = result.get("details") or {}
    return {
        "text": text,
        "audio": audio,
        "valence": result.get("valence"),
        "activity": result.get("activity"),
        "dominance": result.get("dominance"),
        "confidence": result.get("confidence"),
        "label": result.get("label"),
        "action": result.get("action"),
        "reply": result.get("reply"),
        "flags": sorted(result.get("flags") or []),
        "rule": details.get("rule"),
        "reason": details.get("reason"),
        "language": details.get("lang"),
        "intent": details.get("intent"),
        "text_only": details.get("text"),
        "voice": details.get("voice"),
        "state": details.get("state"),
        "second_label": details.get("second_label"),
        "sarcasm": details.get("sarcasm"),
        # [term, valence, activity, dominance, ...] for the words that counted
        "evidence": details.get("evidence") or [],
    }


class Workbench(object):
    """Everything the window can ask for, independent of HTTP (easy to test)."""

    def __init__(
        self,
        scenarios_dir=SCENARIOS_DIR,
        audio_dir=AUDIO_DIR,
        messages_path=evaluate.DEFAULT_MESSAGES,
        ratings_dir=evaluate.DEFAULT_RATINGS,
    ):
        self.scenarios_dir = Path(scenarios_dir)
        self.audio_dir = Path(audio_dir)
        self.messages_path = Path(messages_path)
        self.ratings_dir = Path(ratings_dir)
        self.engine = Engine()
        self.engine.reset()
        self.lock = threading.Lock()

    # ------------------------------------------------------------ catalogues
    def audio_files(self):
        if not self.audio_dir.is_dir():
            return []
        return sorted(path.name for path in self.audio_dir.glob("*.wav"))

    def scenarios(self):
        items = []
        for path in sorted(self.scenarios_dir.glob("*/*.json")):
            with path.open("r", encoding="utf-8") as stream:
                data = json.load(stream)
            items.append(
                {
                    "id": "%s/%s" % (path.parent.name, path.stem),
                    "title": data.get("title") or path.stem,
                    "expected": data.get("expected_behavior") or "",
                    "turns": len(data.get("messages") or []),
                }
            )
        return items

    def _messages(self):
        if not self.messages_path.exists():
            return []
        return evaluate.load_messages(self.messages_path)

    def _gold(self):
        return evaluate.build_gold(evaluate.load_ratings(self.ratings_dir))

    def rated_conversations(self):
        gold = self._gold()
        grouped = {}
        for message in self._messages():
            grouped.setdefault(message["conversation_id"], []).append(message)
        items = []
        for conversation_id in sorted(grouped):
            messages = grouped[conversation_id]
            rated = sum(1 for message in messages if message["msg_id"] in gold)
            if rated:
                items.append(
                    {
                        "id": conversation_id,
                        "split": messages[0]["split"],
                        "turns": len(messages),
                        "rated": rated,
                    }
                )
        return items

    def meta(self):
        raters = sorted({row["rater_id"] for row in evaluate.load_ratings(self.ratings_dir)})
        return {
            "prototypes": {
                label: list(point) for label, point in config.LABEL_PROTOTYPES.items()
            },
            "colours": LABEL_COLOURS,
            "audio": self.audio_files(),
            "scenarios": self.scenarios(),
            "conversations": self.rated_conversations(),
            "raters": raters,
        }

    # --------------------------------------------------------------- actions
    def _audio_path(self, name):
        if not name:
            return None
        if name not in self.audio_files():
            raise UiError("Unknown audio file: %s" % name)
        return str(self.audio_dir / name)

    def reset(self):
        with self.lock:
            self.engine.reset()
        return {"ok": True}

    def process(self, text, audio=None):
        text = "" if text is None else str(text)
        if len(text) > MAX_TEXT_LENGTH:
            raise UiError("Messages longer than %d characters are not accepted here." % MAX_TEXT_LENGTH)
        audio_path = self._audio_path(audio)
        with self.lock:
            result = self.engine.process(text, audio_path=audio_path)
        return _turn(text, result, audio or None)

    def _scenario_path(self, scenario_id):
        for item in self.scenarios():
            if item["id"] == scenario_id:
                folder, stem = scenario_id.split("/", 1)
                return self.scenarios_dir / folder / ("%s.json" % stem)
        raise UiError("Unknown scenario: %s" % scenario_id)

    def play_scenario(self, scenario_id):
        path = self._scenario_path(scenario_id)
        with path.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
        turns = []
        with self.lock:
            self.engine.reset()
            for message in data.get("messages") or []:
                audio = message.get("audio")
                audio_name = Path(audio).name if audio else None
                audio_path = None
                if audio_name and audio_name in self.audio_files():
                    audio_path = str(self.audio_dir / audio_name)
                result = self.engine.process(message.get("text", ""), audio_path=audio_path)
                turns.append(_turn(message.get("text", ""), result, audio_name))
        return {
            "id": scenario_id,
            "title": data.get("title") or scenario_id,
            "expected": data.get("expected_behavior") or "",
            "turns": turns,
        }

    def compare(self, conversation_id):
        gold = self._gold()
        messages = sorted(
            (m for m in self._messages() if m["conversation_id"] == conversation_id),
            key=lambda m: int(m["turn"]),
        )
        if not messages:
            raise UiError("Unknown conversation: %s" % conversation_id)
        turns = []
        with self.lock:
            self.engine.reset()
            for message in messages:
                turn = _turn(message["text"], self.engine.process(message["text"]))
                turn["msg_id"] = message["msg_id"]
                human = gold.get(message["msg_id"])
                if human:
                    turn["human"] = {
                        "valence": round(human["valence"], 3),
                        "activity": round(human["activity"], 3),
                        "dominance": round(human["dominance"], 3),
                        "label": human["label"],
                        "action": human["action"],
                        "raters": human["raters"],
                    }
                turns.append(turn)
        return {
            "id": conversation_id,
            "split": messages[0]["split"],
            "turns": turns,
        }


def _make_handler(workbench):
    class Handler(BaseHTTPRequestHandler):
        server_version = "NovaShopVAD/1.0"

        def log_message(self, format, *args):  # keep the console quiet
            return

        def _send(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send(status, body, "application/json; charset=utf-8")

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                body = (STATIC / "index.html").read_bytes()
                self._send(200, body, "text/html; charset=utf-8")
            elif path == "/api/meta":
                self._guarded(workbench.meta)
            elif path == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
            else:
                self._json(404, {"error": "Not found"})

        def do_POST(self):
            path = self.path.split("?", 1)[0]
            try:
                length = int(self.headers.get("Content-Length") or 0)
                if length > 100000:
                    raise UiError("Request too large.")
                raw = self.rfile.read(length) if length else b"{}"
                payload = json.loads(raw.decode("utf-8") or "{}")
                if not isinstance(payload, dict):
                    raise UiError("Expected a JSON object.")
            except (ValueError, UnicodeDecodeError) as error:
                self._json(400, {"error": str(error) or "Bad request"})
                return
            routes = {
                "/api/reset": lambda: workbench.reset(),
                "/api/process": lambda: workbench.process(payload.get("text"), payload.get("audio")),
                "/api/scenario": lambda: workbench.play_scenario(str(payload.get("id", ""))),
                "/api/compare": lambda: workbench.compare(str(payload.get("id", ""))),
            }
            if path not in routes:
                self._json(404, {"error": "Not found"})
                return
            self._guarded(routes[path])

        def _guarded(self, action):
            try:
                self._json(200, action())
            except UiError as error:
                self._json(400, {"error": str(error)})
            except ValueError as error:  # e.g. a malformed ratings file
                self._json(400, {"error": str(error)})

    return Handler


def make_server(port=DEFAULT_PORT, workbench=None):
    """Create the local server (bound to 127.0.0.1 only)."""
    workbench = workbench or Workbench()
    return ThreadingHTTPServer(("127.0.0.1", port), _make_handler(workbench))


def main(argv=None):
    parser = argparse.ArgumentParser(description="3D VAD test window for the engine.")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    args = parser.parse_args(argv)
    try:
        server = make_server(args.port)
    except OSError:
        server = make_server(0)  # the default port is busy: let the system pick one
    url = "http://127.0.0.1:%d/" % server.server_address[1]
    print("3D VAD window running at %s" % url)
    print("Press Ctrl+C here to stop it.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
