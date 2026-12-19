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

Screen observation is opt-in, runs until stopped, and does not record video. Capture and frame-change measurements target 60 Hz; a separate local vision model processes only the newest available image, with no queue. Cached descriptions identify their age; fresh semantic analysis and voice input/output cannot be guaranteed within 50 ms. Codex suggestions must be reviewed; it does not automatically modify its own source from the review command.

## Development
Python 3.12+, Node.js 22.22+ and uv are required. On Windows, Ollama or an OpenAI-compatible local gateway can provide inference.

```powershell
git clone https://github.com/FionaAleksic/OpenYui.git
cd OpenYui
uv sync
# Optional continuous Windows desktop capture:
uv pip install dxcam==0.3.0
ollama pull qwen3-vl:2b-instruct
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


