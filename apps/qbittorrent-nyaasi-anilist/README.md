# Module: `qbittorrent-nyaasi-anilist` (`nyaasi.py` v3.5)

High-precision qBittorrent search plugin for **Nyaa.si** with automatic **AniList OAuth2** authentication, exclusive `-al` filtering, parallel UTC date-range bisecting, 7-tier diagnostics (`TRACE`–`OFF`), and the **v3.5 Single-Word Exact-Match & 3-Edge-Case Hardened Matching Engine**.

## Quickstart

1. Copy `nyaasi.py` into `%LOCALAPPDATA%\qBittorrent\nova3\engines\nyaasi.py`.
2. Run `python nyaasi.py` once to authorize AniList and build `nyaasi_anilist_cache.json`.
3. Search in qBittorrent with or without `-al`.

## Verification

```bash
python scripts/verify_matching_suite.py
```
