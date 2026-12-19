"""Tests for local journal storage, retrieval and opt-in gates."""
import json
from pathlib import Path

from ultron import yui_memory as memory


def test_local_context_journal(tmp_path, monkeypatch):
    vault = tmp_path / "vault"
    vault.mkdir()
    monkeypatch.setattr(memory, "HOME", tmp_path)
    monkeypatch.setattr(memory, "CONFIG", tmp_path / "yui-memory.json")
    monkeypatch.setattr(memory, "_CONFIG_CACHE", (0.0, {}))
    memory.CONFIG.write_text(json.dumps({
        "vault_root": str(vault), "enabled": True, "screen_enabled": True,
        "mic_enabled": True, "desktop_audio_enabled": True, "all_participants_consented": False,
    }), encoding="utf-8")
    assert memory.allowed("screen")
    assert not memory.allowed("mic")
    assert not memory.allowed("desktop-audio")
    assert memory._write("conversation-user", "Sakura verwendet Markdown.", "2026-01-01T10:00:00+01:00")
    assert memory._write("screen", "Sakura Programmierprojekt.", "2026-01-01T10:00:01+01:00")
    assert not memory._write("conversation-user", "Mein Passwort ist example", "2026-01-01T10:00:02+01:00")
    assert not memory._write("mic", "Not consented", "2026-01-01T10:00:03+01:00")
    assert len(memory.search("sakura")) == 2
    assert not memory.search("example")
    assert memory.stats()["entries"] == 2
    assert len(list(vault.rglob("*.md"))) == 3
    assert "Sakura" in memory.answer("Was steht in deinem Gedächtnis zu Sakura?")
    assert not memory.is_query("Erinnere mich morgen an den Termin")
    memory.set_setting("mic_enabled", True, consent=True)
    assert memory.allowed("mic")
    memory.set_setting("mic_enabled", False)
    assert not memory.allowed("mic")


def test_graph_related(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "_GRAPH_NODES", {})
    monkeypatch.setattr(memory, "_GRAPH_NEIGHBORS", {})
    path = tmp_path / "graph.json"
    path.write_text(json.dumps({
        "nodes": [{"id": "a", "label": "Sakura"}, {"id": "b", "label": "Moonlight"}],
        "edges": [{"source": "a", "target": "b"}],
    }), encoding="utf-8")
    memory._load_graph(path)
    assert memory.graph_related("Sakura") == ["Moonlight"]
    assert memory.graph_related("unknown") == []
