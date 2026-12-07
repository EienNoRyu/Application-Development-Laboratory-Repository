# Application-Development-Laboratory-Repository

[![Scope](https://img.shields.io/badge/SCOPE-MULTI--APP%20DEV%20%26%20TESTING%20LAB-6366f1?style=for-the-badge)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-WINDOWS%20%26%20LINUX%20VMS-0ea5e9?style=for-the-badge)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/actions)
[![Audit](https://img.shields.io/badge/AUDIT-LBBDSA%20(PROGRAMMATIC%20%2B%20VISUAL)-10b981?style=for-the-badge)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/issues)
[![License](https://img.shields.io/badge/LICENSE-GPL--3.0-2563eb?style=for-the-badge)](LICENSE)
[![qBittorrent VM LBBDSA](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/actions/workflows/qbt_windows_lbbdsa.yml/badge.svg)](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/actions/workflows/qbt_windows_lbbdsa.yml)

A centralized, general-purpose **Application Development Laboratory** for prototyping, testing, and LBBDSA-verifying standalone tools, plugins, scripts, and uncategorized applications on automated Windows & Linux GitHub Actions VMs.

## Strictly Isolated Per-Project Branches

Every project lives exclusively on its own dedicated branch (zero cross-project files mixed on `Master` or across project branches):

| Project | Dedicated Branch | Contents | Latest Verification |
|---|---|---|---|
| **qBittorrent Nyaa.si + AniList Plugin (`nyaasi.py` v3.7)** | [`qbittorrent-nyaasi-anilist`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/qbittorrent-nyaasi-anilist) | `apps/qbittorrent-nyaasi-anilist/` (`nyaasi.py`, LBBDSA scripts, sanitized test data, portable qBittorrent caches & logs) | [Release v3.7-lbbdsa-verified](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/releases/tag/v3.7-lbbdsa-verified) |
| **Encrypted Google Drive Vault (`GDrive_Vault_v3_0_Encrypted.7z`)** | [`gdrive-vault-encrypted`](https://github.com/ShinraBanshouNoRyuushin/Application-Development-Laboratory-Repository/tree/gdrive-vault-encrypted) | `consolidated/`, `split/`, `lbbdsa_harness/`, `lbbdsa_evidence/` (Windows + Linux screenshots & MP4) | Dual-OS AES-256 Verified |

> **Note:** `Master` holds only the shared repository hub (`README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, Issue/PR templates, and GitHub Actions workflow dispatchers).
