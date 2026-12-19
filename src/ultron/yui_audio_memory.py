"""Offline audio-to-text context workers. No raw audio is written to disk."""
from __future__ import annotations

import json
import logging
import queue
import threading
import time

from ultron import yui_memory

log = logging.getLogger(__name__)


class AmbientMic:
    def __init__(self, model, active):
        self.model = model
        self.active = active
        self.q = queue.Queue(maxsize=32)
        self.dropped = 0
        threading.Thread(target=self._run, daemon=True, name="yui-mic-context").start()

    def feed(self, chunk):
        if not self.model or not self.active() or not yui_memory.allowed("mic"):
            return
        try:
            self.q.put_nowait(chunk.tobytes())
        except queue.Full:
            self.dropped += 1

    def _run(self):
        from vosk import KaldiRecognizer
        rec = None
        started = 0.0
        while True:
            try:
                data = self.q.get(timeout=.25)
            except queue.Empty:
                if not self.active() or not yui_memory.allowed("mic"):
                    rec = None
                continue
            if not self.active() or not yui_memory.allowed("mic"):
                rec = None
                continue
            try:
                if rec is None:
                    rec = KaldiRecognizer(self.model, 16000)
                    started = time.monotonic()
                if rec.AcceptWaveform(data):
                    msg = json.loads(rec.Result()).get("text", "").strip()
                    if msg:
                        yui_memory.submit("mic", msg)
                    started = time.monotonic()
                elif time.monotonic() - started >= 15:
                    msg = json.loads(rec.FinalResult()).get("text", "").strip()
                    if msg:
                        yui_memory.submit("mic", msg)
                    rec = None
            except Exception as exc:
                rec = None
                log.warning("Mic transcription unavailable: %s", type(exc).__name__)


def desktop_loopback(model, active, is_speaking):
    """Read the default WASAPI playback device, never another person's computer."""
    import numpy as np
    from vosk import KaldiRecognizer

    while True:
        if not model or not active() or not yui_memory.allowed("desktop-audio"):
            time.sleep(.5)
            continue
        pa = stream = None
        try:
            import pyaudiowpatch as pyaudio
            pa = pyaudio.PyAudio()
            dev = pa.get_default_wasapi_loopback()
            rate, channels = int(dev["defaultSampleRate"]), int(dev["maxInputChannels"])
            chunk = max(1, int(rate * .08))
            stream = pa.open(format=pyaudio.paInt16, channels=channels, rate=rate,
                             input=True, input_device_index=int(dev["index"]),
                             frames_per_buffer=chunk)
            log.info("Local desktop audio transcript stream active")
            rec = None
            started = 0.0
            while active() and yui_memory.allowed("desktop-audio"):
                raw = stream.read(chunk, exception_on_overflow=False)
                if is_speaking():
                    rec = None
                    continue
                if rec is None:
                    rec = KaldiRecognizer(model, 16000)
                    started = time.monotonic()
                mono = np.frombuffer(raw, dtype=np.int16).reshape(-1, channels).mean(axis=1)
                if rate != 16000:
                    n = max(1, round(len(mono) * 16000 / rate))
                    mono = np.interp(np.arange(n) * rate / 16000, np.arange(len(mono)), mono)
                if rec.AcceptWaveform(mono.astype(np.int16).tobytes()):
                    msg = json.loads(rec.Result()).get("text", "").strip()
                    if msg:
                        yui_memory.submit("desktop-audio", msg)
                    started = time.monotonic()
                elif time.monotonic() - started >= 15:
                    msg = json.loads(rec.FinalResult()).get("text", "").strip()
                    if msg:
                        yui_memory.submit("desktop-audio", msg)
                    rec = None
        except Exception as exc:
            log.warning("Desktop audio transcription unavailable: %s", type(exc).__name__)
            time.sleep(3)
        finally:
            if stream is not None:
                try:
                    stream.close()
                except Exception:
                    pass
            if pa is not None:
                pa.terminate()
