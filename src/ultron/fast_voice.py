"""Local streaming German recognition for unambiguous read-only screen queries.

No grammar is forced; low-confidence or non-exact utterances use Whisper.
The optional Vosk model is installed outside the source tree.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)


def load_model(path: Path):
    if not path.is_dir():
        return None
    try:
        from vosk import Model, SetLogLevel
        SetLogLevel(-1)
        return Model(str(path))
    except Exception as exc:
        log.warning("Fast speech unavailable: %s", type(exc).__name__)
        return None


def screen_question(result: dict) -> str | None:
    from ultron.server import fiona_tools
    text = str(result.get("text", "")).strip()
    words = result.get("result") or []
    if not words or not text:
        return None
    confs = [float(word.get("conf", 0.0)) for word in words]
    if min(confs) < 0.55 or sum(confs)/len(confs) < 0.78:
        return None
    found = fiona_tools.intent(text)
    if found == ("screen_monitor", {"action": "status"}):
        return text
    return None


def is_simple_question(text: str) -> bool:
    """Conservative, self-contained knowledge questions; no PC/live-data tasks."""
    phrase = text.lower().strip(" .!?")
    if len(phrase) > 160 or re.search(
            r"\b(?:meine\w*|deine\w*|unser\w*|bildschirm|screen|spotify|aktuell\w*|heute|jetzt|morgen|wetter|preis|kurs|konto|passwort|mail|öffne|starte|spiele|lösche|installiere|datei\w*|github|internet|codex)\b",
            phrase):
        return False
    return bool(re.fullmatch(
        r"(?:was (?:ist (?:ein|eine|der begriff|das konzept) .+|bedeutet .+)|wie funktioniert (?:ein|eine) .+|wer bist du|wie geht es dir)", phrase))


def quick_question(result: dict) -> str | None:
    text = re.sub(r"^\s*(?:(?:hey|hi|ok|okay)\s+)?(?:yui|yuyi|jui|yu i|ju i)\b\s*",
                  "", str(result.get("text", "")), flags=re.I)
    result = {**result, "text": text}
    screen = screen_question(result)
    if screen:
        return screen
    text = str(result.get("text", "")).strip()
    words = result.get("result") or []
    from ultron import yui_memory
    if not words or not (is_simple_question(text) or yui_memory.is_query(text)):
        return None
    confs = [float(word.get("conf", 0.0)) for word in words]
    if min(confs) < 0.65 or sum(confs)/len(confs) < 0.86:
        return None
    return text


class StreamingScreenVoice:
    def __init__(self, model, rate: int):
        from vosk import KaldiRecognizer
        self.rec = KaldiRecognizer(model, rate)
        self.rec.SetWords(True)
        self.results = []
        self.finished = False

    def feed(self, chunk):
        if not self.finished and self.rec.AcceptWaveform(chunk.tobytes()):
            self.results.append(json.loads(self.rec.Result()))

    def finish(self):
        if self.finished:
            return None
        self.finished = True
        self.results.append(json.loads(self.rec.FinalResult()))
        text = " ".join(x.get("text", "") for x in self.results).strip()
        words = [word for x in self.results for word in x.get("result", [])]
        return quick_question({"text": text, "result": words})
