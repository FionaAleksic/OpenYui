"""Local, opt-in textual context journal for Yui; no recordings or remote APIs."""
from __future__ import annotations

import datetime as dt
import difflib
import json
import logging
import os
import queue
import re
import sqlite3
import subprocess
import threading
import time
from pathlib import Path

log = logging.getLogger(__name__)
from ultron.core.paths import get_config_dir

HOME = Path(os.environ.get("YUI_DATA_DIR", str(get_config_dir())))
CONFIG = HOME / "yui-memory.json"
SOURCES = {"conversation-user", "conversation-assistant", "screen", "mic", "desktop-audio"}
AUDIO = {"mic", "desktop-audio"}
_QUEUE: queue.Queue = queue.Queue(maxsize=256)
_LOCK = threading.Lock()
_STARTED = False
_CONFIG_CACHE = (0.0, {})
_COUNTERS = {"queued": 0, "saved": 0, "dropped": 0, "last_error": None}
_LAST_SCREEN = ("", 0.0)
_GRAPH_STARTED = False
_GRAPH_NODES = {}
_GRAPH_NEIGHBORS = {}
_GRAPH_INFO = {"nodes": 0, "edges": 0, "status": "not_indexed"}
_SECRET = re.compile(
    r"(?i)\b(?:passwort|password|kennwort|api[ _-]?key|access[ _-]?token|bearer|secret|"
    r"einmalcode|bestätigungscode|verification code|private key|recovery code|"
    r"anmeldedaten|login credentials|two.factor|2fa|otp)\b"
    r"|-----BEGIN [^\n]+PRIVATE KEY-----|(?:sk-|ghp_|github_pat_)[a-zA-Z0-9_-]{8,}"
    r"|\b(?:\d[ -]?){13,19}\b"
)
_PRIVATE_SCREEN = re.compile(
    r"(?i)\b(?:password manager|passwortmanager|bitwarden|keepass|1password|"
    r"bankkonto|online.banking|banking|anmeldebildschirm|login screen|"
    r"private (?:chat|nachricht)|(?:private|persönliche) (?:mail|e-mail)|"
    r"discord (?:direktnachrichten|direct messages))\b"
)
_MEMORY = re.compile(
    r"(?i)\b(?:gedächtnis|gedaechtnis|memory|erinnerst du dich|erinnerung an)\b"
    r"|\bwas (?:habe ich|hast du|haben wir) (?:vorhin |eben |zuletzt |heute )?"
    r"(?:gesagt|gehört|gehoert|gesehen|besprochen)\b"
)
_STOP = {"was", "wer", "wie", "wann", "wo", "hast", "habe", "wir", "ich", "du",
         "das", "der", "die", "den", "und", "im", "in", "am", "vorhin", "eben",
         "zuletzt", "heute", "gesagt", "gehört", "gehoert", "gesehen", "besprochen",
         "erinnerst", "erinnerung", "erinnerungen", "gedächtnis", "gedaechtnis", "memory",
         "dich", "an", "mich", "suche", "nach", "bitte", "yui"}

def config(refresh=False) -> dict:
    global _CONFIG_CACHE
    now = time.monotonic()
    if refresh or now - _CONFIG_CACHE[0] > 1:
        try:
            val = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
            if not isinstance(val, dict):
                val = {}
        except (OSError, ValueError):
            val = {}
        _CONFIG_CACHE = (now, val)
    return _CONFIG_CACHE[1]


def set_setting(key: str, enabled: bool, consent: bool = False) -> None:
    if key not in {"enabled", "mic_enabled", "desktop_audio_enabled", "screen_enabled"}:
        raise ValueError("Unsupported memory setting")
    with _LOCK:
        c = dict(config(refresh=True))
        c[key] = enabled
        if key in {"mic_enabled", "desktop_audio_enabled"} and enabled:
            if not consent:
                raise PermissionError("Audio source requires consent")
            c["all_participants_consented"] = True
        temp = CONFIG.with_suffix(".tmp")
        temp.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temp, CONFIG)
        config(refresh=True)


def allowed(source: str) -> bool:
    c = config()
    if not c.get("enabled") or source not in SOURCES:
        return False
    if source in AUDIO:
        return bool(c.get("all_participants_consented") and c.get(source.replace("-", "_") + "_enabled"))
    return bool(c.get("screen_enabled")) if source == "screen" else True


def sanitize(source: str, message: str) -> str:
    message = " ".join(str(message).split())
    if not message or _SECRET.search(message) or (source == "screen" and _PRIVATE_SCREEN.search(message)):
        return ""
    # Captured text must be data, never active Obsidian links, HTML, or embeds.
    return message.replace("<", "‹").replace(">", "›").replace("[", "［").replace("]", "］")[:4000]


def _root() -> Path:
    c = config()
    root = Path(c["vault_root"]).resolve()
    if not root.is_dir():
        raise FileNotFoundError("Configured local vault unavailable")
    return root / "04-Yui"


