from unittest.mock import patch
import threading
import time
import numpy as np
from ultron.fast_voice import screen_question
from ultron.server import realtime_screen as screen

def test_fast_path_is_read_only():
    def result(text, conf=0.95):
        return {"text":text,"result":[{"conf":conf} for _ in text.split()]}
    assert screen_question(result("was siehst du")) == "was siehst du"
    assert screen_question(result("was siehst du",0.5)) is None
    assert screen_question(result("starte die bildschirmbeobachtung")) is None
    assert screen_question(result("bildschirmbeobachtung stoppen")) is None
    assert screen_question(result("spiele einen song")) is None

def test_distinct_frames_single_claim():
    stop=threading.Event()
    now=time.perf_counter()
    img=np.ones((64,64,3),dtype=np.uint8)*42
    with patch.object(screen,"_session",stop), patch.object(screen,"_latest",(img, now)), \
        patch.object(screen,"_claimed_at",0.), patch.object(screen,"_claimed_sample",None), \
        patch.object(screen,"_claim_wall",0.), patch.object(screen,"_inflight",0), \
        patch.object(screen,"_state",screen._blank()):
        assert screen._claim_frame(stop) is not None
        assert screen._claim_frame(stop) is None
        assert screen._state["semantic_inflight"] == 1
        stop.set()
        assert screen._claim_frame(stop) is None

def test_stale_frames_never_claimed():
    stop=threading.Event()
    img=np.ones((64,64,3),dtype=np.uint8)
    with patch.object(screen,"_session",stop), patch.object(screen,"_latest",(img, time.perf_counter()-5)), \
        patch.object(screen,"_claimed_at",0.), patch.object(screen,"_claim_wall",0.):
        assert screen._claim_frame(stop) is None

def test_fast_knowledge_question_is_conservative():
    from ultron.fast_voice import is_simple_question, quick_question
    assert is_simple_question("Was ist ein Quadrat?")
    assert is_simple_question("Was bedeutet Subnetz?")
    assert not is_simple_question("Was ist meine IP?")
    assert not is_simple_question("Was ist auf meinem Bildschirm?")
    assert not is_simple_question("Öffne Spotify")
    assert not is_simple_question("Was bedeutet der aktuelle Kurs?")
    phrase="was ist ein quadrat"
    assert quick_question({"text":phrase,"result":[{"conf":0.95}]*4}) == phrase
    assert quick_question({"text":phrase,"result":[{"conf":0.6}]*4}) is None
