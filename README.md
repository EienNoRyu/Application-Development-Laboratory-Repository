<div align="center">
  <img src="docs/assets/hero-banner.webp" alt="Application Development Laboratory" width="100%" />
  <br /><br />
  <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/latest"><img src="https://img.shields.io/github/v/release/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository?style=flat-square&color=06B6D4" alt="Release" /></a>
  <img src="https://img.shields.io/badge/Layout-1_Branch_Per_Project-06B6D4?style=flat-square" alt="Per-Branch" />
  <a href="LICENSE"><img src="https://img.shields.io/github/license/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository?style=flat-square" alt="License" /></a>
  <br /><br />
  <p><b>Isolated per-branch laboratory for standalone plugins, tools, and legacy prototypes—each with its own README, CI, and archive folder.</b></p>
  <p><a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/qbittorrent-nyaasi-anilist">qBittorrent Nyaa.si + AniList</a> · <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/python-instant-replay">Python Instant Replay</a> · <a href="https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions">Old Versions</a></p>
</div>

## Active Project Branches

Every project in this repository lives on its **own dedicated branch** so unrelated tools never collide in `Master`. Archived releases live in [`old-versions`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions) grouped under folders matching each branch name.

| Project Branch | What It Is | Stack | Old Versions Folder |
| --- | --- | --- | --- |
| [`qbittorrent-nyaasi-anilist`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/qbittorrent-nyaasi-anilist) | qBittorrent Nyaa.si search engine + AniList airing/rating matcher + `294 KB` native WebView2 Control Center | Python 3 + C++20 Win32 | [`old-versions/qbittorrent-nyaasi-anilist/`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions/qbittorrent-nyaasi-anilist) |
| [`python-instant-replay`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/python-instant-replay) | Archived Python v4.x instant replay prototype (superseded by C++23 [`Windows-Instant-Replay`](https://github.com/ShinraBanshouNoRyuushin/Windows-Instant-Replay)) | Python 3 + FFmpeg | [`old-versions/python-instant-replay/`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/old-versions/python-instant-replay) |

## Repository Rules

- `Master` holds only this laboratory index and shared governance files.
- Each project branch carries its own standalone `README.md`, visual demos, build docs, and CI workflow.
- Historical snapshots are never mixed in the root of `old-versions`—they are nested inside `old-versions/<branch-name>/`.