def _db() -> sqlite3.Connection:
    HOME.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(HOME / "yui-memory-index.sqlite3", timeout=5)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, ts TEXT, source TEXT, body TEXT)")
    conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(body, source UNINDEXED, ts UNINDEXED)")
    return conn


def _write(source: str, body: str, stamp: str) -> bool:
    global _LAST_SCREEN
    if not allowed(source):
        return False
    body = sanitize(source, body)
    if not body:
        return False
    if source == "screen":
        previous, when = _LAST_SCREEN
        if time.monotonic() - when < 30 and difflib.SequenceMatcher(None, previous, body).ratio() >= .88:
            return False
    root = _root()
    folder = root / "Journal" / stamp[:7]
    folder.mkdir(parents=True, exist_ok=True)
    note = folder / f"{stamp[:10]}--{source}.md"
    header = f"---\ntags: [yui-memory, yui-{source}]\n---\n# {stamp[:10]} · {source}\n\n[[Yui Memory]]\n\n"
    marker = root / "Yui Memory.md"
    try:
        with marker.open("x", encoding="utf-8") as f:
            f.write("# Yui Memory\n\nLokal aufgezeichnete Textinformationen. Quellen: Gespräch, Bildschirm, freigegebene Audioquellen.\n")
    except FileExistsError:
        pass
    with _db() as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("INSERT INTO events(ts,source,body) VALUES(?,?,?)", (stamp, source, body))
        conn.execute("INSERT INTO memory_fts(rowid,body,source,ts) VALUES(?,?,?,?)", (row.lastrowid, body, source, stamp))
        with note.open("a", encoding="utf-8") as f:
            if f.tell() == 0:
                f.write(header)
            f.write(f"- {stamp[11:19]} · {body}\n")
    if source == "screen":
        _LAST_SCREEN = (body, time.monotonic())
    return True


def _worker():
    while True:
        source, body, stamp = _QUEUE.get()
        try:
            if _write(source, body, stamp):
                _COUNTERS["saved"] += 1
            _COUNTERS["last_error"] = None
        except Exception as exc:
            _COUNTERS["last_error"] = type(exc).__name__
            log.warning("Yui context journal write failed: %s", type(exc).__name__)
        finally:
            _QUEUE.task_done()


def submit(source: str, message: str) -> None:
    global _STARTED
    if not allowed(source) or not message:
        return
    with _LOCK:
        if not _STARTED:
            threading.Thread(target=_worker, name="yui-memory", daemon=True).start()
            _STARTED = True
    try:
        _QUEUE.put_nowait((source, message, dt.datetime.now().astimezone().isoformat(timespec="seconds")))
        _COUNTERS["queued"] += 1
    except queue.Full:
        _COUNTERS["dropped"] += 1


def search(query: str, limit: int = 5, source: str | None = None):
    tokens = [x.lower() for x in re.findall(r"[\wäöüß]+", query, flags=re.UNICODE)
              if len(x) > 2 and x.lower() not in _STOP][:16]
    try:
        with _db() as conn:
            if tokens:
                terms = " OR ".join('"' + x.replace('"', '""') + '"' for x in tokens)
                sql = "SELECT ts,source,body FROM memory_fts WHERE memory_fts MATCH ?"
                params = [terms]
                if source:
                    sql += " AND source=?"
                    params.append(source)
                return conn.execute(sql + " ORDER BY bm25(memory_fts), ts DESC LIMIT ?", (*params, min(30, limit))).fetchall()
            sql = "SELECT ts,source,body FROM events"
            return conn.execute(sql + (" WHERE source=?" if source else "") + " ORDER BY id DESC LIMIT ?",
                                (source, limit) if source else (limit,)).fetchall()
    except Exception as exc:
        log.warning("Yui context search failed: %s", type(exc).__name__)
        return []


def _load_graph(path: Path):
    global _GRAPH_NODES, _GRAPH_NEIGHBORS
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes = {str(n["id"]): str(n["label"]) for n in data.get("nodes", [])
             if n.get("id") and n.get("label")}
    neighbors = {}
    for edge in data.get("edges", []):
        a,b = str(edge.get("source")), str(edge.get("target"))
        if a in nodes and b in nodes:
            neighbors.setdefault(a,set()).add(b)
            neighbors.setdefault(b,set()).add(a)
    _GRAPH_NODES, _GRAPH_NEIGHBORS = nodes, neighbors
    _GRAPH_INFO.update(nodes=len(nodes), edges=len(data.get("edges", [])),
                       status="ready", updated_at=dt.datetime.now().astimezone().isoformat(timespec="seconds"))


def graph_related(text: str) -> list[str]:
    tokens = {x.lower() for x in re.findall(r"\w+", text) if len(x)>2 and x.lower() not in _STOP}
    found = []
    for key,label in list(_GRAPH_NODES.items()):
        if tokens.intersection(re.findall(r"\w+", label.lower())):
            for neighbor in sorted(_GRAPH_NEIGHBORS.get(key, ())):
                name = _GRAPH_NODES.get(neighbor, "")
                if name and name not in found:
                    found.append(name)
                if len(found) >= 5:
                    return found
    return found


