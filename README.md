<div align="center">

<img src="docs/assets/hero-banner.svg" alt="Application Development Laboratory Banner" width="100%"/>

</div>

# Application-Development-Laboratory-Repository

[![Scope](https://img.shields.io/badge/SCOPE-MULTI--APP%20DEV%20%26%20TESTING%20LAB-6366f1?style=for-the-badge)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-WINDOWS%20%26%20LINUX%20VMS-0ea5e9?style=for-the-badge)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/actions)
[![Audit](https://img.shields.io/badge/AUDIT-LBBDSA%20(PROGRAMMATIC%20%2B%20VISUAL)-10b981?style=for-the-badge)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/issues)
[![License](https://img.shields.io/badge/LICENSE-GPL--3.0-2563eb?style=for-the-badge)](LICENSE)
[![qBittorrent VM LBBDSA](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/actions/workflows/qbt_windows_lbbdsa.yml/badge.svg)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/actions/workflows/qbt_windows_lbbdsa.yml)

A centralized, general-purpose **Application Development Laboratory** for prototyping, testing, and LBBDSA-verifying standalone tools, plugins, scripts, and uncategorized applications on automated Windows & Linux GitHub Actions VMs.

## Strictly Isolated Per-Project Branches

Every public laboratory project lives exclusively on its own dedicated branch (zero cross-project files mixed on `Master` or across project branches):

| Project | Dedicated Branch | Contents | Latest Verification |
|---|---|---|---|
| **qBittorrent Nyaa.si + AniList Plugin (`nyaasi.py` v4.1 + `NyaasiControlCenter.exe`)** | [`qbittorrent-nyaasi-anilist`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/qbittorrent-nyaasi-anilist) | `apps/qbittorrent-nyaasi-anilist/` (`nyaasi.py`, native Win32 WebView2 Control Center, LBBDSA scripts, sanitized test data) | [Release v4.1-lbbdsa-verified](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/tag/v4.1-lbbdsa-verified) |
| **Python Instant Replay (Legacy PySide6 Archive)** | [`python-instant-replay`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/python-instant-replay) | `apps/python-instant-replay/` (PySide6 GUI, FFmpeg ring buffer, overlays, `extras/`, `previous_version/` v2–v4.2) | Legacy archive (superseded by [Windows-Instant-Replay](https://github.com/ShinraBanshouNoRyuushin/Windows-Instant-Replay)) |

> **Note:** `Master` holds only the shared repository hub (`README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, Issue/PR templates, and GitHub Actions workflow dispatchers).
