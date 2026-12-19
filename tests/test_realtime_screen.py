"""Privacy and routing regressions; no desktop or model needed."""
from unittest.mock import patch

from ultron.server import fiona_tools, realtime_screen


def test_screen_queries_do_not_start_capture():
    for utterance in ("Was siehst du?", "Kannst du meinen Screen sehen?", "Was ist auf meinem Bildschirm?"):
        assert fiona_tools.intent(utterance) == ("screen_monitor", {"action": "status"})
    assert fiona_tools.intent("Beobachte meinen Bildschirm permanent") == (
        "screen_monitor", {"action": "start"}
    )
    assert fiona_tools.intent("Bildschirmbeobachtung stoppen") == (
        "screen_monitor", {"action": "stop"}
    )


def test_stopped_monitor_has_no_data():
    realtime_screen.monitor("stop")
    assert not realtime_screen.metrics()["active"]
    assert realtime_screen.metrics()["semantic_age_ms"] is None
    assert "aus" in realtime_screen.describe()
    assert "summary" not in realtime_screen.metrics()


def test_stale_description_is_marked_and_metrics_are_private():
    with patch.object(realtime_screen, "_state", dict(realtime_screen._blank(), active=True, status="running")):
        with patch.object(realtime_screen, "_latest", (object(), 10.0)):
            with patch.object(realtime_screen, "_summary", "Local scene"):
                with patch.object(realtime_screen, "_summary_at", 10.0):
                    with patch.object(realtime_screen.time, "perf_counter", return_value=14.0):
                        assert "nicht live" in realtime_screen.describe()
                        assert "Local scene" not in str(realtime_screen.metrics())
                    with patch.object(realtime_screen.time, "perf_counter", return_value=25.0):
                        assert "Local scene" not in realtime_screen.describe()
