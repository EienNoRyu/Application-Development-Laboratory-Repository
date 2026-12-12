<div align="center">
  <img src="docs/assets/hero-banner.webp" alt="qBittorrent Nyaa.si + AniList" width="100%" />
  <br /><br />
  <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/latest"><img src="https://img.shields.io/github/v/release/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository?style=flat-square&color=06B6D4" alt="Release" /></a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python" />
  <img src="https://img.shields.io/badge/GUI_Host-C%2B%2B20_WebView2_(294_KB)-06B6D4?style=flat-square" alt="Control Center" />
  <a href="LICENSE"><img src="https://img.shields.io/github/license/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository?style=flat-square" alt="License" /></a>
  <br /><br />
  <p><b>Nyaa.si search plugin for qBittorrent with live AniList scoring, fuzzy romaji/English matching, and a 294 KB native Control Center.</b></p>
  <p><a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/latest">Download v4.1</a> · <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/download/v4.1-lbbdsa-verified/qbt_lbbdsa_gui_recording.mp4">Watch Full MP4 Recording</a> · <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions/qbittorrent-nyaasi-anilist">Old Versions</a></p>
</div>

<div align="center">
  <img src="docs/assets/demo.gif" alt="qBittorrent Nyaa.si + AniList Live Demo" width="88%" />
</div>

## What It Does

- **Direct qBittorrent Integration (`nyaasi.py` v4.1):** Searches Nyaa.si directly inside qBittorrent's Search tab with date-range bisection, season/episode normalization, and AniList score/status enrichment.
- **Native Control Center (`NyaasiControlCenter.exe`, `294 KB`):** Standalone C++20 Win32 + OS WebView2 desktop companion for configuring AniList filters, running matcher diagnostics, and reading centralized logs.
- **Live Video Recording:** Full unedited Windows VM walkthrough available as [`qbt_lbbdsa_gui_recording.mp4`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/download/v4.1-lbbdsa-verified/qbt_lbbdsa_gui_recording.mp4).

## Quick Install

1. Download `nyaasi_anilist_plugin_v4_1.zip` from the [latest release](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/latest).
2. In qBittorrent, open **Search → Search plugins → Install a new one → Local file** and pick `nyaasi.py`.
3. Launch `NyaasiControlCenter.exe` to customize AniList display, filters, and test queries.

## Screenshots

| qBittorrent Search Results | Control Center Overview |
| :---: | :---: |
| ![qBittorrent Search](docs/assets/screenshots/01_qbt_search_results.png) | ![Overview](docs/assets/screenshots/02_control_center_overview.png) |
| **AniList & Search Settings** | **Matcher Doctor & Tester** |
| ![Settings](docs/assets/screenshots/03_anilist_settings.png) | ![Doctor](docs/assets/screenshots/04_matcher_doctor.png) |

## Key Files on This Branch

| Path | Role |
| --- | --- |
| `apps/qbittorrent-nyaasi-anilist/nyaasi.py` | qBittorrent search plugin (`v4.1`) |
| `apps/qbittorrent-nyaasi-anilist/gui_host/NyaasiControlCenter.cpp` | Native C++20 WebView2 desktop host |
| `apps/qbittorrent-nyaasi-anilist/scripts/verify_matching_suite.py` | Automated AniList title-matching test suite |
| `apps/qbittorrent-nyaasi-anilist/BUILD.md` | MinGW/MSVC build instructions |
