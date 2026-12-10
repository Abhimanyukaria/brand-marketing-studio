# Universal Rule: 100% Docker-Isolated Installation & Execution (Zero Host Pollution)

> **CRITICAL UNIVERSAL GUARDRAIL (APPLIES TO ALL WORKSPACES, SKILLS, AND SESSIONS)**

1. **NEVER Install Anything on the Host Computer**:
   - You MUST NEVER run `pip install`, `npm install`, `winget install`, `choco install`, `scoop install`, `uv pip install`, `setup.sh`, or download AI models/weights (`kokoro`, `whisper`, HuggingFace, ONNX, etc.) directly onto the host Windows/macOS/Linux filesystem.
   - Never create virtual environments (`~/.venv`, `~/.faceless-shorts`, `AppData`, etc.) on the host machine.

2. **NEVER Execute Third-Party / Skill Code Directly on the Host OS**:
   - Before running any uploaded skill, external repository, or script, ALWAYS perform a static security and virus/malware audit first (`eval`, `exec`, network calls, obfuscation, binary files, shell scripts).
   - Every Python script (`python`), Node.js script (`node`), headless browser capture (`chromium` / `chrome`), audio/video render (`ffmpeg` / `ffprobe`), and AI voice/transcription tool MUST execute inside an isolated **Docker container** (`docker run --rm ...`).

3. **Dedicated Container Image & Mounted Volumes**:
   - Install all system packages (`nodejs`, `chromium`, `ffmpeg`, `python3`, `scipy`, `numpy`, `Pillow`, `kokoro-onnx`, `faster-whisper`, etc.) inside the project's Docker image (`brand-studio-devcontainer:latest` built from `.devcontainer/Dockerfile`) or an isolated Docker volume.
   - Mount only the explicit project workspace directory (`-v "$PWD:/workspace" -w /workspace`) when running container jobs.
