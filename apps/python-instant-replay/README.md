# Python Instant Replay (Legacy PySide6 Archive)

Archived legacy **Python / PySide6** implementation of Instant Replay — preserved on its dedicated laboratory branch (`python-instant-replay`) inside `Application-Development-Laboratory-Repository`.

> **Successor:** The active, production native C++23 rewrite lives in its dedicated repository: [**ShinraBanshouNoRyuushin/Windows-Instant-Replay**](https://github.com/ShinraBanshouNoRyuushin/Windows-Instant-Replay).

## Contents

- **Root (`apps/python-instant-replay/`):** Final legacy Python v4.x codebase (`pyir_core.py`, `pyir_gui.py`, `pyir_ffmpeg.py`, `pyir_overlays.py`, `pyir_widgets.py`, `pyir_settings.py`, `pyir_ring.py`, `pyir_hotkeys.py`, `pyir_log.py`, `pyir_win.py`, `pyir_paths.py`, `pyir_resources.py`, `pyir_helpdata.py`, `make_icon_files.py`, `requirements.txt`, `pyir.spec`, `build_pyinstaller.bat`, `build_nuitka.bat`, `INSTALL.md`, `USAGE.md`).
- **`extras/`:** Companion helper utilities (`hit_enter.py`, `hit_enter_gui.py`).
- **`previous_version/`:** Historical Python iterations preserved for reference (`Claude Versions/v2 (M)`, `v3 (M)`, `v3.1(M)`, `v3.2 (M)`, `v4.0 (M)`, `v4.1 (M)`, `v4.2 (M)`).

## Quick Start

```bash
pip install -r requirements.txt
python pyir_gui.py
```

See [`INSTALL.md`](INSTALL.md) and [`USAGE.md`](USAGE.md) for full setup and usage instructions.

## Security & Sanitization Note

All local runtime logs (`*.log`, exported log archives), lockfiles (`pyir.lock`), local user configs/caches (`pyir_config.json`, `clips_meta.json`, `pyir_ffmpeg_cache.json`), personal capture thumbnails (`thumbnails/`), and credential files (`github_token*.json`) were stripped prior to archiving.
