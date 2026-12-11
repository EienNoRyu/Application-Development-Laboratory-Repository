# Nyaa.si + AniList qBittorrent Plugin `v4.0` + Self-Contained Native Control Center

## Contents
- `nyaasi.py` — Zero-dependency Python 3 qBittorrent search plugin (all 6 domains, 55 configurable user variables, external `nyaasi_config.json` override support, Windows DPAPI token encryption, SWR parallel cache, inline query operators, 3-gram fast matcher, adaptive rate-limit control, fail-fast UI alarms).
- `NyaasiControlCenter.exe` — 100% self-contained native Windows desktop Control Center GUI (Win32 C++20 + OS WebView2, zero external web browser required) managing all 55 settings, live `--test` Title Debugger, 1-click `--doctor` Diagnostics, AniList Sync, and a live Centralized Log Viewer (`nyaasi_plugin.log`).

## Quick Setup
1. **Install Plugin in qBittorrent:** Place `nyaasi.py` into qBittorrent's Search Plugins (`Search` tab -> `Search plugins...` -> `Install a new one` -> `Local file`, or copy into `%APPDATA%\qBittorrent\nova3\engines\`).
2. **Open the Self-Contained Control Center GUI:** Double-click `NyaasiControlCenter.exe` (keep it beside `nyaasi.py` or anywhere — it auto-detects qBittorrent's `nova3\engines\nyaasi.py`). Any change you save writes `nyaasi_config.json`, which qBittorrent picks up immediately on the next search!

## Inline Search Box Operators
- `-al`, `-al:current`, `-al:plan`, `-al:completed` — Filter by AniList status
- `-unwatched` / `-new` — Only show episodes strictly greater than your AniList progress
- `-dedup` — Keep only your highest-priority release group (`GROUP_PRIORITY`) per episode
- `-min 10` — Minimum seeders
- `-size 200M..2G` — Torrent size range
- `-pin:off` / `-pin:on` — Override `# [01] 🌟` top-pinning on the fly
- `-f 06-12-2026 -t 05-12-2026` — Exact UTC date window