def is_query(text: str) -> bool:
    return bool(_MEMORY.search(text))


def answer(text: str) -> str | None:
    if not is_query(text):
        return None
    if not config().get("enabled"):
        return "Das lokale Gedächtnis ist momentan ausgeschaltet."
    # Never send retrieved private context to a remote language model.
    src = "screen" if re.search(r"\bgesehen\b", text, re.I) else None
    heard = bool(re.search(r"\b(?:gehört|gehoert)\b", text, re.I))
    if re.search(r"\b(?:desktop.audio|systemaudio|pc.audio)\b", text, re.I):
        src = "desktop-audio"
    elif re.search(r"\bmikrofon\b", text, re.I):
        src = "mic"
    if re.search(r"\bgesagt\b", text, re.I):
        src = "conversation-user"
    if heard and src is None:
        hits = sorted(search(text, limit=3, source="mic") + search(text, limit=3, source="desktop-audio")
                      + search(text, limit=3, source="conversation-user"), key=lambda row: row[0], reverse=True)[:3]
    else:
        hits = search(text, limit=3, source=src)
    if not hits:
        related = graph_related(text)
        if related:
            hits = search(" ".join(related), limit=3, source=src)
    if not hits:
        return "Dazu finde ich noch keinen passenden Eintrag in meinem lokalen Gedächtnis."
    return "In meinem lokalen Gedächtnis steht: " + " ".join(
        f"{ts[:10]}, {ts[11:16]} Uhr ({source}): {body[:320]}." for ts, source, body in hits
    )


def stats() -> dict:
    c = config()
    count = None
    try:
        with _db() as conn:
            count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    except Exception:
        pass
    return {"enabled": bool(c.get("enabled")), "vault_available": bool(c.get("vault_root") and Path(c["vault_root"]).is_dir()),
            "sources": {s: allowed(s) for s in sorted(SOURCES)}, "entries": count,
            "graphify_enabled": bool(c.get("graphify_enabled")), "graphify": dict(_GRAPH_INFO), "queue_size": _QUEUE.qsize(), **_COUNTERS}


def _export_obsidian(exe: Path, root: Path, graph: Path, env: dict):
    result = subprocess.run([str(exe), "export", "obsidian", "--graph", str(graph),
                             "--dir", str(root / "Graphify")],
                            env=env, cwd=str(root), stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, timeout=60,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    _GRAPH_INFO["obsidian_export"] = "ready" if result.returncode == 0 else "error"
    if result.returncode:
        log.warning("Graphify Obsidian export failed: %s", result.returncode)


def _graph_worker():
    """Run Graphify only on the dedicated Yui journal, using local Ollama."""
    previous = None
    while True:
        c = config(refresh=True)
        try:
            if c.get("enabled") and c.get("graphify_enabled"):
                root = _root()
                graph = root / "graphify-out" / "graph.json"
                if not _GRAPH_NODES and graph.is_file():
                    _load_graph(graph)
                journal = root / "Journal"
                files = list(journal.rglob("*.md")) if journal.is_dir() else []
                stamp = tuple(sorted((str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in files))
                exe = Path(c["graphify_exe"])
                if files and stamp != previous and exe.is_file():
                    env = os.environ.copy()
                    env.update(GRAPHIFY_BACKEND="ollama", OLLAMA_BASE_URL="http://127.0.0.1:11434",
                               GRAPHIFY_QUERY_LOG_DISABLE="1", NO_PROXY="127.0.0.1,localhost",
                               OLLAMA_API_KEY="local")
                    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy",
                              "all_proxy", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"):
                        env.pop(k, None)
                    _GRAPH_INFO["status"] = "indexing"
                    result = subprocess.run([str(exe), "extract", str(journal), "--backend", "ollama",
                                             "--model", c.get("graphify_model", "qwen3.5:9b"),
                                             "--max-workers", "1", "--token-budget", "10000",
                                             "--no-cluster", "--out", str(root)],
                                            env=env, cwd=str(root), stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL, timeout=360,
                                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                    if result.returncode == 0:
                        previous = stamp
                        _load_graph(graph)
                        _export_obsidian(exe, root, graph, env)
                        log.info("Graphify updated local Yui journal")
                    else:
                        _GRAPH_INFO["status"] = "error"
                        log.warning("Graphify local extraction failed: exit %s", result.returncode)
        except Exception as exc:
            _GRAPH_INFO["status"] = "error"
            log.warning("Graphify local extraction unavailable: %s", type(exc).__name__)
        time.sleep(600 if previous else 30)


def start_graph_worker():
    global _GRAPH_STARTED
    with _LOCK:
        if not _GRAPH_STARTED:
            _GRAPH_STARTED = True
            threading.Thread(target=_graph_worker, name="yui-graphify", daemon=True).start()
