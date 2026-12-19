# OpenYui

<img src="assets/yui-logo.png" alt="OpenYui logo" width="120">

**Yui · MHCP-001 (Mental Health Counselling Program)**

OpenYui is an independent, voice-first desktop AI assistant with a holographic neural-particle interface and Sakura-pink accent palette. It is an unofficial fan-inspired project, not affiliated with Sword Art Online or its rights holders. It is not a medical or mental-health counselling service.

## Interface preview

![Yui desktop with sample system data](assets/yui-preview.png)

## Features
- German speech recognition (multilingual Whisper), local Windows speech synthesis and a Yui wake word.
- Voice and text interaction; local model access via Ollama or an authenticated OmniRoute endpoint.
- Windows PC control, Spotify media transport controls and explicit, continuous local screen observation (60 Hz capture target).
- Optional read-only Codex source review using a locally configured model provider.
- Owner voice verification and existing confirmation controls.

Screen observation is opt-in, runs until stopped, and does not record video. Capture and frame-change measurements target 60 Hz; the DXcam native capture thread keeps a small ring buffer and two independent local vision workers (configurable via YUI_VISION_WORKERS, 1–4) process distinct recent images, with no request backlog. The optional direct-listening mode skips the wake word in the desktop tray; the German streaming recognizer can reduce the pause for exact read-only screen and conservative knowledge questions to 240 ms, subject to recognition confidence and owner verification; enable it only if you want spoken phrases to become requests. Disable the microphone in the tray to stop listening. Cached descriptions identify their age; fresh semantic analysis and voice input/output cannot be guaranteed within 50 ms. Codex suggestions must be reviewed; it does not automatically modify its own source from the review command.

## Local context memory

Yui can journal explicitly addressed conversations and concise local screen descriptions as Markdown in an existing Obsidian vault. A locally stored SQLite FTS5 index supports immediate keyword retrieval; Graphify periodically extracts a graph from only the dedicated Yui journal using an explicitly local Ollama backend. The graph and journal are kept in the vault; Graphify exports linked Markdown concept notes and an Obsidian Canvas into the Graphify subdirectory after successful updates. No raw microphone or screen recording is retained.

Enable persistent ambient microphone and Windows playback transcription separately from the Yui tray (Gedächtnis). These sources require informed consent of everyone being captured; turn them off before recording other people without consent. Transcription runs offline with the German Vosk model. Recognizable credentials are excluded, but automated redaction cannot guarantee that all sensitive content is detected. Do not enable ambient memory when handling confidential material. The microphone listening switch stops both audio context sources. Screen monitoring has its own stop control.

To configure, create a local file named 'yui-memory.json' inside your existing Yui configuration directory (never commit it or the vault). Fields: 'vault_root' (existing local path), 'enabled', 'screen_enabled', 'screen_autostart', 'mic_enabled', 'desktop_audio_enabled', 'all_participants_consented', 'graphify_enabled', 'graphify_exe', and 'graphify_model'. Optional dependencies: 'PyAudioWPatch' for Windows loopback, 'graphifyy[ollama]' in a dedicated environment for local semantic indexing. Graphify 0.9.131 was verified with Ollama. The Memory tab displays context sources and graph status. Native memory requires Rust and the project extension built in the same Python environment.

## Development
Python 3.12+, Node.js 22.22+ and uv are required. On Windows, Ollama or an OpenAI-compatible local gateway can provide inference.

```powershell
git clone https://github.com/FionaAleksic/OpenYui.git
cd OpenYui
uv sync
# Optional continuous Windows desktop capture:
uv pip install dxcam==0.3.0
ollama pull qwen3-vl:2b-instruct
ollama pull qwen3.5:2b
# Optional local German streaming recognition for fast read-only screen questions:
uv pip install vosk==0.3.45
# Download vosk-model-small-de-0.15 from https://alphacephei.com/vosk/models
# and set YUI_VOSK_MODEL to its extracted model directory.
cd frontend
npm ci
npm run build
cd ..
uv run ultron gui
```

The Python module and API route names are retained for runtime and configuration compatibility. Configure model endpoints and credentials via environment variables, not in Git. For Codex use an independently configured read-only CLI profile; never commit authentication keys. This repository is a source distribution; downloadable signed installers are not yet published.

## License and attribution

OpenYui is derived from [OpenUltron](https://github.com/codeWithNitish01/OpenUltron), originally created by Nitish, which is itself based on OpenJarvis. The project is distributed under Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for required copyright and third-party notices.

The OpenYui branding, pink visual palette, German integration and local PC/Codex extensions are modifications of the original project.


