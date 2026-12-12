<div align="center">
  <img src="docs/assets/hero-banner.webp" alt="Python Instant Replay (Archived Prototype)" width="100%" />
  <br /><br />
  <img src="https://img.shields.io/badge/Status-Archived_Prototype-64748B?style=flat-square" alt="Archived" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python" />
  <a href="https://github.com/ShinraBanshouNoRyuushin/Windows-Instant-Replay"><img src="https://img.shields.io/badge/Successor-C%2B%2B23_Windows_Instant_Replay-FF2E63?style=flat-square" alt="C++23 Successor" /></a>
  <br /><br />
  <p><b>Legacy Python 3 prototype of Windows Instant Replay (v2–v4.2). Active development moved to the native C++23 rewrite.</b></p>
  <p><a href="https://github.com/ShinraBanshouNoRyuushin/Windows-Instant-Replay">Go to C++23 Edition</a> · <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions/python-instant-replay">Archived Snapshots (v2–v4.2)</a></p>
</div>

> [!NOTE]
> This branch preserves the original Python implementation for reference. For daily use on Windows (`2.1 MB` idle RAM, native COM WASAPI loopback, zero Python runtime overhead), use **[Windows-Instant-Replay (C++23)](https://github.com/ShinraBanshouNoRyuushin/Windows-Instant-Replay)**.

## What's on This Branch

| Path | Description |
| --- | --- |
| `apps/python-instant-replay/` | Final Python v4.x source tree, hotkeys, and FFmpeg pipeline |
| `apps/python-instant-replay/INSTALL.md` | Python environment & FFmpeg setup notes |
| `apps/python-instant-replay/USAGE.md` | Hotkeys, ring buffer settings, and CLI flags |
| `apps/python-instant-replay/build_nuitka.bat` | Nuitka standalone compilation script |
| `apps/python-instant-replay/build_pyinstaller.bat` | PyInstaller packaging script |

## Historical Snapshots

All superseded Python builds (`python-v2` through `python-v4.2`) are archived under [`old-versions/python-instant-replay/`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions/python-instant-replay).
