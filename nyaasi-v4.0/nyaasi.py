# -*- coding: utf-8 -*-
#VERSION: 4.0
#AUTHORS: Joost Bremmer (toost.b@gmail.com)
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation, either version 3 of the License, or
#  (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

# USAGE (date filtering, all times are UTC, exactly as shown on nyaa.si):
#   <query> -f 29-09-2026 -t 30-09-2026          range, whole days
#   <query> -f 29-09-2026 14:30 -t 30-09-2026 09:00   range with time of day
#   <query> -f 29-09-2026                         a single day only
#   ISO dates (2026-09-29) work too, and -f / -t may be given in either order.
#
# USAGE (AniList "Currently Watching", "Completed" & "Plan to Watch" filter):
#   1. Run `python nyaasi.py` once to authorize your AniList account automatically
#      and sync all titles of your configured AniList categories (default:
#      "Currently Watching" + "Completed Watching" + "Plan to Watch").
#   2. Pass `-al` anywhere in the qBittorrent search box to show ONLY torrents
#      matching your AniList anime titles:
#        -al
#        -al -f 29-09-2026 -t 30-09-2026
#        subsplease 1080p -al

# ============================================================================
#  USER SETTINGS  -  ALL modifiable parameters are gathered in this single block
# ============================================================================

# --- Nyaa.si Search & Display Settings ---

# Use magnet links (True) or .torrent file links (False)
USE_MAGNET_LINKS = True

# Show Nyaa.si's own UTC date/time in the "Published On" column (True), or
# qBittorrent's local-time conversion (False). Date filtering is always UTC.
SHOW_NYAA_UTC_TIME = True

# Prefix each selected/emitted torrent name with its 1-based sequential order
# in square brackets: [1] ..., [2] ..., [3] ..., ..., [N] ...
# This shows selection order and total selected count ([N]) directly inside
# qBittorrent's torrent list. Set False to disable numbering.
SHOW_RESULT_INDEX = True

# Automatically select/mark torrents matching your AniList titles POST-search
# and retrieval even when `-al` is NOT passed in the search box.
#   True  = Unfiltered searches still display every retrieved torrent, while
#           auto-selecting every AniList-matched torrent with AUTO_SELECT_BADGE
#           (and [1]..[N] when SHOW_RESULT_INDEX is True) so you can sort by Name
#           or type `[★]` in "Filter search results..." + Ctrl+A to grab them all.
#   False = Only run AniList matching when `-al` is explicitly in the query.
AUTO_SELECT_MATCHED = True

# Badge prepended to auto-selected AniList matches when AUTO_SELECT_MATCHED is True
# on unfiltered searches (without `-al`). No brackets — uses vivid full-color glowing star
# emoji (🌟) so it stands out immediately in qBittorrent's Search table.
AUTO_SELECT_BADGE = "🌟"

# Render sequential numbers in bold Unicode digits (e.g. [𝟎𝟏], [𝟎𝟐], ..., [𝟑𝟕],
# zero-padded so qBittorrent's Name sort keeps exact numeric order) for maximum visibility.
# Set False for plain ASCII digits ([1], [2], ...).
BOLD_RESULT_INDEX = True

# Sort retrieved/auto-selected torrents using Windows Explorer Natural Naming Sort Order
# (native shlwapi.dll StrCmpLogicalW on Windows; zero-padded natural sort fallback on
# Linux/macOS) before assigning sequential numbers [𝟎𝟏]..[𝐍].
NATURAL_SORT_ORDER = True

# Explicitly pin auto-selected AniList matches to the VERY TOP of qBittorrent's
# Name-sorted torrent list (ascending A -> Z) by leading with '#' (U+0023):
#   True  = "# [𝟎𝟏] 🌟 <torrent>" -> sorts strictly BEFORE '[', '0-9', and 'A-Z'
#           under Windows CompareStringEx / Qt QCollator (while staying below '!' alarms).
#   False = "🌟 [𝟎𝟏] <torrent>"   -> emoji collation sorts after 'Z' on Windows.
PIN_SELECTED_TO_TOP = True

# Number of result pages downloaded at the same time.
# The first round downloads this many pages at once, so a date range that lives in
# the first N pages needs only ONE network round trip. Lower it if nyaa.si rate-limits you.
PARALLEL_FETCHES = 6

# Retries for a page that fails to download, and a hard cap on pages per search
FETCH_RETRIES = 3
MAX_PAGES = 300

# Nyaa category used for every search (1_2 = Anime - English-translated)
NYAA_CATEGORY = "1_2"

# Query used when the search box contains only -f / -t date tokens (or only -al)
DEFAULT_QUERY = "erai-raws | subsplease | toonshub | varyg 1080p"

# --- Logging & Diagnostics Settings ---

# Logging verbosity written to nyaasi_plugin.log (default: "TRACE").
# Available levels (from most verbose to silent):
#   "TRACE"    (5)  = Everything: per-HTML-tag/cell parser trace + DEBUG + INFO + WARNING + ERROR + CRITICAL
#   "DEBUG"    (10) = Detailed diagnostics WITHOUT raw HTML parser noise: query/date parsing, AniList cache
#                     hit/miss & per-chunk GraphQL latency, matcher build time, per-page Nyaa.si HTTP latency,
#                     seek/bisect steps, and per-torrent AniList match/skip scores
#   "INFO"     (20) = Concise lifecycle summaries only (AniList refresh summary + 1-line search timing summary)
#   "WARNING"  (30) = Recoverable issues only (HTTP 429 rate-limits, retries, cache fallback, invalid date tokens)
#   "ERROR"    (40) = Non-fatal errors (failed API calls, parser/emission failures)
#   "CRITICAL" (50) = Fatal errors only
#   "OFF"           = Disable file logging completely
LOG_LEVEL = "DEBUG"

# Rotating log file size limit (bytes) and backup file count for nyaasi_plugin.log
LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 3

# --- AniList Categories & Title Matching Settings ---

# AniList anime list categories to extract and match when `-al` is passed.
# Default includes "Currently Watching" (CURRENT), "Completed Watching" (COMPLETED),
# and "Plan to Watch" (PLANNING).
# Valid AniList MediaListStatus values:
#   "CURRENT"   = Currently Watching
#   "COMPLETED" = Completed Watching
#   "REPEATING" = Rewatching
#   "PAUSED"    = Paused
#   "PLANNING"  = Plan to Watch
#   "DROPPED"   = Dropped
ANILIST_STATUSES = ("CURRENT", "COMPLETED")

# Minimum title similarity percentage (0 to 100) required for a Nyaa.si torrent
# to match an AniList title when `-al` is passed.
#   90  = show 100% exact matches AND >= 90% fuzzy matches (default; handles
#         minor differences like "wo" vs "o", spelling/punctuation variations)
#   100 = require 100% exact normalized title match only
ANILIST_MATCH_THRESHOLD = 90

# Normalize Japanese romaji spelling variants (e.g. "wo"/"o", "ou"/"oo"/"o",
# "uu"/"u", "shi"/"si", "chi"/"ti", "tsu"/"tu", "fu"/"hu", "ji"/"zi") when
# ANILIST_MATCH_THRESHOLD < 100. Set False to rely purely on raw similarity %.
ANILIST_ROMAJI_EQUIVALENCE = True

# Prevent cross-season franchise bleed (e.g. a COMPLETED Season 1 entry matching
# an un-added Season 6 / new arc release like JoJo Steel Ball Run). When True,
# explicit Season N (N >= 2) torrents only match entries that cover Season N.
ANILIST_STRICT_SEASON_MATCH = True

# Optional custom aliases / shorthand titles (case-insensitive) to ALWAYS allow
# when `-al` is passed — useful if a release group invents a shorthand before
# AniList adds it as a synonym. Example: ("My Custom Alias", "Short Name")
ANILIST_CUSTOM_ALIASES = ()

# Optional blocklist of titles or noisy AniList synonyms to NEVER match when `-al`
# is passed. Example: ("Some Noisy Synonym", "Unwanted Show")
ANILIST_BLOCKLIST = ()

# --- Fail-Fast qBittorrent UI Alarm System Settings ---

# When True, any critical problem (Nyaa.si outage/rate-limit, HTML schema change or
# Cloudflare block, missing AniList auth/cache, AniList API outage with no cache,
# malformed -f/-t date filter, or unexpected runtime exception) IMMEDIATELY stops
# fetching and displays a big alarm banner right inside the qBittorrent Search UI.
ENABLE_UI_ALARM_SYSTEM = True

# When True, also display a prominent advisory banner inside qBittorrent UI during
# `-al` searches when skipped torrents look like close near-misses (80%..89.9%) or
# un-added newer seasons of a franchise already in your AniList.
ENABLE_UNMATCHED_ADVISORY_ALARM = True

# When True, halt all further page fetching immediately upon any critical alarm.
ALARM_ABORT_ON_CRITICAL = True

# --- AniList OAuth2 & Sync Settings ---

# Your AniList OAuth2 Client ID from https://anilist.co/settings/developer
# Redirect URI in AniList Developer Settings: http://127.0.0.1:8765/callback
# Leave empty ("") on first run: launching `python nyaasi.py` will automatically
# open AniList Developer Settings, save your Client ID, and complete OAuth2 login.
ANILIST_CLIENT_ID = ""

# Optional: only needed if you prefer Authorization Code Grant instead of Implicit Grant.
ANILIST_CLIENT_SECRET = ""

# Local loopback port used during automatic browser OAuth2 authorization.
ANILIST_REDIRECT_PORT = 8765

# Seconds to wait for browser OAuth2 approval when running `python nyaasi.py`.
ANILIST_OAUTH_TIMEOUT = 300

# Seconds to reuse cached AniList titles during -al searches before
# refreshing from the AniList GraphQL API (0 = refresh on every -al search).
ANILIST_CACHE_TTL = 300

# HTTP timeout (seconds) for AniList GraphQL API requests.
ANILIST_API_TIMEOUT = 15

# Filenames (stored beside nyaasi.py, or in user home if plugin dir is read-only).
ANILIST_AUTH_FILENAME = "nyaasi_anilist_auth.json"
ANILIST_CACHE_FILENAME = "nyaasi_anilist_cache.json"
ANILIST_CONFIG_FILENAME = "nyaasi_config.json"

# --- Domain 1: AniList Relations, Progress & Fast N-Gram Matching ---

# Fetch AniList media relations (PREQUEL/SEQUEL/SIDE_STORY), progress, and episode count.
ANILIST_FETCH_RELATIONS = True

# When True, only match/highlight episodes strictly greater than your AniList watched progress.
ANILIST_UNWATCHED_ONLY = False

# When True, append a compact watched-progress cue (e.g. [Ep 9/12]) to matched torrents.
ANILIST_SHOW_PROGRESS_BADGE = False

# Use length-bucketed 3-gram inverted index pre-filtering before fuzzy matching (10x+ faster).
ANILIST_NGRAM_PREFILTER = True

# Enable two-pass Anitomy-style release tokenizer (cleans v2/v3, OVA/SP, batch ranges, Dual-Audio).
ANILIST_ENHANCED_TOKENIZER = True

# --- Domain 2: Adaptive Networking, Backoff & Mirror Failover ---

# Ordered list of Nyaa.si mirror base URLs for automatic failover on connection/DNS error.
NYAA_MIRRORS = ("https://nyaa.si",)

# Per-request socket timeout (seconds) for direct mirror fallback fetches.
NYAA_REQUEST_TIMEOUT = 15

# Automatically downshift concurrent fetches (6 -> 3 -> 1) on HTTP 429 rate-limits.
NYAA_ADAPTIVE_RATE_LIMIT = True

# Base delay (seconds) for jittered exponential retry backoff.
NYAA_BACKOFF_BASE_SEC = 0.5

# Immediately cancel speculative look-ahead page fetches once min_ts date bound is reached.
NYAA_CANCEL_LOOKAHEAD = True

# --- Domain 3: Inline Query Operators, Group Deduplication & Status-Tier Badges ---

# Parse inline operators from qBittorrent search box (-al:current, -min, -size, -dedup, -unwatched, -pin:off).
ENABLE_INLINE_OPERATORS = True

# Collapse duplicate releases of the same show+episode using GROUP_PRIORITY (or pass -dedup).
ENABLE_GROUP_DEDUP = False

# Preferred release group priority order for deduplication (highest priority first).
GROUP_PRIORITY = ("SubsPlease", "Erai-raws", "ToonsHub", "VARYG", "Judas", "EMBER")

# Use distinct visual badges per AniList list status (CURRENT/PLANNING/COMPLETED/REPEATING/PAUSED).
ENABLE_STATUS_TIER_BADGES = False
STATUS_BADGE_CURRENT = "🌟"
STATUS_BADGE_PLANNING = "📌"
STATUS_BADGE_COMPLETED = "✅"
STATUS_BADGE_REPEATING = "🔁"
STATUS_BADGE_PAUSED = "⏸️"

# --- Domain 4: Security (Windows DPAPI), SWR Parallel Cache & Log Redaction ---

# Encrypt saved AniList OAuth2 token with native Windows DPAPI (crypt32.dll) when on Windows.
ANILIST_ENCRYPT_TOKEN_DPAPI = True

# Stale-While-Revalidate: return cached AniList titles immediately while refreshing in background.
ANILIST_SWR_CACHE = True

# Kick off AniList refresh asynchronously so expired caches do not stall Nyaa Page 1.
ANILIST_PARALLEL_REFRESH = True

# Use cross-process file locking around AniList cache writes to prevent concurrent tab races.
ANILIST_CACHE_LOCK = True

# Automatically redact Bearer tokens and OAuth secrets from nyaasi_plugin.log at all log levels.
LOG_REDACT_SECRETS = True

# ============================================================================

import argparse
import base64
import calendar
import contextlib
import gzip
import random
import secrets
import subprocess
import datetime
import difflib
import errno
import http.server
import json
import logging
import logging.handlers
import os
import re
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

# Initialize Centralized Multi-Level Logging Engine (TRACE, DEBUG, INFO, WARNING, ERROR, CRITICAL, OFF)
TRACE_LEVEL_NUM = 5
OFF_LEVEL_NUM = logging.CRITICAL + 10
logging.addLevelName(TRACE_LEVEL_NUM, "TRACE")
logging.addLevelName(OFF_LEVEL_NUM, "OFF")

_LOG_LEVEL_MAP = {
    "TRACE": TRACE_LEVEL_NUM,
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARN": logging.WARNING,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
    "FATAL": logging.CRITICAL,
    "OFF": OFF_LEVEL_NUM,
    "NONE": OFF_LEVEL_NUM,
}


def resolve_log_level(level_spec):
    """Resolve a level name ('TRACE', 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL', 'OFF') or int."""
    if isinstance(level_spec, bool):
        return TRACE_LEVEL_NUM if level_spec else logging.INFO
    if isinstance(level_spec, int):
        return level_spec
    key = str(level_spec or "TRACE").strip().upper()
    return _LOG_LEVEL_MAP.get(key, TRACE_LEVEL_NUM)


def logger_trace(self, message, *args, **kws):
    if self.isEnabledFor(TRACE_LEVEL_NUM):
        self._log(TRACE_LEVEL_NUM, message, args, **kws)


logging.Logger.trace = logger_trace

logger = logging.getLogger("nyaasi_plugin")
logger.propagate = False


def configure_logging(level_spec=None):
    """Configure the plugin logger level and ensure a single rotating file handler is attached."""
    target_level = resolve_log_level(LOG_LEVEL if level_spec is None else level_spec)
    logger.setLevel(target_level)
    if target_level >= OFF_LEVEL_NUM:
        logger.disabled = True
        return target_level
    logger.disabled = False

    if not logger.handlers:
        max_bytes = max(1024 * 1024, int(LOG_MAX_BYTES))
        backup_count = max(0, int(LOG_BACKUP_COUNT))
        formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
        candidate_dirs = []
        if '__file__' in globals():
            candidate_dirs.append(os.path.dirname(os.path.abspath(__file__)))
        candidate_dirs.append(os.path.expanduser('~'))
        for log_dir in candidate_dirs:
            try:
                log_file = os.path.join(log_dir, 'nyaasi_plugin.log')
                handler = logging.handlers.RotatingFileHandler(
                    log_file, maxBytes=max_bytes, backupCount=backup_count, encoding='utf-8'
                )
                handler.setFormatter(formatter)
                logger.addHandler(handler)
                break
            except Exception:
                continue
    return target_level


_SECRET_REDACT_PATTERNS = (
    (re.compile(r'(Bearer\s+)[A-Za-z0-9._\-]{12,}', re.IGNORECASE), r'\1[REDACTED]'),
    (re.compile(r'((?:access_token|client_secret|refresh_token)\s*[=:]\s*["\']?)[^\s&"\',}]+', re.IGNORECASE), r'\1[REDACTED]'),
)


class _SecretRedactingFilter(logging.Filter):
    def filter(self, record):
        if not LOG_REDACT_SECRETS:
            return True
        try:
            msg = record.getMessage()
            redacted = msg
            for pat, repl in _SECRET_REDACT_PATTERNS:
                redacted = pat.sub(repl, redacted)
            if redacted != msg:
                record.msg = redacted
                record.args = ()
        except Exception:
            pass
        return True


logger.addFilter(_SecretRedactingFilter())

CONFIG_SCHEMA = [
    # Search & Display
    {"key": "USE_MAGNET_LINKS", "group": "search", "type": "bool", "desc": "Use magnet links (True) or .torrent file links (False)."},
    {"key": "SHOW_NYAA_UTC_TIME", "group": "search", "type": "bool", "desc": "Display Nyaa.si UTC timestamps in Published On column."},
    {"key": "SHOW_RESULT_INDEX", "group": "search", "type": "bool", "desc": "Prefix selected/emitted torrents with 1-based sequential numbering [01]..[N]."},
    {"key": "AUTO_SELECT_MATCHED", "group": "search", "type": "bool", "desc": "Auto-select AniList matches on unfiltered searches without -al."},
    {"key": "AUTO_SELECT_BADGE", "group": "search", "type": "str", "desc": "Badge icon used for auto-selected AniList matches (default: 🌟)."},
    {"key": "BOLD_RESULT_INDEX", "group": "search", "type": "bool", "desc": "Render sequential numbers in zero-padded bold Unicode digits ([𝟎𝟏]..[𝐍])."},
    {"key": "NATURAL_SORT_ORDER", "group": "search", "type": "bool", "desc": "Sort results in Windows Explorer Natural Naming Sort Order (StrCmpLogicalW)."},
    {"key": "PIN_SELECTED_TO_TOP", "group": "search", "type": "bool", "desc": "Lead auto-selected rows with '#' so they always pin at the top of Name sort."},
    {"key": "PARALLEL_FETCHES", "group": "search", "type": "int", "min": 1, "max": 16, "desc": "Concurrent Nyaa.si page fetches per wave."},
    {"key": "FETCH_RETRIES", "group": "search", "type": "int", "min": 1, "max": 10, "desc": "Retry attempts per failed Nyaa.si page."},
    {"key": "MAX_PAGES", "group": "search", "type": "int", "min": 1, "max": 500, "desc": "Hard cap on Nyaa.si pages scanned per search."},
    {"key": "NYAA_CATEGORY", "group": "search", "type": "str", "desc": "Nyaa.si category code (1_2 = Anime - English-translated)."},
    {"key": "DEFAULT_QUERY", "group": "search", "type": "str", "desc": "Fallback query when search box contains only -f/-t or -al flags."},
    {"key": "NYAA_MIRRORS", "group": "search", "type": "list", "desc": "Ordered Nyaa.si mirror base URLs for automatic connection failover."},
    # AniList & Matching
    {"key": "ANILIST_STATUSES", "group": "anilist", "type": "list", "desc": "AniList categories to sync (CURRENT, COMPLETED, PLANNING, REPEATING, PAUSED, DROPPED)."},
    {"key": "ANILIST_MATCH_THRESHOLD", "group": "anilist", "type": "int", "min": 50, "max": 100, "desc": "Minimum title similarity % (90 = exact + >=90% fuzzy; 100 = exact only)."},
    {"key": "ANILIST_ROMAJI_EQUIVALENCE", "group": "anilist", "type": "bool", "desc": "Normalize Japanese romaji variants (wo/o, ou/oo/o, shi/si, etc.)."},
    {"key": "ANILIST_STRICT_SEASON_MATCH", "group": "anilist", "type": "bool", "desc": "Block cross-season franchise bleed (e.g. S1 matching un-added S6)."},
    {"key": "ANILIST_CUSTOM_ALIASES", "group": "anilist", "type": "list", "desc": "Custom shorthand titles always allowed during AniList matching."},
    {"key": "ANILIST_BLOCKLIST", "group": "anilist", "type": "list", "desc": "Noisy titles or synonyms to never match."},
    {"key": "ANILIST_FETCH_RELATIONS", "group": "anilist", "type": "bool", "desc": "Fetch AniList PREQUEL/SEQUEL relations, progress, and total episodes."},
    {"key": "ANILIST_UNWATCHED_ONLY", "group": "anilist", "type": "bool", "desc": "Only match/highlight episodes strictly greater than your AniList progress."},
    {"key": "ANILIST_SHOW_PROGRESS_BADGE", "group": "anilist", "type": "bool", "desc": "Append compact [Ep X/Y] progress tag to matched AniList torrents."},
    {"key": "ANILIST_NGRAM_PREFILTER", "group": "anilist", "type": "bool", "desc": "Use length-bucketed 3-gram pre-filtering for 10x+ faster fuzzy matching."},
    {"key": "ANILIST_ENHANCED_TOKENIZER", "group": "anilist", "type": "bool", "desc": "Use two-pass release tokenizer (strips v2/v3, OVA/SP, batch ranges, Dual-Audio)."},
    # Network & Mirrors
    {"key": "NYAA_REQUEST_TIMEOUT", "group": "network", "type": "int", "min": 3, "max": 120, "desc": "Per-request socket timeout (seconds) for mirror fallback fetches."},
    {"key": "NYAA_ADAPTIVE_RATE_LIMIT", "group": "network", "type": "bool", "desc": "Automatically downshift concurrency on HTTP 429 and recover gradually."},
    {"key": "NYAA_BACKOFF_BASE_SEC", "group": "network", "type": "float", "min": 0.1, "max": 30.0, "desc": "Base delay (seconds) for jittered exponential retry backoff."},
    {"key": "NYAA_CANCEL_LOOKAHEAD", "group": "network", "type": "bool", "desc": "Immediately cancel speculative look-ahead threads when min_ts is reached."},
    # Query, Dedup & Tiers
    {"key": "ENABLE_INLINE_OPERATORS", "group": "query", "type": "bool", "desc": "Enable inline search operators (-al:status, -min, -size, -dedup, -unwatched, -pin:off)."},
    {"key": "ENABLE_GROUP_DEDUP", "group": "query", "type": "bool", "desc": "Deduplicate identical show+episode torrents by GROUP_PRIORITY."},
    {"key": "GROUP_PRIORITY", "group": "query", "type": "list", "desc": "Preferred release group priority order (highest priority first)."},
    {"key": "ENABLE_STATUS_TIER_BADGES", "group": "query", "type": "bool", "desc": "Use distinct icons per AniList list status instead of a single star."},
    {"key": "STATUS_BADGE_CURRENT", "group": "query", "type": "str", "desc": "Badge for CURRENT (Currently Watching) entries."},
    {"key": "STATUS_BADGE_PLANNING", "group": "query", "type": "str", "desc": "Badge for PLANNING (Plan to Watch) entries."},
    {"key": "STATUS_BADGE_COMPLETED", "group": "query", "type": "str", "desc": "Badge for COMPLETED entries."},
    {"key": "STATUS_BADGE_REPEATING", "group": "query", "type": "str", "desc": "Badge for REPEATING (Rewatching) entries."},
    {"key": "STATUS_BADGE_PAUSED", "group": "query", "type": "str", "desc": "Badge for PAUSED entries."},
    # Auth, DPAPI, Cache, Alarms & Logging
    {"key": "ENABLE_UI_ALARM_SYSTEM", "group": "security", "type": "bool", "desc": "Display fail-fast alarm banners directly inside qBittorrent Search UI."},
    {"key": "ENABLE_UNMATCHED_ADVISORY_ALARM", "group": "security", "type": "bool", "desc": "Show advisory banners for 80%-89.9% near-misses and un-added seasons."},
    {"key": "ALARM_ABORT_ON_CRITICAL", "group": "security", "type": "bool", "desc": "Immediately halt fetching upon any critical alarm."},
    {"key": "ANILIST_CLIENT_ID", "group": "security", "type": "str", "desc": "AniList OAuth2 Client ID from anilist.co/settings/developer."},
    {"key": "ANILIST_CLIENT_SECRET", "group": "security", "type": "str", "secret": True, "desc": "Optional AniList OAuth2 Client Secret (for Authorization Code Grant)."},
    {"key": "ANILIST_REDIRECT_PORT", "group": "security", "type": "int", "min": 1024, "max": 65535, "desc": "Local loopback port for AniList OAuth2 callback."},
    {"key": "ANILIST_OAUTH_TIMEOUT", "group": "security", "type": "int", "min": 30, "max": 1800, "desc": "Seconds to wait for AniList browser OAuth2 approval."},
    {"key": "ANILIST_CACHE_TTL", "group": "security", "type": "int", "min": 0, "max": 86400, "desc": "Seconds before AniList title cache triggers refresh (0 = always refresh)."},
    {"key": "ANILIST_API_TIMEOUT", "group": "security", "type": "int", "min": 3, "max": 120, "desc": "HTTP timeout (seconds) for AniList GraphQL API requests."},
    {"key": "ANILIST_ENCRYPT_TOKEN_DPAPI", "group": "security", "type": "bool", "desc": "Encrypt AniList OAuth token with Windows DPAPI (crypt32.dll)."},
    {"key": "ANILIST_SWR_CACHE", "group": "security", "type": "bool", "desc": "Stale-While-Revalidate: use cached titles immediately while refreshing."},
    {"key": "ANILIST_PARALLEL_REFRESH", "group": "security", "type": "bool", "desc": "Refresh AniList in background thread so Page 1 never stalls."},
    {"key": "ANILIST_CACHE_LOCK", "group": "security", "type": "bool", "desc": "Use cross-process file lock around AniList cache refresh writes."},
    {"key": "LOG_LEVEL", "group": "security", "type": "choice", "choices": ["TRACE", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "OFF"], "desc": "Centralized plugin logging verbosity written to nyaasi_plugin.log."},
    {"key": "LOG_MAX_BYTES", "group": "security", "type": "int", "min": 1048576, "max": 104857600, "desc": "Maximum rotating log file size in bytes."},
    {"key": "LOG_BACKUP_COUNT", "group": "security", "type": "int", "min": 0, "max": 20, "desc": "Number of rotated log backup files to retain."},
    {"key": "LOG_REDACT_SECRETS", "group": "security", "type": "bool", "desc": "Redact Bearer tokens and OAuth secrets in nyaasi_plugin.log."},
]

_CONFIG_DEFAULTS = {item["key"]: globals()[item["key"]] for item in CONFIG_SCHEMA}
_ACTIVE_CONFIG_OVERRIDES = {}


def _coerce_config_value(item, raw_val):
    t = item["type"]
    if t == "bool":
        if isinstance(raw_val, bool):
            return raw_val
        if isinstance(raw_val, str):
            return raw_val.strip().lower() in ("1", "true", "yes", "on")
        return bool(raw_val)
    if t == "int":
        v = int(raw_val)
        if "min" in item:
            v = max(item["min"], v)
        if "max" in item:
            v = min(item["max"], v)
        return v
    if t == "float":
        v = float(raw_val)
        if "min" in item:
            v = max(item["min"], v)
        if "max" in item:
            v = min(item["max"], v)
        return v
    if t == "list":
        if isinstance(raw_val, str):
            return tuple(x.strip() for x in raw_val.split(",") if x.strip())
        if isinstance(raw_val, (list, tuple)):
            return tuple(str(x).strip() for x in raw_val if str(x).strip())
        return tuple(_CONFIG_DEFAULTS[item["key"]])
    if t == "choice":
        s = str(raw_val).strip().upper()
        return s if s in (item.get("choices") or ()) else _CONFIG_DEFAULTS[item["key"]]
    return str(raw_val)


def _load_external_config(config_path=None):
    """Load optional nyaasi_config.json overrides and apply validated values to module globals."""
    global _ACTIVE_CONFIG_OVERRIDES
    path = config_path or _find_data_file(ANILIST_CONFIG_FILENAME)
    data = _read_json_file(path)
    if not data:
        _ACTIVE_CONFIG_OVERRIDES = {}
        return {}
    schema_by_key = {item["key"]: item for item in CONFIG_SCHEMA}
    applied = {}
    for k, raw_v in data.items():
        if k not in schema_by_key:
            continue
        try:
            coerced = _coerce_config_value(schema_by_key[k], raw_v)
            globals()[k] = coerced
            applied[k] = coerced
        except Exception as exc:
            logger.warning("Ignoring invalid config override '%s': %s", k, exc)
    _ACTIVE_CONFIG_OVERRIDES = applied
    if "LOG_LEVEL" in applied:
        configure_logging(applied["LOG_LEVEL"])
    return applied


def _save_external_config(values_dict, config_path=None):
    """Validate and atomically persist user settings to nyaasi_config.json."""
    path = config_path or _find_data_file(ANILIST_CONFIG_FILENAME)
    schema_by_key = {item["key"]: item for item in CONFIG_SCHEMA}
    clean = {}
    for k, raw_v in (values_dict or {}).items():
        if k not in schema_by_key:
            continue
        coerced = _coerce_config_value(schema_by_key[k], raw_v)
        globals()[k] = coerced
        clean[k] = list(coerced) if isinstance(coerced, tuple) else coerced
    _atomic_write_json(path, clean, restrict_perms=False)
    _load_external_config(path)
    return path, len(clean)


def _reset_external_config(config_path=None):
    """Remove nyaasi_config.json and restore all module globals to built-in v4.0 defaults."""
    global _ACTIVE_CONFIG_OVERRIDES
    path = config_path or _find_data_file(ANILIST_CONFIG_FILENAME)
    if os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass
    for k, v in _CONFIG_DEFAULTS.items():
        globals()[k] = v
    _ACTIVE_CONFIG_OVERRIDES = {}
    configure_logging(LOG_LEVEL)
    return path


configure_logging(LOG_LEVEL)

from html.parser import HTMLParser

# import qBT modules
try:
    from novaprinter import prettyPrinter
    from helpers import retrieve_url
except ModuleNotFoundError:
    pass


# ============================================================================
#  ANILIST OAUTH2, GRAPHQL EXTRACTION & FUZZY TITLE MATCHING ENGINE
# ============================================================================

_ANILIST_GRAPHQL_URL = "https://graphql.anilist.co"
_ANILIST_AUTH_URL = "https://anilist.co/api/v2/oauth/authorize"
_ANILIST_TOKEN_URL = "https://anilist.co/api/v2/oauth/token"
_ANILIST_DEV_SETTINGS_URL = "https://anilist.co/settings/developer"
_ANILIST_USER_AGENT = "nyaasi-qbt-plugin/4.0"

_AL_RE = re.compile(r'(?:^|\s)-al(?=\s|$)', re.IGNORECASE)

_ANILIST_VIEWER_QUERY = """
query {
  Viewer {
    id
    name
  }
}
"""

_VALID_ANILIST_STATUSES = ("CURRENT", "COMPLETED", "REPEATING", "PAUSED", "PLANNING", "DROPPED")
_STATUS_DISPLAY_NAMES = {
    "CURRENT": "Currently Watching",
    "COMPLETED": "Completed Watching",
    "REPEATING": "Rewatching",
    "PAUSED": "Paused",
    "PLANNING": "Plan to Watch",
    "DROPPED": "Dropped",
}

_ANILIST_MEDIA_LIST_QUERY = """
query ($userId: Int!, $statuses: [MediaListStatus!]!, $chunk: Int!, $perChunk: Int!) {
  MediaListCollection(
    userId: $userId,
    type: ANIME,
    status_in: $statuses,
    chunk: $chunk,
    perChunk: $perChunk
  ) {
    hasNextChunk
    lists {
      name
      isCustomList
      status
      entries {
        id
        status
        progress
        media {
          id
          episodes
          title {
            romaji
            english
            native
            userPreferred
          }
          synonyms
        }
      }
    }
  }
}
"""

_ANILIST_MEDIA_LIST_QUERY_WITH_RELATIONS = """
query ($userId: Int!, $statuses: [MediaListStatus!]!, $chunk: Int!, $perChunk: Int!) {
  MediaListCollection(
    userId: $userId,
    type: ANIME,
    status_in: $statuses,
    chunk: $chunk,
    perChunk: $perChunk
  ) {
    hasNextChunk
    lists {
      name
      isCustomList
      status
      entries {
        id
        status
        progress
        media {
          id
          episodes
          title {
            romaji
            english
            native
            userPreferred
          }
          synonyms
          relations {
            edges {
              relationType
              node {
                id
                type
                title {
                  romaji
                  english
                }
              }
            }
          }
        }
      }
    }
  }
}
"""


def _normalize_anilist_statuses(statuses=None):
    """Normalize configured AniList MediaListStatus values into a deduplicated tuple."""
    raw = ANILIST_STATUSES if statuses is None else statuses
    if isinstance(raw, str):
        items = [part.strip() for part in raw.split(",")]
    else:
        try:
            items = list(raw)
        except TypeError:
            items = [raw]
    valid_set = set(_VALID_ANILIST_STATUSES)
    cleaned = []
    seen = set()
    for item in items:
        s = str(item or "").strip().upper()
        if s in valid_set and s not in seen:
            seen.add(s)
            cleaned.append(s)
    return tuple(cleaned) if cleaned else ("CURRENT", "COMPLETED", "PLANNING")


def _format_statuses_label(statuses):
    """Return a human-readable label for a sequence of AniList statuses."""
    norm = _normalize_anilist_statuses(statuses)
    return " + ".join(_STATUS_DISPLAY_NAMES.get(s, s) for s in norm)


def _resolve_data_dir():
    """Return a writable directory for AniList auth/cache files (plugin dir, fallback to home)."""
    candidates = []
    if '__file__' in globals():
        candidates.append(os.path.dirname(os.path.abspath(__file__)))
    candidates.append(os.getcwd())
    candidates.append(os.path.expanduser('~'))

    for path in candidates:
        if not path:
            continue
        try:
            if os.path.isdir(path) and os.access(path, os.W_OK):
                return path
        except Exception:
            continue
    return os.path.expanduser('~')


def _find_data_file(filename):
    """Find an existing data file in plugin dir, cwd, or home dir; otherwise return writable default."""
    candidates = []
    if '__file__' in globals():
        candidates.append(os.path.dirname(os.path.abspath(__file__)))
    candidates.append(os.getcwd())
    candidates.append(os.path.expanduser('~'))

    seen_dirs = set()
    for d in candidates:
        if not d or d in seen_dirs:
            continue
        seen_dirs.add(d)
        fp = os.path.join(d, filename)
        if os.path.isfile(fp):
            return fp
    return os.path.join(_resolve_data_dir(), filename)


def _atomic_write_json(filepath, payload, restrict_perms=False):
    """Write JSON atomically to disk, optionally restricting POSIX permissions to 0600."""
    parent = os.path.dirname(os.path.abspath(filepath))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    tmp_path = filepath + ".tmp.{0}".format(os.getpid())
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    if restrict_perms and os.name == "posix":
        try:
            os.chmod(tmp_path, 0o600)
        except OSError:
            pass
    os.replace(tmp_path, filepath)
    if restrict_perms and os.name == "posix":
        try:
            os.chmod(filepath, 0o600)
        except OSError:
            pass


def _read_json_file(filepath):
    """Read and return parsed JSON dict, or None if missing/corrupt."""
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _dpapi_available():
    return os.name == "nt"


def _dpapi_protect(plaintext):
    """Encrypt UTF-8 string using native Windows DPAPI (crypt32.dll::CryptProtectData)."""
    if os.name != "nt" or not plaintext:
        return None
    import ctypes
    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]
    raw = str(plaintext).encode("utf-8")
    in_buf = ctypes.create_string_buffer(raw, len(raw))
    in_blob = DATA_BLOB(len(raw), in_buf)
    out_blob = DATA_BLOB()
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    if not crypt32.CryptProtectData(ctypes.byref(in_blob), "nyaasi-anilist-token", None, None, None, 0x01, ctypes.byref(out_blob)):
        return None
    try:
        enc = ctypes.string_at(out_blob.pbData, out_blob.cbData)
        return base64.b64encode(enc).decode("ascii")
    finally:
        kernel32.LocalFree(out_blob.pbData)


def _dpapi_unprotect(b64_cipher):
    """Decrypt base64 DPAPI blob using native Windows crypt32.dll::CryptUnprotectData."""
    if os.name != "nt" or not b64_cipher:
        return None
    import ctypes
    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", ctypes.c_uint32), ("pbData", ctypes.POINTER(ctypes.c_char))]
    raw = base64.b64decode(str(b64_cipher).encode("ascii"))
    in_buf = ctypes.create_string_buffer(raw, len(raw))
    in_blob = DATA_BLOB(len(raw), in_buf)
    out_blob = DATA_BLOB()
    crypt32 = ctypes.windll.crypt32
    kernel32 = ctypes.windll.kernel32
    if not crypt32.CryptUnprotectData(ctypes.byref(in_blob), None, None, None, None, 0x01, ctypes.byref(out_blob)):
        return None
    try:
        dec = ctypes.string_at(out_blob.pbData, out_blob.cbData)
        return dec.decode("utf-8")
    finally:
        kernel32.LocalFree(out_blob.pbData)


def _save_auth_payload(auth_path, payload):
    """Persist AniList auth JSON, encrypting access_token via Windows DPAPI when enabled."""
    to_save = dict(payload or {})
    tok = to_save.get("access_token")
    if tok and ANILIST_ENCRYPT_TOKEN_DPAPI and _dpapi_available():
        enc = _dpapi_protect(tok)
        if enc:
            to_save.pop("access_token", None)
            to_save["access_token_dpapi"] = enc
            to_save["dpapi_protected"] = True
    _atomic_write_json(auth_path, to_save, restrict_perms=True)


def _load_auth_payload(auth_path):
    """Load AniList auth JSON, transparently decrypting Windows DPAPI-protected tokens."""
    data = _read_json_file(auth_path)
    if not data:
        return None
    if data.get("access_token_dpapi") and not data.get("access_token"):
        dec = _dpapi_unprotect(data["access_token_dpapi"])
        if dec:
            data = dict(data)
            data["access_token"] = dec
    return data


@contextlib.contextmanager
def _cross_process_lock(lock_path, timeout_sec=10.0):
    """Lightweight cross-process file lock (msvcrt on Windows, fcntl on POSIX)."""
    if not ANILIST_CACHE_LOCK:
        yield
        return
    fh = None
    locked = False
    try:
        parent = os.path.dirname(os.path.abspath(lock_path))
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        fh = open(lock_path, "a+b")
        deadline = time.time() + float(timeout_sec)
        while time.time() < deadline:
            try:
                if os.name == "nt":
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
                break
            except OSError:
                time.sleep(0.05)
        yield
    finally:
        if fh is not None:
            if locked:
                try:
                    if os.name == "nt":
                        import msvcrt
                        fh.seek(0)
                        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                    else:
                        import fcntl
                        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
                except OSError:
                    pass
            try:
                fh.close()
            except OSError:
                pass


_load_external_config()


def parse_anilist_flag(text):
    """Detect and strip standalone '-al' flag tokens from the search query.

    Returns (clean_query, anilist_enabled).
    """
    if not _AL_RE.search(text):
        return text, False
    clean = _AL_RE.sub(" ", text)
    clean = " ".join(clean.split())
    return clean, True


class AniListAPIError(RuntimeError):
    """Raised when an AniList API or OAuth2 request fails."""


def _anilist_graphql(query, variables=None, access_token=None, timeout=ANILIST_API_TIMEOUT):
    """Execute a POST request against the AniList GraphQL API using Python stdlib."""
    body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": _ANILIST_USER_AGENT,
    }
    if access_token:
        headers["Authorization"] = "Bearer " + access_token.strip()

    for attempt in range(1, 4):
        req = urllib.request.Request(
            _ANILIST_GRAPHQL_URL,
            data=body,
            headers=headers,
            method="POST",
        )
        t_req = time.time()
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
            elapsed = time.time() - t_req
            logger.debug("AniList GraphQL POST succeeded in %.2fs (attempt %d/3, %d bytes).", elapsed, attempt, len(raw))
            parsed = json.loads(raw)
            if parsed.get("errors"):
                msgs = [str(e.get("message", e)) for e in parsed["errors"]]
                logger.error("AniList GraphQL returned errors: %s", "; ".join(msgs))
                raise AniListAPIError("AniList GraphQL error: " + "; ".join(msgs))
            return parsed.get("data") or {}
        except urllib.error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            if exc.code == 429 and attempt < 3:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                try:
                    wait_s = min(60.0, max(1.0, float(retry_after)))
                except (TypeError, ValueError):
                    wait_s = 2.0 * attempt
                logger.warning("AniList rate-limited (HTTP 429); retrying in %.1fs.", wait_s)
                time.sleep(wait_s)
                continue
            raise AniListAPIError("AniList HTTP {0}: {1}".format(exc.code, err_body or exc.reason))
        except urllib.error.URLError as exc:
            if attempt < 3:
                wait_s = 1.0 * attempt
                logger.warning("AniList network error (%s); retrying in %.1fs (attempt %d/3).", exc.reason, wait_s, attempt)
                time.sleep(wait_s)
                continue
            logger.error("AniList network error after 3 attempts: %s", exc.reason)
            raise AniListAPIError("AniList network error: {0}".format(exc.reason))
        except Exception as exc:
            if isinstance(exc, AniListAPIError):
                raise
            raise AniListAPIError("AniList request failed: {0}".format(exc))
    raise AniListAPIError("AniList GraphQL request exhausted retries.")


def fetch_anilist_viewer(access_token, timeout=ANILIST_API_TIMEOUT):
    """Fetch the authenticated AniList user's id and name."""
    data = _anilist_graphql(_ANILIST_VIEWER_QUERY, access_token=access_token, timeout=timeout)
    viewer = data.get("Viewer")
    if not viewer or not viewer.get("id"):
        raise AniListAPIError("Could not resolve authenticated AniList Viewer profile.")
    return {"id": int(viewer["id"]), "name": str(viewer.get("name") or "")}


def _collect_media_titles(media):
    """Extract ALL anime titles exposed by the AniList API for a Media object.

    Captures:
      - title.romaji
      - title.english
      - title.native
      - title.userPreferred
      - synonyms (every entry)
    """
    title_obj = media.get("title") or {}
    raw_candidates = [
        title_obj.get("romaji"),
        title_obj.get("english"),
        title_obj.get("native"),
        title_obj.get("userPreferred"),
    ]
    synonyms = media.get("synonyms") or []
    if isinstance(synonyms, list):
        raw_candidates.extend(synonyms)

    unique_titles = []
    seen_exact = set()
    for candidate in raw_candidates:
        if not isinstance(candidate, str):
            continue
        cleaned = candidate.strip()
        if cleaned and cleaned not in seen_exact:
            seen_exact.add(cleaned)
            unique_titles.append(cleaned)

    rel_edges = ((media.get("relations") or {}).get("edges") or [])
    relations = []
    for edge in rel_edges:
        rtype = edge.get("relationType")
        node = edge.get("node") or {}
        if rtype in ("PREQUEL", "SEQUEL", "SIDE_STORY", "ALTERNATIVE") and node.get("type", "ANIME") == "ANIME":
            nt = node.get("title") or {}
            relations.append({
                "type": rtype,
                "id": node.get("id"),
                "romaji": (nt.get("romaji") or "").strip() or None,
                "english": (nt.get("english") or "").strip() or None,
            })

    return {
        "id": media.get("id"),
        "episodes": media.get("episodes"),
        "romaji": (title_obj.get("romaji") or "").strip() or None,
        "english": (title_obj.get("english") or "").strip() or None,
        "native": (title_obj.get("native") or "").strip() or None,
        "userPreferred": (title_obj.get("userPreferred") or "").strip() or None,
        "synonyms": [s.strip() for s in synonyms if isinstance(s, str) and s.strip()],
        "relations": relations,
        "all_titles": unique_titles,
    }


def fetch_anilist_anime_lists(access_token, user_id=None, username=None, statuses=None, timeout=ANILIST_API_TIMEOUT):
    """Extract all anime across the configured AniList categories (default: CURRENT + COMPLETED + PLANNING) and all API titles."""
    allowed_statuses = _normalize_anilist_statuses(statuses)
    allowed_set = set(allowed_statuses)

    if not user_id:
        viewer = fetch_anilist_viewer(access_token, timeout=timeout)
        user_id = viewer["id"]
        username = viewer["name"]

    anime_by_id = {}
    chunk = 1
    per_chunk = 500

    while True:
        t_chunk = time.time()
        gql_doc = _ANILIST_MEDIA_LIST_QUERY_WITH_RELATIONS if ANILIST_FETCH_RELATIONS else _ANILIST_MEDIA_LIST_QUERY
        try:
            data = _anilist_graphql(
                gql_doc,
                variables={
                    "userId": int(user_id),
                    "statuses": list(allowed_statuses),
                    "chunk": chunk,
                    "perChunk": per_chunk,
                },
                access_token=access_token,
                timeout=timeout,
            )
        except AniListAPIError:
            if gql_doc is _ANILIST_MEDIA_LIST_QUERY_WITH_RELATIONS:
                data = _anilist_graphql(
                    _ANILIST_MEDIA_LIST_QUERY,
                    variables={
                        "userId": int(user_id),
                        "statuses": list(allowed_statuses),
                        "chunk": chunk,
                        "perChunk": per_chunk,
                    },
                    access_token=access_token,
                    timeout=timeout,
                )
            else:
                raise
        collection = data.get("MediaListCollection") or {}
        lists = collection.get("lists") or []
        chunk_entries = sum(len(lst.get("entries") or []) for lst in lists)
        logger.debug(
            "AniList MediaListCollection chunk %d fetched in %.2fs (%d entries across %d lists, hasNextChunk=%s).",
            chunk, time.time() - t_chunk, chunk_entries, len(lists), bool(collection.get("hasNextChunk")),
        )
        for lst in lists:
            list_status = lst.get("status")
            entries = lst.get("entries") or []
            for entry in entries:
                entry_status = entry.get("status") or list_status
                if entry_status and entry_status not in allowed_set:
                    continue
                media = entry.get("media")
                if not media or not media.get("id"):
                    continue
                mid = int(media["id"])
                if mid not in anime_by_id:
                    info = _collect_media_titles(media)
                    info["status"] = entry_status or ""
                    info["progress"] = int(entry.get("progress") or 0)
                    anime_by_id[mid] = info

        if not collection.get("hasNextChunk"):
            break
        chunk += 1

    anime_list = list(anime_by_id.values())
    status_counts = {s: 0 for s in allowed_statuses}
    for item in anime_list:
        st = item.get("status")
        if st in status_counts:
            status_counts[st] += 1

    all_titles = []
    seen_titles = set()
    for item in anime_list:
        for t in item["all_titles"]:
            if t not in seen_titles:
                seen_titles.add(t)
                all_titles.append(t)

    return {
        "fetched_at": int(time.time()),
        "user_id": int(user_id),
        "username": username or "",
        "statuses": list(allowed_statuses),
        "status_counts": status_counts,
        "anime_count": len(anime_list),
        "title_count": len(all_titles),
        "anime": anime_list,
        "all_titles": all_titles,
    }


def fetch_anilist_currently_watching(access_token, user_id=None, username=None, timeout=ANILIST_API_TIMEOUT):
    """Backward-compatible alias for fetch_anilist_anime_lists using configured ANILIST_STATUSES."""
    return fetch_anilist_anime_lists(
        access_token,
        user_id=user_id,
        username=username,
        statuses=ANILIST_STATUSES,
        timeout=timeout,
    )


def _exchange_auth_code(client_id, client_secret, redirect_uri, code, timeout=ANILIST_API_TIMEOUT):
    """Exchange an OAuth2 authorization code for an AniList access token."""
    payload = json.dumps({
        "grant_type": "authorization_code",
        "client_id": str(client_id),
        "client_secret": str(client_secret),
        "redirect_uri": redirect_uri,
        "code": code,
    }).encode("utf-8")
    req = urllib.request.Request(
        _ANILIST_TOKEN_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": _ANILIST_USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        raise AniListAPIError("Token exchange failed (HTTP {0}): {1}".format(exc.code, err_body or exc.reason))
    if not data.get("access_token"):
        raise AniListAPIError("Token exchange response missing access_token.")
    return data


_OAUTH_CALLBACK_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AniList Authorization &mdash; Nyaa.si qBittorrent Plugin</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: #0b1622; color: #edf1f5; display: flex; align-items: center;
         justify-content: center; min-height: 100vh; margin: 0; }
  .card { background: #151f2e; border-radius: 10px; padding: 28px 34px; max-width: 480px;
          box-shadow: 0 12px 32px rgba(0,0,0,0.4); text-align: center; }
  h1 { margin: 0 0 10px; font-size: 20px; color: #3db4f2; }
  p { margin: 8px 0; font-size: 14px; color: #9fadbd; line-height: 1.5; }
  .ok { color: #68d639; font-weight: 600; }
  .err { color: #e85d75; font-weight: 600; }
</style>
</head>
<body>
<div class="card">
  <h1>Nyaa.si qBittorrent Plugin</h1>
  <p id="status">Completing AniList authorization&hellip;</p>
</div>
<script>
(function () {
  var statusEl = document.getElementById("status");
  var hash = window.location.hash ? window.location.hash.substring(1) : "";
  var params = new URLSearchParams(hash);
  var token = params.get("access_token");
  var expiresIn = params.get("expires_in");
  var err = params.get("error") || new URLSearchParams(window.location.search).get("error");
  var errDesc = params.get("error_description") || new URLSearchParams(window.location.search).get("error_description");

  if (token) {
    fetch("/token", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        access_token: token,
        expires_in: expiresIn ? parseInt(expiresIn, 10) : null
      })
    }).then(function (r) {
      if (!r.ok) throw new Error("Local server returned " + r.status);
      statusEl.className = "ok";
      statusEl.textContent = "AniList authorization complete! You can close this tab.";
      if (window.history && window.history.replaceState) {
        window.history.replaceState(null, "", "/callback");
      }
    }).catch(function (e) {
      statusEl.className = "err";
      statusEl.textContent = "Failed to hand off token to local script: " + e.message;
    });
  } else {
    var msg = err ? (err + (errDesc ? ": " + errDesc : "")) : "No access token found in redirect URL.";
    fetch("/token", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ error: msg })
    }).catch(function () {});
    statusEl.className = "err";
    statusEl.textContent = "Authorization failed: " + msg;
  }
})();
</script>
</body>
</html>
"""

_OAUTH_STATIC_RESULT_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AniList Authorization &mdash; Nyaa.si qBittorrent Plugin</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: #0b1622; color: #edf1f5; display: flex; align-items: center;
         justify-content: center; min-height: 100vh; margin: 0; }
  .card { background: #151f2e; border-radius: 10px; padding: 28px 34px; max-width: 480px;
          box-shadow: 0 12px 32px rgba(0,0,0,0.4); text-align: center; }
  h1 { margin: 0 0 10px; font-size: 20px; color: #3db4f2; }
  p { margin: 8px 0; font-size: 14px; line-height: 1.5; color: %s; font-weight: 600; }
</style>
</head>
<body>
<div class="card">
  <h1>Nyaa.si qBittorrent Plugin</h1>
  <p>%s</p>
</div>
</body>
</html>
"""


class _ReusableHTTPServer(http.server.HTTPServer):
    allow_reuse_address = True


def authorize_anilist(client_id, client_secret="", port=ANILIST_REDIRECT_PORT, timeout=ANILIST_OAUTH_TIMEOUT, open_browser=True):
    """Run an automatic local loopback OAuth2 flow with AniList and return the token payload."""
    client_id = str(client_id).strip()
    client_secret = str(client_secret or "").strip()
    if not client_id:
        raise AniListAPIError("ANILIST_CLIENT_ID is required for OAuth2 authorization.")

    redirect_uri = "http://127.0.0.1:{0}/callback".format(int(port))
    use_code_grant = bool(client_secret)
    oauth_state = secrets.token_urlsafe(24)
    result_box = {}
    done_event = threading.Event()

    class OAuthCallbackHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            logger.trace("OAuth loopback server: " + format, *args)

        def _send_html(self, html_str, code=200):
            raw = html_str.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _send_json(self, obj, code=200):
            raw = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path not in ("/callback", "/"):
                self.send_error(404, "Not Found")
                return

            qs = urllib.parse.parse_qs(parsed.query)
            if use_code_grant:
                if "code" in qs and qs["code"]:
                    try:
                        tok_data = _exchange_auth_code(
                            client_id, client_secret, redirect_uri, qs["code"][0]
                        )
                        result_box["access_token"] = tok_data["access_token"]
                        result_box["expires_in"] = tok_data.get("expires_in")
                        self._send_html(_OAUTH_STATIC_RESULT_HTML % (
                            "#68d639",
                            "AniList authorization complete! You can close this tab."
                        ))
                    except Exception as exc:
                        result_box["error"] = str(exc)
                        self._send_html(_OAUTH_STATIC_RESULT_HTML % (
                            "#e85d75",
                            "Authorization failed: " + str(exc)
                        ), code=500)
                    finally:
                        done_event.set()
                elif "error" in qs:
                    err_msg = qs["error"][0]
                    if "error_description" in qs and qs["error_description"]:
                        err_msg += ": " + qs["error_description"][0]
                    result_box["error"] = err_msg
                    self._send_html(_OAUTH_STATIC_RESULT_HTML % (
                        "#e85d75",
                        "Authorization denied: " + err_msg
                    ), code=400)
                    done_event.set()
                else:
                    self._send_html(_OAUTH_CALLBACK_HTML)
            else:
                # Implicit grant returns access_token in the URL #fragment, which JS posts to /token.
                self._send_html(_OAUTH_CALLBACK_HTML)

        def do_POST(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != "/token":
                self.send_error(404, "Not Found")
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                length = 0
            raw = self.rfile.read(max(0, length)).decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw) if raw else {}
            except ValueError:
                payload = {}

            if payload.get("access_token"):
                result_box["access_token"] = str(payload["access_token"]).strip()
                result_box["expires_in"] = payload.get("expires_in")
                self._send_json({"ok": True})
            else:
                result_box["error"] = str(payload.get("error") or "Missing access_token in callback.")
                self._send_json({"ok": False, "error": result_box["error"]}, code=400)
            done_event.set()

    server = _ReusableHTTPServer(("127.0.0.1", int(port)), OAuthCallbackHandler)
    server.timeout = 0.5

    def _serve():
        while not done_event.is_set():
            server.handle_request()

    srv_thread = threading.Thread(target=_serve, daemon=True)
    srv_thread.start()

    try:
        if use_code_grant:
            query_str = urllib.parse.urlencode({
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "state": oauth_state,
            })
        else:
            query_str = urllib.parse.urlencode({
                "client_id": client_id,
                "response_type": "token",
                "state": oauth_state,
            })
        auth_url = _ANILIST_AUTH_URL + "?" + query_str
        print("[AniList] Listening on {0}".format(redirect_uri))
        print("[AniList] Opening browser for authorization:\n  {0}".format(auth_url))
        if open_browser:
            try:
                webbrowser.open(auth_url, new=2)
            except Exception as exc:
                print("[AniList] Could not auto-open browser ({0}). Please open the URL above manually.".format(exc))

        if not done_event.wait(timeout=timeout):
            raise AniListAPIError("Timed out waiting for AniList browser authorization ({0}s).".format(timeout))
    finally:
        done_event.set()
        try:
            server.server_close()
        except Exception:
            pass

    if "error" in result_box:
        raise AniListAPIError("AniList authorization failed: " + result_box["error"])

    access_token = result_box.get("access_token")
    if not access_token:
        raise AniListAPIError("AniList authorization did not return an access token.")

    now = int(time.time())
    expires_in = result_box.get("expires_in")
    try:
        expires_at = now + int(expires_in) if expires_in else now + 31536000
    except (TypeError, ValueError):
        expires_at = now + 31536000

    return {
        "access_token": access_token,
        "expires_at": expires_at,
        "authorized_at": now,
        "client_id": client_id,
    }


_LAST_ANILIST_LOAD_STATUS = {"state": "ok", "message": "", "cache_age_sec": 0}


def _load_anilist_titles_for_search():
    """Load AniList titles for configured categories (default: CURRENT + COMPLETED) for a '-al' search.

    Refreshes live from AniList if the cache is missing, older than ANILIST_CACHE_TTL,
    or does not match the currently configured ANILIST_STATUSES, and falls back gracefully
    to the cached titles if the API is temporarily unreachable.
    """
    auth_path = _find_data_file(ANILIST_AUTH_FILENAME)
    cache_path = _find_data_file(ANILIST_CACHE_FILENAME)
    target_statuses = _normalize_anilist_statuses(ANILIST_STATUSES)

    auth = _load_auth_payload(auth_path)
    cache = _read_json_file(cache_path)

    cached_statuses = (
        _normalize_anilist_statuses(cache.get("statuses"))
        if (cache is not None and cache.get("statuses"))
        else ()
    )
    statuses_match = sorted(cached_statuses) == sorted(target_statuses)

    now = time.time()
    cache_fresh = (
        cache is not None
        and isinstance(cache.get("all_titles"), list)
        and statuses_match
        and ANILIST_CACHE_TTL > 0
        and (now - float(cache.get("fetched_at", 0))) < float(ANILIST_CACHE_TTL)
    )
    _LAST_ANILIST_LOAD_STATUS.update({"state": "ok", "message": "", "cache_age_sec": 0})
    if cache_fresh:
        logger.debug(
            "AniList cache HIT [%s] (%d anime, %d titles, age %.0fs / TTL %ds).",
            ", ".join(target_statuses),
            cache.get("anime_count", 0),
            len(cache["all_titles"]),
            now - float(cache.get("fetched_at", 0)),
            ANILIST_CACHE_TTL,
        )
        return cache

    if cache is None:
        miss_reason = "cache file missing"
    elif not statuses_match:
        miss_reason = "configured statuses changed ({0} -> {1})".format(
            ",".join(cached_statuses) or "none", ",".join(target_statuses)
        )
    elif ANILIST_CACHE_TTL <= 0:
        miss_reason = "ANILIST_CACHE_TTL=0"
    else:
        miss_reason = "cache expired (age %.0fs >= TTL %ds)" % (
            now - float(cache.get("fetched_at", 0)), ANILIST_CACHE_TTL
        )
    logger.debug("AniList cache MISS (%s); refreshing live from AniList GraphQL API.", miss_reason)

    # Stale-While-Revalidate (SWR): return expired cache immediately and refresh asynchronously
    if (
        ANILIST_SWR_CACHE
        and cache is not None
        and isinstance(cache.get("all_titles"), list)
        and statuses_match
        and auth
        and auth.get("access_token")
    ):
        def _bg_swr_refresh():
            try:
                with _cross_process_lock(cache_path + ".lock"):
                    fresh_bg = fetch_anilist_anime_lists(
                        auth["access_token"],
                        user_id=auth.get("user_id"),
                        username=auth.get("username"),
                        statuses=target_statuses,
                        timeout=ANILIST_API_TIMEOUT,
                    )
                    _atomic_write_json(cache_path, fresh_bg, restrict_perms=False)
                    logger.info("AniList SWR background refresh complete (%d anime).", fresh_bg.get("anime_count", 0))
            except Exception as bg_exc:
                logger.warning("AniList SWR background refresh failed: %s", bg_exc)

        threading.Thread(target=_bg_swr_refresh, daemon=True).start()
        _LAST_ANILIST_LOAD_STATUS.update({
            "state": "swr_revalidating",
            "message": "Using cached AniList while refreshing in background",
            "cache_age_sec": int(now - float(cache.get("fetched_at", now))),
        })
        return cache

    if auth and auth.get("access_token"):
        t_al = time.time()
        try:
            fresh = fetch_anilist_anime_lists(
                auth["access_token"],
                user_id=auth.get("user_id"),
                username=auth.get("username"),
                statuses=target_statuses,
                timeout=ANILIST_API_TIMEOUT,
            )
            al_elapsed = time.time() - t_al
            try:
                with _cross_process_lock(cache_path + ".lock"):
                    _atomic_write_json(cache_path, fresh, restrict_perms=False)
            except Exception as exc:
                logger.warning("Could not persist AniList cache: %s", exc)
            counts_str = ", ".join(
                "{0}={1}".format(s, fresh.get("status_counts", {}).get(s, 0))
                for s in target_statuses
            )
            logger.info(
                "Refreshed AniList [%s] lists for '%s' in %.2fs: %d anime (%s), %d titles.",
                ", ".join(target_statuses),
                fresh.get("username") or auth.get("user_id"),
                al_elapsed,
                fresh["anime_count"],
                counts_str,
                fresh["title_count"],
            )
            return fresh
        except Exception as exc:
            _LAST_ANILIST_LOAD_STATUS.update({"state": "api_error", "message": str(exc), "cache_age_sec": int(now - float((cache or {}).get("fetched_at", now)))})
            logger.warning("AniList live refresh failed after %.2fs (%s); checking local cache fallback.", time.time() - t_al, exc)

    if cache and isinstance(cache.get("all_titles"), list):
        if _LAST_ANILIST_LOAD_STATUS.get("state") == "api_error":
            _LAST_ANILIST_LOAD_STATUS["state"] = "stale_fallback"
        logger.info(
            "Using cached AniList list (%d titles).",
            len(cache["all_titles"]),
        )
        return cache

    if _LAST_ANILIST_LOAD_STATUS.get("state") != "api_error":
        _LAST_ANILIST_LOAD_STATUS.update({"state": "missing_auth_or_cache", "message": "No AniList authorization or cached title list found."})
    logger.warning(
        "AniList '-al' filter requested, but no authorization or cached list was found. "
        "Run 'python nyaasi.py' once to authorize your AniList account."
    )
    return {}


# --- Torrent Title Matching Engine (Exact + Romaji Equivalence + Configurable Fuzzy %) ---

_CJK_RE = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af]')
_FILE_EXT_RE = re.compile(r'\.(?:mkv|mp4|avi|webm|mov|ts|m4v|srt|ass|ssa|flac|zip|7z|rar)$', re.IGNORECASE)
_LEAD_BRACKET_RE = re.compile(r'^(?:\[[^\]]*\]|\([^)]*\))\s*')
_CRC_BRACKET_RE = re.compile(r'[\[(][0-9a-fA-F]{8}[\])]')
_TECH_BRACKET_RE = re.compile(
    r'[\[(][^\]\)]*(?:\b(?:1080p|720p|480p|2160p|4k|web-?dl|webrip|bdrip|bluray|blu-ray|'
    r'hevc|x264|x265|h\.?264|h\.?265|av1|avc|10-?bit|8-?bit|aac|flac|opus|eac3|ac3|ddp|'
    r'multi-?sub|multiple\s+subtitle|dual[- ]?audio|sub|subs|raw|batch|cr|amzn|nf|b-global|'
    r'eng|jpn|por-br|spa|fre|ger|ita|rus|ara)\b)[^\]\)]*[\])]',
    re.IGNORECASE,
)
_PAREN_SEGMENT_RE = re.compile(r'\(([^()]{3,})\)')
_EP_SPLIT_RE = re.compile(
    r'(?:\s+-\s+\d+(?:\.\d+)?(?:v\d+)?(?:\s|$|\(|\[)|'
    r'\s+s\d{1,2}e\d{1,3}(?:v\d+)?(?:\s|$|\(|\[)|'
    r'\s+(?:ep|episode)\s*\d+(?:\s|$|\(|\[)|'
    r'\s+\b(?:1080p|720p|480p|2160p|4k|web-?dl|webrip|bdrip|bluray)\b)',
    re.IGNORECASE,
)
_SEASON_TAIL_RE = re.compile(
    r'^(?P<base>.+?)\s+(?:(?P<ord>\d+)(?:st|nd|rd|th)\s+season|season\s+(?P<snum>\d+)|s0?(?P<sshort>\d+)|(?P<roman>ii|iii|iv|v))$'
)
_PART_TAIL_RE = re.compile(r'^(?P<base>.+?)\s+(?:part|cour)\s+\d+$')
_ROMAN_TO_INT = {"ii": 2, "iii": 3, "iv": 4, "v": 5}
_INT_TO_ROMAN = {2: "ii", 3: "iii", 4: "iv", 5: "v"}


def _strip_diacritics(text):
    """Strip combining accent/macron marks from Latin letters while keeping CJK intact."""
    if _CJK_RE.search(text):
        out = []
        for ch in text:
            if ord(ch) < 0x3000:
                decomp = unicodedata.normalize("NFKD", ch)
                out.append("".join(c for c in decomp if not unicodedata.combining(c)))
            else:
                out.append(ch)
        return "".join(out)
    decomp = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomp if not unicodedata.combining(c))


def _normalize_title_text(text):
    """Normalize a title or torrent name for reliable cross-format matching."""
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", str(text))
    s = _strip_diacritics(s)
    s = s.replace("\u00d7", " x ").replace("\u2715", " x ").replace("\u2716", " x ")
    s = re.sub(r"['\u2019`]", "", s)
    s = re.sub(r"[\W_]+", " ", s, flags=re.UNICODE)
    return " ".join(s.lower().split())


def _romaji_canonical(norm_text):
    """Canonicalize common Japanese romaji spelling/particle differences.

    Maps e.g. 'wo' <-> 'o', 'ou'/'oo' <-> 'o', 'uu' <-> 'u', 'shi' <-> 'si',
    'chi' <-> 'ti', 'tsu' <-> 'tu', 'fu' <-> 'hu', 'ji' <-> 'zi'.
    """
    if not norm_text or _CJK_RE.search(norm_text):
        return norm_text
    tokens = []
    for tok in norm_text.split():
        if tok == "wo":
            tokens.append("o")
            continue
        t = tok
        t = t.replace("ou", "o").replace("oo", "o").replace("uu", "u")
        t = t.replace("shi", "si").replace("chi", "ti").replace("tsu", "tu")
        t = t.replace("fu", "hu").replace("ji", "zi")
        t = re.sub(r"n([bmp])", r"m\1", t)
        tokens.append(t)
    return " ".join(tokens)


def _has_cjk(text):
    return bool(_CJK_RE.search(text))


def _expand_title_variants(raw_title):
    """Generate normalized exact, Roman-numeral, and season-equivalent variants (longest first)."""
    norm = _normalize_title_text(raw_title)
    if not norm:
        return []

    variants = {norm}

    # Handle season designators: "2nd season" / "season 2" / "s2" / "ii" <-> all equivalents
    m = _SEASON_TAIL_RE.match(norm)
    if m:
        base = m.group("base").strip()
        roman = m.group("roman")
        if roman:
            n = _ROMAN_TO_INT.get(roman)
        else:
            num_str = m.group("ord") or m.group("snum") or m.group("sshort")
            try:
                n = int(num_str)
            except (TypeError, ValueError):
                n = None
        if base and n and n >= 1:
            suffix = "st" if n == 1 else ("nd" if n == 2 else ("rd" if n == 3 else "th"))
            variants.add("{0} season {1}".format(base, n))
            variants.add("{0} {1}{2} season".format(base, n, suffix))
            variants.add("{0} s{1}".format(base, n))
            variants.add("{0} s{1:02d}".format(base, n))
            variants.add("{0} {1}".format(base, n))
            if n in _INT_TO_ROMAN:
                variants.add("{0} {1}".format(base, _INT_TO_ROMAN[n]))
            # Continuous-numbered releases often omit "2nd Season" (only allow for distinctive bases)
            if (len(base.split()) >= 2 and len(base) >= 5) or len(base) >= 8:
                variants.add(base)

    pm = _PART_TAIL_RE.match(norm)
    if pm:
        base = pm.group("base").strip()
        if (len(base.split()) >= 2 and len(base) >= 5) or len(base) >= 8:
            variants.add(base)

    # Order longest/exact original first so full titles match before shortened base forms
    ordered = sorted((v for v in variants if v), key=lambda x: (x != norm, -len(x), x))
    return ordered


def _extract_torrent_surfaces(torrent_name):
    """Return (core_head_norm, core_norm, full_norm, candidate_segments) for a Nyaa.si torrent name."""
    s = _FILE_EXT_RE.sub("", str(torrent_name or "").strip())
    # Strip CRC32 hashes like [A1B2C3D4] from all surfaces so hex hashes never false-match
    s_no_crc = _CRC_BRACKET_RE.sub(" ", s)

    # Strip leading [ReleaseGroup] / (ReleaseGroup) tags
    s_no_lead = s_no_crc
    while True:
        updated = _LEAD_BRACKET_RE.sub("", s_no_lead, count=1)
        if updated == s_no_lead:
            break
        s_no_lead = updated

    # Full surface keeps parenthesized alternate titles while removing leading group and CRC
    full_norm = _normalize_title_text(s_no_lead)

    # Core surface removes technical tags like [1080p], [Multiple Subtitle], (Web 1080p)
    core_raw = _TECH_BRACKET_RE.sub(" ", s_no_lead)
    core_norm = _normalize_title_text(core_raw)

    # Head surface stops before episode / SxxExx / resolution tokens
    ep_m = _EP_SPLIT_RE.search(core_raw)
    head_raw = core_raw[:ep_m.start()] if ep_m else core_raw
    core_head_norm = _normalize_title_text(head_raw) or core_norm

    # Build clean title segments for percentage similarity matching (main head, dual-title splits, paren alt titles)
    segments = []
    seen_seg = set()

    def _add_seg(val):
        if val and val not in seen_seg:
            seen_seg.add(val)
            segments.append(val)

    _add_seg(core_head_norm)
    for part in re.split(r'\s*(?:/|\|)\s*', head_raw):
        _add_seg(_normalize_title_text(part))
    for pm in _PAREN_SEGMENT_RE.finditer(core_raw):
        _add_seg(_normalize_title_text(pm.group(1)))

    return core_head_norm, core_norm, full_norm, segments


def _fuzzy_similarity_pct(target, candidate, min_ratio):
    """Return whole-segment similarity percentage (0..100) between target and candidate.

    Compares the full normalized segment rather than sliding sub-windows so trailing
    arc/season subtitles (e.g. 'Steel Ball Run', '3rd Season') are never silently
    truncated into false-positive matches against earlier seasons.
    """
    if not target or not candidate:
        return 0.0
    if target == candidate:
        return 100.0

    t_len, c_len = len(target), len(candidate)
    if min(t_len, c_len) / float(max(t_len, c_len)) < min_ratio:
        return 0.0
    sm = difflib.SequenceMatcher(None, target, candidate)
    if sm.real_quick_ratio() < min_ratio or sm.quick_ratio() < min_ratio:
        return 0.0
    return sm.ratio() * 100.0


_SUBTITLE_SPLIT_RE = re.compile(r'\s*[:\uff1a]\s*|\s+[~\uff5e]\s+')
_ENTRY_SEASON_RE = re.compile(
    r'(?:\b(?P<ord>\d{1,2})(?:st|nd|rd|th)\s+season\b|'
    r'\bseason\s+(?P<snum>\d{1,2})\b|'
    r'\bs0?(?P<sshort>\d{1,2})\b|'
    r'\s+(?P<roman>ii|iii|iv|v)$)',
    re.IGNORECASE,
)
_GENERIC_SYNONYM_STOPWORDS = frozenset({
    "ova", "oad", "ona", "special", "specials", "movie", "film", "part",
    "season", "episode", "extra", "extras", "bonus", "recap", "preview",
    "tv", "the", "and", "plus", "new", "remake", "reboot", "final", "end",
})
_FRAGMENT_SYNONYM_RE = re.compile(r'^\d+\s*(?:&|\+|and)\s*', re.IGNORECASE)


def _extract_season_number_from_torrent(torrent_name):
    """Return explicit season integer (e.g. 2, 3, 6) from torrent_name, or None if unnumbered/S01."""
    if not torrent_name:
        return None
    s = _FILE_EXT_RE.sub("", str(torrent_name))
    s = _CRC_BRACKET_RE.sub(" ", s)
    m_sxe = re.search(r'\bS0?(\d{1,2})E\d{1,3}\b', s, re.IGNORECASE)
    if m_sxe:
        n = int(m_sxe.group(1))
        return n if n >= 1 else None
    m_ord = re.search(r'\b(\d{1,2})(?:st|nd|rd|th)\s+season\b', s, re.IGNORECASE)
    if m_ord:
        return int(m_ord.group(1))
    m_snum = re.search(r'\bseason\s+(\d{1,2})\b', s, re.IGNORECASE)
    if m_snum:
        return int(m_snum.group(1))
    core_head, _, _, _ = _extract_torrent_surfaces(torrent_name)
    m_rom = re.search(r'\s+(ii|iii|iv|v)$', core_head)
    if m_rom:
        return _ROMAN_TO_INT.get(m_rom.group(1))
    return None


_EP_NUM_PATTERNS = (
    re.compile(r'\bS\d{1,2}E(\d{1,3})(?:v\d+)?\b', re.IGNORECASE),
    re.compile(r'\s-\s(\d{1,3})(?:\.\d+)?(?:v\d+)?(?:\s|$|\(|\[)'),
    re.compile(r'\b(?:ep|episode)\s*(\d{1,3})(?:v\d+)?\b', re.IGNORECASE),
)
_BATCH_RANGE_RE = re.compile(r'\b(?:batch|\d{1,3}\s*(?:-|~)\s*\d{1,3}|complete\s+series)\b', re.IGNORECASE)


def _extract_episode_number_from_torrent(torrent_name):
    """Extract integer episode number from a single-episode torrent name, or None for batches/movies."""
    if not torrent_name or _BATCH_RANGE_RE.search(str(torrent_name)):
        return None
    s = _CRC_BRACKET_RE.sub(" ", _FILE_EXT_RE.sub("", str(torrent_name)))
    for pat in _EP_NUM_PATTERNS:
        m = pat.search(s)
        if m:
            try:
                return int(m.group(1))
            except ValueError:
                return None
    return None


def _trigrams(text):
    """Return set of 3-character n-grams for fast fuzzy candidate pre-filtering."""
    s = "  " + str(text or "") + "  "
    if len(s) < 3:
        return {s}
    return {s[i:i + 3] for i in range(len(s) - 2)}


def _extract_season_number_from_title(norm_title):
    """Return explicit season integer from a normalized AniList title, or None if Season 1/unnumbered."""
    if not norm_title:
        return None
    m = _ENTRY_SEASON_RE.search(norm_title)
    if not m:
        return None
    if m.group("roman"):
        return _ROMAN_TO_INT.get(m.group("roman").lower())
    num_str = m.group("ord") or m.group("snum") or m.group("sshort")
    try:
        n = int(num_str)
        return n if n >= 1 else None
    except (TypeError, ValueError):
        return None


def _is_valid_short_latin_term(variant):
    """Return True iff a <=3-char Latin/digit variant is a safe short title/acronym."""
    if not variant:
        return False
    compact = variant.replace(" ", "")
    if len(compact) < 2:
        return False
    if compact.isdigit():
        return False
    if variant in _GENERIC_SYNONYM_STOPWORDS:
        return False
    return True


def _is_safe_synonym(raw_synonym):
    """Deterministic quality gate for community-contributed AniList synonyms.

    Rejects pure-numeric fragments ('2', '3'), 1-char Latin tokens, comma-split
    garbage ('3 & Plus 1'), and generic single-word dictionary stopwords ('ova', 'special').
    Official romaji/english/native/userPreferred titles bypass this filter.
    """
    if not raw_synonym:
        return False
    raw_s = str(raw_synonym).strip()
    if not raw_s:
        return False
    if _FRAGMENT_SYNONYM_RE.match(raw_s):
        return False
    norm = _normalize_title_text(raw_s)
    if not norm:
        return False
    if _has_cjk(norm):
        return True
    compact = norm.replace(" ", "")
    if compact.isdigit() or len(compact) < 2:
        return False
    if norm in _GENERIC_SYNONYM_STOPWORDS:
        return False
    return True


def _extract_subtitle_prefixes(raw_title):
    """Extract a distinctive main-title prefix before a subtitle delimiter (':' / '~')."""
    if not raw_title:
        return []
    parts = _SUBTITLE_SPLIT_RE.split(str(raw_title).strip(), maxsplit=1)
    if len(parts) != 2:
        return []
    left, right = parts[0].strip(), parts[1].strip()
    if not left or not right:
        return []
    pre_norm = _normalize_title_text(left)
    if not pre_norm:
        return []
    if _has_cjk(pre_norm):
        return [pre_norm] if len(pre_norm) >= 4 else []
    compact = pre_norm.replace(" ", "")
    if compact.isdigit() or pre_norm in _GENERIC_SYNONYM_STOPWORDS:
        return []
    words = pre_norm.split()
    if (len(words) >= 2 and len(pre_norm) >= 10) or len(pre_norm) >= 12:
        return [pre_norm]
    return []


class AniListTitleMatcher(object):
    """Matches Nyaa.si torrent names against configured AniList anime titles.

    v3.2 Hardened Architecture (3-Edge-Case Defense):
      1. Missing/unofficial shorthand -> Safe distinctive colon-prefix extraction +
         user-editable ANILIST_CUSTOM_ALIASES.
      2. Multi-season franchise overlap -> Whole-segment fuzzy matching (no arc-truncating
         sliding window), franchise-aware prefix deduplication, and explicit Season N
         conflict rejection (ANILIST_STRICT_SEASON_MATCH).
      3. Dirty community synonyms -> Deterministic Synonym Quality Gate, exact-only
         <=3-char acronym matching, ANILIST_BLOCKLIST, and traceable DEBUG match logging.
    """

    def __init__(self, titles_or_cache, threshold_pct=None, romaji_equivalence=None,
                 strict_season_match=None, custom_aliases=None, blocklist=None):
        self._score_cache = {}
        self._cache_lock = threading.Lock()

        raw_thresh = ANILIST_MATCH_THRESHOLD if threshold_pct is None else threshold_pct
        try:
            self.threshold_pct = max(0.0, min(100.0, float(raw_thresh)))
        except (TypeError, ValueError):
            self.threshold_pct = 90.0
        self.min_ratio = self.threshold_pct / 100.0
        self.romaji_equivalence = (
            ANILIST_ROMAJI_EQUIVALENCE if romaji_equivalence is None else bool(romaji_equivalence)
        )
        self.strict_season_match = (
            ANILIST_STRICT_SEASON_MATCH if strict_season_match is None else bool(strict_season_match)
        )

        raw_blocklist = ANILIST_BLOCKLIST if blocklist is None else blocklist
        self._blocklist_norm = set()
        for b in (raw_blocklist or ()):
            bn = _normalize_title_text(b)
            if bn:
                self._blocklist_norm.add(bn)

        raw_aliases = ANILIST_CUSTOM_ALIASES if custom_aliases is None else custom_aliases
        alias_list = []
        if isinstance(raw_aliases, dict):
            for k, v in raw_aliases.items():
                if k:
                    alias_list.append(str(k))
                if v:
                    alias_list.append(str(v))
        elif raw_aliases:
            alias_list = [str(a) for a in raw_aliases if a]

        structured_entries = []
        self.raw_titles = []
        if isinstance(titles_or_cache, dict) and isinstance(titles_or_cache.get("anime"), list):
            for entry in titles_or_cache["anime"]:
                if not isinstance(entry, dict):
                    continue
                official = []
                for field in ("romaji", "english", "native", "userPreferred"):
                    val = entry.get(field)
                    if val and str(val).strip():
                        official.append(str(val).strip())
                syns = []
                for syn in (entry.get("synonyms") or []):
                    if _is_safe_synonym(syn):
                        syns.append(str(syn).strip())
                entry_titles = official + syns
                self.raw_titles.extend(entry_titles)
                entry_seasons = set()
                for t in official:
                    sn = _extract_season_number_from_title(_normalize_title_text(t))
                    if sn is not None:
                        entry_seasons.add(sn)
                if not entry_seasons:
                    entry_seasons.add(1)
                structured_entries.append({
                    "id": entry.get("id"),
                    "status": entry.get("status") or "",
                    "progress": int(entry.get("progress") or 0),
                    "episodes": entry.get("episodes"),
                    "relations": entry.get("relations") or [],
                    "titles": entry_titles,
                    "seasons": entry_seasons,
                })
        elif isinstance(titles_or_cache, dict) and isinstance(titles_or_cache.get("all_titles"), list):
            for t in titles_or_cache["all_titles"]:
                if _is_safe_synonym(t):
                    self.raw_titles.append(str(t).strip())
                    sn = _extract_season_number_from_title(_normalize_title_text(t))
                    structured_entries.append({
                        "id": None,
                        "status": "",
                        "titles": [str(t).strip()],
                        "seasons": {sn} if sn is not None else {1},
                    })
        elif isinstance(titles_or_cache, (list, tuple, set)):
            for t in titles_or_cache:
                if _is_safe_synonym(t):
                    self.raw_titles.append(str(t).strip())
                    sn = _extract_season_number_from_title(_normalize_title_text(t))
                    structured_entries.append({
                        "id": None,
                        "status": "",
                        "titles": [str(t).strip()],
                        "seasons": {sn} if sn is not None else {1},
                    })

        for alias in alias_list:
            alias_s = alias.strip()
            if alias_s:
                self.raw_titles.append(alias_s)
                structured_entries.append({
                    "id": "custom",
                    "status": "ALIAS",
                    "titles": [alias_s],
                    "seasons": None,
                })

        self._cjk_short = {}
        self._cjk_terms = {}
        self._latin_short = {}
        self._latin_terms = {}
        self._latin_compact = {}
        self._prefix_exact = {}
        self._prefix_compact = {}
        self._prefix_romaji_exact = {}
        self._fuzzy_latin = []
        self._fuzzy_romaji = []
        self._fuzzy_romaji_map = {}
        self._fuzzy_cjk = []
        self._variant_meta = {}

        def _merge_seasons(store, key, seasons):
            if key not in store:
                store[key] = None if seasons is None else set(seasons)
            elif store[key] is None or seasons is None:
                store[key] = None
            else:
                store[key].update(seasons)

        # Count how many distinct anime entries share each extracted colon prefix
        prefix_entry_count = {}
        for ent in structured_entries:
            ent_prefixes = set()
            for raw in ent["titles"]:
                for pre in _extract_subtitle_prefixes(raw):
                    ent_prefixes.add(pre)
            for pre in ent_prefixes:
                prefix_entry_count[pre] = prefix_entry_count.get(pre, 0) + 1

        for ent in structured_entries:
            ent_seasons = ent["seasons"]
            meta_tag = ""
            if ent["id"] is not None:
                meta_tag = "id={0}, {1}".format(ent["id"], ent["status"]) if ent["status"] else "id={0}".format(ent["id"])

            for raw in ent["titles"]:
                for variant in _expand_title_variants(raw):
                    if variant in self._blocklist_norm:
                        continue
                    v_season = _extract_season_number_from_title(variant)
                    eff_seasons = ent_seasons if v_season is None else ({v_season} if ent_seasons is not None else None)
                    if variant not in self._variant_meta and meta_tag:
                        self._variant_meta[variant] = meta_tag

                    if _has_cjk(variant):
                        if len(variant) <= 1:
                            _merge_seasons(self._cjk_short, variant, eff_seasons)
                        else:
                            is_new = variant not in self._cjk_terms
                            _merge_seasons(self._cjk_terms, variant, eff_seasons)
                            if is_new and len(variant) >= 3:
                                self._fuzzy_cjk.append(variant)
                    else:
                        if len(variant) <= 3:
                            if _is_valid_short_latin_term(variant):
                                _merge_seasons(self._latin_short, variant, eff_seasons)
                        elif " " not in variant:
                            # Single-word Latin titles (e.g. 'Another', 'Monster', 'Orange', 'Gate')
                            # must match ONLY by exact full head/segment equality, NEVER as a loose
                            # substring inside unrelated multi-word titles like '... in Another World'.
                            is_new = variant not in self._latin_short
                            _merge_seasons(self._latin_short, variant, eff_seasons)
                            if is_new:
                                self._fuzzy_latin.append(variant)
                        else:
                            is_new = variant not in self._latin_terms
                            _merge_seasons(self._latin_terms, variant, eff_seasons)
                            if is_new:
                                self._fuzzy_latin.append(variant)
                            compact = variant.replace(" ", "")
                            if len(compact) >= 5:
                                if compact not in self._latin_compact:
                                    self._latin_compact[compact] = (variant, None if eff_seasons is None else set(eff_seasons))
                                else:
                                    old_v, old_s = self._latin_compact[compact]
                                    if old_s is not None:
                                        if eff_seasons is None:
                                            self._latin_compact[compact] = (old_v, None)
                                        else:
                                            old_s.update(eff_seasons)
                            if self.romaji_equivalence:
                                rc = _romaji_canonical(variant)
                                if rc and len(rc) >= 4 and rc not in self._fuzzy_romaji_map:
                                    self._fuzzy_romaji_map[rc] = variant
                                    self._fuzzy_romaji.append(rc)

                for pre in _extract_subtitle_prefixes(raw):
                    if pre in self._blocklist_norm or pre in self._latin_terms:
                        continue
                    if prefix_entry_count.get(pre, 0) > 1:
                        continue
                    _merge_seasons(self._prefix_exact, pre, ent_seasons)
                    if pre not in self._variant_meta and meta_tag:
                        self._variant_meta[pre] = meta_tag
                    if not _has_cjk(pre):
                        pcompact = pre.replace(" ", "")
                        if len(pcompact) >= 5 and pcompact not in self._prefix_compact:
                            self._prefix_compact[pcompact] = (pre, None if ent_seasons is None else set(ent_seasons))
                        if self.romaji_equivalence:
                            prc = _romaji_canonical(pre)
                            if prc and len(prc) >= 4 and prc not in self._prefix_romaji_exact:
                                self._prefix_romaji_exact[prc] = (pre, None if ent_seasons is None else set(ent_seasons))

        self._latin_terms_list = [(" " + v + " ", v, s) for v, s in self._latin_terms.items()]
        self._cjk_terms_list = list(self._cjk_terms.items())
        self._entry_meta_by_id = {
            str(ent["id"]): {
                "id": ent["id"],
                "status": ent.get("status") or "",
                "progress": int(ent.get("progress") or 0),
                "episodes": ent.get("episodes"),
                "relations": ent.get("relations") or [],
            }
            for ent in structured_entries if ent.get("id") is not None
        }
        self._trigram_latin = {}
        self._trigram_romaji = {}
        if ANILIST_NGRAM_PREFILTER:
            for idx_l, lv in enumerate(self._fuzzy_latin):
                for tg in _trigrams(lv):
                    self._trigram_latin.setdefault(tg, []).append(idx_l)
            for idx_r, rv in enumerate(self._fuzzy_romaji):
                for tg in _trigrams(rv):
                    self._trigram_romaji.setdefault(tg, []).append(idx_r)

    def _season_compatible(self, torrent_season, allowed_seasons):
        """Return True iff torrent_season is compatible with allowed_seasons under strict_season_match."""
        if not self.strict_season_match:
            return True
        if torrent_season is None or torrent_season <= 1:
            return True
        if allowed_seasons is None:
            return True
        return torrent_season in allowed_seasons

    def _format_label(self, term, tag=""):
        meta = self._variant_meta.get(term, "")
        label = "{0} [{1}]".format(term, tag) if tag else term
        return "{0} ({1})".format(label, meta) if meta else label

    def __bool__(self):
        return bool(
            self._cjk_short or self._cjk_terms or self._latin_short
            or self._latin_terms or self._prefix_exact
        )


    def match_details(self, torrent_name):
        """Return (score_pct, matched_term) for torrent_name against AniList titles."""
        if not self or not torrent_name:
            return 0.0, ""

        with self._cache_lock:
            cached = self._score_cache.get(torrent_name)
        if cached is not None:
            return cached

        result = self._compute_match_details(torrent_name)
        with self._cache_lock:
            self._score_cache[torrent_name] = result
        return result

    def match_score(self, torrent_name):
        """Return best match percentage (0.0 to 100.0) for torrent_name against AniList titles."""
        return self.match_details(torrent_name)[0]

    def match_full_info(self, torrent_name):
        """Return (score_pct, matched_term, meta_dict) including status, progress, episodes, and unwatched verdict."""
        sc, term = self.match_details(torrent_name)
        meta = {"id": None, "status": "", "progress": 0, "episodes": None, "torrent_ep": _extract_episode_number_from_torrent(torrent_name), "is_unwatched": True}
        m_id = re.search(r'id=(\d+)', term or "")
        if m_id and m_id.group(1) in self._entry_meta_by_id:
            em = self._entry_meta_by_id[m_id.group(1)]
            meta.update({
                "id": em["id"],
                "status": em["status"],
                "progress": em["progress"],
                "episodes": em["episodes"],
            })
            if meta["torrent_ep"] is not None and em["progress"] > 0:
                meta["is_unwatched"] = (meta["torrent_ep"] > em["progress"])
        return sc, term, meta

    def _ngram_candidates(self, query_str, pool, index_map):
        """Shortlist fuzzy candidates via 3-gram overlap + length ratio bound."""
        if not ANILIST_NGRAM_PREFILTER or not index_map or len(pool) <= 64:
            return pool
        qlen = len(query_str)
        if qlen < 3:
            return pool
        min_len = int(qlen * self.min_ratio)
        max_len = int(qlen / max(0.01, self.min_ratio)) + 1
        hits = {}
        q_tgs = _trigrams(query_str)
        for tg in q_tgs:
            for idx in index_map.get(tg, ()):
                hits[idx] = hits.get(idx, 0) + 1
        min_shared = max(1, int(len(q_tgs) * max(0.25, self.min_ratio - 0.35)))
        out = []
        for idx, cnt in hits.items():
            if cnt >= min_shared:
                cand = pool[idx]
                if min_len <= len(cand) <= max_len:
                    out.append(cand)
        return out

    def _compute_match_details(self, torrent_name):
        core_head_norm, core_norm, full_norm, segments = _extract_torrent_surfaces(torrent_name)

        if self._blocklist_norm:
            for seg in segments:
                if seg in self._blocklist_norm:
                    return 0.0, ""

        torrent_season = _extract_season_number_from_torrent(torrent_name)
        core_pad = " " + core_norm + " "
        full_pad = " " + full_norm + " "

        # 1. Exact 100% fast-path checks (season-aligned)
        for term, seasons in self._cjk_terms_list:
            if (term in core_norm or term in full_norm) and self._season_compatible(torrent_season, seasons):
                return 100.0, self._format_label(term)
        if core_head_norm in self._cjk_short and self._season_compatible(torrent_season, self._cjk_short[core_head_norm]):
            return 100.0, self._format_label(core_head_norm)
        for padded, variant, seasons in self._latin_terms_list:
            if (padded in core_pad or padded in full_pad) and self._season_compatible(torrent_season, seasons):
                return 100.0, self._format_label(variant)
        for seg in segments:
            if seg in self._latin_short and self._season_compatible(torrent_season, self._latin_short[seg]):
                return 100.0, self._format_label(seg, "exact-word")
        for seg in segments:
            if seg in self._prefix_exact and self._season_compatible(torrent_season, self._prefix_exact[seg]):
                return 100.0, self._format_label(seg, "prefix")
        for seg in segments:
            seg_compact = seg.replace(" ", "")
            if seg_compact in self._latin_compact:
                var, seasons = self._latin_compact[seg_compact]
                if self._season_compatible(torrent_season, seasons):
                    return 100.0, self._format_label(var, "compact")
            if seg_compact in self._prefix_compact:
                pre, seasons = self._prefix_compact[seg_compact]
                if self._season_compatible(torrent_season, seasons):
                    return 100.0, self._format_label(pre, "prefix")

        if self.threshold_pct >= 100.0:
            return 0.0, ""

        best_pct = 0.0
        best_term = ""

        # 2. Romaji-canonical exact & whole-segment fuzzy checks
        if self.romaji_equivalence and (self._fuzzy_romaji or self._prefix_romaji_exact):
            romaji_segments = [_romaji_canonical(seg) for seg in segments if seg and not _has_cjk(seg)]
            for rseg in romaji_segments:
                if rseg in self._fuzzy_romaji_map:
                    orig_var = self._fuzzy_romaji_map[rseg]
                    if self._season_compatible(torrent_season, (self._latin_terms.get(orig_var) if orig_var in self._latin_terms else self._latin_short.get(orig_var))):
                        return 100.0, self._format_label(orig_var, "romaji")
                if rseg in self._prefix_romaji_exact:
                    pre, seasons = self._prefix_romaji_exact[rseg]
                    if self._season_compatible(torrent_season, seasons):
                        return 100.0, self._format_label(pre, "prefix-romaji")
            for rseg in romaji_segments:
                if not rseg:
                    continue
                for rvar in self._ngram_candidates(rseg, self._fuzzy_romaji, self._trigram_romaji):
                    orig_var = self._fuzzy_romaji_map.get(rvar, rvar)
                    if not self._season_compatible(torrent_season, (self._latin_terms.get(orig_var) if orig_var in self._latin_terms else self._latin_short.get(orig_var))):
                        continue
                    pct = _fuzzy_similarity_pct(rvar, rseg, self.min_ratio)
                    if pct > best_pct:
                        best_pct = pct
                        best_term = self._format_label(orig_var, "fuzzy-romaji")
                        if best_pct >= self.threshold_pct:
                            return best_pct, best_term

        # 3. Direct normalized whole-segment fuzzy percentage checks (Latin + CJK)
        for seg in segments:
            if not seg:
                continue
            if _has_cjk(seg):
                for cvar in self._fuzzy_cjk:
                    if not self._season_compatible(torrent_season, self._cjk_terms.get(cvar)):
                        continue
                    pct = _fuzzy_similarity_pct(cvar, seg, self.min_ratio)
                    if pct > best_pct:
                        best_pct = pct
                        best_term = self._format_label(cvar, "fuzzy-cjk")
                        if best_pct >= self.threshold_pct:
                            return best_pct, best_term
            else:
                for lvar in self._ngram_candidates(seg, self._fuzzy_latin, self._trigram_latin):
                    if not self._season_compatible(torrent_season, (self._latin_terms.get(lvar) if lvar in self._latin_terms else self._latin_short.get(lvar))):
                        continue
                    pct = _fuzzy_similarity_pct(lvar, seg, self.min_ratio)
                    if pct > best_pct:
                        best_pct = pct
                        best_term = self._format_label(lvar, "fuzzy")
                        if best_pct >= self.threshold_pct:
                            return best_pct, best_term

        return best_pct, best_term

    def detect_season_blocked_franchise(self, torrent_name):
        """If torrent_name was skipped ONLY because its explicit Season N is not in AniList, return (season, matched_title)."""
        if not self.strict_season_match or not torrent_name:
            return None, ""
        t_season = _extract_season_number_from_torrent(torrent_name)
        if not t_season or t_season <= 1:
            return None, ""
        core_head_norm, core_norm, full_norm, segments = _extract_torrent_surfaces(torrent_name)
        core_pad = " " + core_norm + " "
        full_pad = " " + full_norm + " "
        for padded, variant, seasons in self._latin_terms_list:
            if (padded in core_pad or padded in full_pad) and seasons is not None and t_season not in seasons:
                return t_season, variant
        for seg in segments:
            if seg in self._prefix_exact:
                seasons = self._prefix_exact[seg]
                if seasons is not None and t_season not in seasons:
                    return t_season, seg
        return None, ""

    def matches(self, torrent_name):
        """Return True iff torrent_name matches at least one AniList title at >= threshold_pct."""
        return self.match_score(torrent_name) >= self.threshold_pct


def _safe_print(text=""):
    """Print safely even on Windows legacy cp1252/cp437 consoles."""
    try:
        print(text)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "utf-8"
        print(str(text).encode(enc, errors="replace").decode(enc, errors="replace"))


def run_anilist_setup_and_sync(argv=None):
    """Automatic CLI entry point when launching `python nyaasi.py` directly.

    1. Authorizes the user with their AniList account automatically via localhost OAuth2.
    2. Extracts all 'Currently Watching' (CURRENT) anime and ALL titles exposed by AniList.
    3. Saves credentials & title cache locally so `-al` works immediately in qBittorrent.
    """
    parser = argparse.ArgumentParser(
        description="Authorize AniList and sync configured anime categories (Currently Watching + Completed + Plan to Watch) for the Nyaa.si qBittorrent plugin."
    )
    parser.add_argument("--reauth", action="store_true", help="Force a fresh AniList OAuth2 browser login.")
    parser.add_argument("--logout", action="store_true", help="Remove saved AniList token and cached titles.")
    parser.add_argument("--list", action="store_true", help="Display cached AniList titles without re-authorizing.")
    parser.add_argument("--client-id", default="", help="AniList OAuth2 Client ID (overrides USER SETTINGS).")
    parser.add_argument("--port", type=int, default=ANILIST_REDIRECT_PORT, help="Local OAuth2 callback port.")
    parser.add_argument(
        "--log-level",
        default="",
        help="Override LOG_LEVEL for this run (TRACE, DEBUG, INFO, WARNING, ERROR, CRITICAL, OFF).",
    )
    parser.add_argument("--doctor", action="store_true", help="Run full self-diagnostics and print health report.")
    parser.add_argument("--test", default="", help="Test a torrent title against your AniList cache and explain the match.")
    parser.add_argument("--gui", action="store_true", help="Open the self-contained Nyaa.si AniList Control Center GUI.")
    parser.add_argument("--gui-tk", action="store_true", help="Open the built-in pure-Python tkinter desktop fallback GUI.")
    parser.add_argument("--gui-server", action="store_true", help="Run loopback Control Center HTTP/API server for native WebView2 host.")
    parser.add_argument("--token", default="", help="CSRF session token for --gui-server.")
    args = parser.parse_args(argv)
    if args.log_level:
        configure_logging(args.log_level)
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass

    auth_path = _find_data_file(ANILIST_AUTH_FILENAME)
    cache_path = _find_data_file(ANILIST_CACHE_FILENAME)

    if args.doctor:
        rep = run_doctor()
        _safe_print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0 if rep.get("overall") != "FAIL" else 1

    if args.test:
        res = run_title_test(args.test)
        _safe_print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.gui_server:
        return run_gui_server(port=args.port if args.port != ANILIST_REDIRECT_PORT else 0, token=args.token or secrets.token_hex(16))

    if args.gui_tk:
        return run_gui_tk()

    if args.gui:
        return launch_control_center_gui()

    if args.logout:
        for fp in (auth_path, cache_path):
            if os.path.isfile(fp):
                os.remove(fp)
                print("[AniList] Removed: {0}".format(fp))
        print("[AniList] Logged out successfully.")
        return 0

    if args.list:
        cache = _read_json_file(cache_path)
        if not cache:
            print("[AniList] No cached anime list found. Run `python nyaasi.py` to authorize and sync.")
            return 1
        _print_sync_summary(cache, cache_path)
        return 0

    auth = _load_auth_payload(auth_path) or {}
    access_token = None if args.reauth else auth.get("access_token")
    viewer = None

    if access_token:
        try:
            viewer = fetch_anilist_viewer(access_token, timeout=ANILIST_API_TIMEOUT)
            print("[AniList] Existing authorization valid for user: {0} (ID: {1})".format(
                viewer["name"], viewer["id"]
            ))
        except Exception as exc:
            print("[AniList] Saved token is invalid or expired ({0}). Starting automatic re-authorization...".format(exc))
            access_token = None

    if not access_token:
        client_id = (
            str(args.client_id or "").strip()
            or str(ANILIST_CLIENT_ID or "").strip()
            or str(auth.get("client_id") or "").strip()
        )
        client_secret = str(ANILIST_CLIENT_SECRET or "").strip()

        if not client_id:
            redirect_uri = "http://127.0.0.1:{0}/callback".format(args.port)
            print("=" * 72)
            print("  AniList One-Time OAuth2 Client Setup")
            print("=" * 72)
            print("AniList requires a Client ID from your AniList Developer Settings.")
            print("Opening {0} in your browser...".format(_ANILIST_DEV_SETTINGS_URL))
            print("")
            print("  1. Click 'Create New Client'.")
            print("  2. Set Redirect URL to EXACTLY:  {0}".format(redirect_uri))
            print("  3. Click Save and paste the numeric Client ID below:")
            print("")
            try:
                webbrowser.open(_ANILIST_DEV_SETTINGS_URL, new=2)
            except Exception:
                pass
            try:
                client_id = input("AniList Client ID: ").strip()
            except EOFError:
                client_id = ""
            if not client_id:
                print("[AniList] Aborted: no Client ID provided.")
                return 1

        tok_info = authorize_anilist(
            client_id=client_id,
            client_secret=client_secret,
            port=args.port,
            timeout=ANILIST_OAUTH_TIMEOUT,
        )
        access_token = tok_info["access_token"]
        viewer = fetch_anilist_viewer(access_token, timeout=ANILIST_API_TIMEOUT)
        tok_info["user_id"] = viewer["id"]
        tok_info["username"] = viewer["name"]
        _save_auth_payload(auth_path, tok_info)
        print("[AniList] Authorized as '{0}' (ID: {1}). Saved token to: {2}".format(
            viewer["name"], viewer["id"], auth_path
        ))

    statuses_label = _format_statuses_label(ANILIST_STATUSES)
    print("[AniList] Fetching {0} anime and all API titles...".format(statuses_label))
    cache_data = fetch_anilist_anime_lists(
        access_token,
        user_id=viewer["id"] if viewer else auth.get("user_id"),
        username=viewer["name"] if viewer else auth.get("username"),
        statuses=ANILIST_STATUSES,
        timeout=ANILIST_API_TIMEOUT,
    )
    _atomic_write_json(cache_path, cache_data, restrict_perms=False)
    _print_sync_summary(cache_data, cache_path)
    return 0


def _print_sync_summary(cache_data, cache_path):
    """Print a concise summary of extracted AniList anime categories and all titles."""
    statuses = cache_data.get("statuses") or list(_normalize_anilist_statuses(ANILIST_STATUSES))
    status_counts = cache_data.get("status_counts") or {}
    counts_detail = ", ".join(
        "{0}: {1}".format(_STATUS_DISPLAY_NAMES.get(s, s), status_counts.get(s, 0))
        for s in statuses
    ) if status_counts else ", ".join(statuses)
    print("=" * 72)
    print("  AniList Sync Complete ({0})".format(_format_statuses_label(statuses)))
    print("=" * 72)
    print("User        : {0} (ID: {1})".format(cache_data.get("username", ""), cache_data.get("user_id", "")))
    print("Categories  : {0}".format(counts_detail))
    print("Anime count : {0}".format(cache_data.get("anime_count", 0)))
    print("Total titles: {0}".format(cache_data.get("title_count", 0)))
    print("Match thresh: {0}% (romaji equivalence: {1})".format(ANILIST_MATCH_THRESHOLD, ANILIST_ROMAJI_EQUIVALENCE))
    print("Cache file  : {0}".format(cache_path))
    print("-" * 72)
    for idx, item in enumerate(cache_data.get("anime") or [], 1):
        primary = item.get("userPreferred") or item.get("romaji") or item.get("english") or item.get("native") or str(item.get("id"))
        st_tag = "[{0}] ".format(item.get("status")) if item.get("status") else ""
        _safe_print("{0:3d}. {1}{2} ({3} titles)".format(idx, st_tag, primary, len(item.get("all_titles") or [])))
        for t in item.get("all_titles") or []:
            _safe_print("      - {0}".format(t))
    print("=" * 72)
    print("Ready! In qBittorrent search, add '-al' to show ONLY torrents matching these titles.")


# ============================================================================
#  ORIGINAL NYAA.SI DATE FILTERING & SEARCH ENGINE (1:1 PRESERVED)
# ============================================================================

_DATE_PAT = r'(\d{2}-\d{2}-\d{4}|\d{4}-\d{2}-\d{2})(?:[ ]|T)?(\d{1,2}:\d{2})?\b'
_F_RE = re.compile(r'(?:^|\s)-?f[:\s]+' + _DATE_PAT, re.IGNORECASE)
_T_RE = re.compile(r'(?:^|\s)-?t[:\s]+' + _DATE_PAT, re.IGNORECASE)


def _read_token(match):
    """Return (midnight datetime, (hour, minute) or None) for a matched token, or None if invalid."""
    date_s, time_s = match.group(1), match.group(2)
    fmt = "%Y-%m-%d" if date_s[4] == '-' else "%d-%m-%Y"
    try:
        day = datetime.datetime.strptime(date_s, fmt)
        hm = None
        if time_s:
            hour, minute = (int(x) for x in time_s.split(':'))
            if not (0 <= hour < 24 and 0 <= minute < 60):
                raise ValueError("time out of range")
            hm = (hour, minute)
        return day, hm
    except ValueError as e:
        logger.warning("Ignoring invalid date token '%s': %s", match.group(0), str(e))
        return None


def _epoch(day, hm=None, seconds=0):
    """UTC epoch for a midnight datetime plus optional (hour, minute) and seconds."""
    if hm:
        day = day + datetime.timedelta(hours=hm[0], minutes=hm[1], seconds=seconds)
    return calendar.timegm(day.utctimetuple())


def parse_search_filters(text):
    """Split '-f' / '-t' date tokens (UTC) out of the query.

    Returns (clean_query, min_epoch, max_epoch); the epochs are None when no valid token was given.
    """
    f_match = _F_RE.search(text)
    t_match = _T_RE.search(text)
    f_tok = _read_token(f_match) if f_match else None
    t_tok = _read_token(t_match) if t_match else None

    # Remove the tokens (valid or not) from the query text.
    clean = text
    for m in sorted([m for m in (f_match, t_match) if m], key=lambda m: m.start(), reverse=True):
        clean = clean[:m.start()] + " " + clean[m.end():]
    clean = " ".join(clean.split())

    # Allow the two dates in either order.
    if f_tok and t_tok and _epoch(*f_tok) > _epoch(*t_tok):
        f_tok, t_tok = t_tok, f_tok

    def start_of(tok):                      # from 00:00, or from the given time
        return _epoch(tok[0], tok[1])

    def end_of(tok):                        # to 23:59:59, or to the end of the given minute
        return _epoch(tok[0], tok[1], 59) if tok[1] else _epoch(tok[0]) + 86399

    if f_tok and t_tok:
        return clean, start_of(f_tok), end_of(t_tok)
    if f_tok:                               # only -f: from that moment to the end of that day
        return clean, start_of(f_tok), _epoch(f_tok[0]) + 86399
    if t_tok:                               # only -t: from the start of that day to that moment
        return clean, _epoch(t_tok[0]), end_of(t_tok)
    return clean, None, None


_RAW_DATE_FLAG_RE = re.compile(r'(?:^|\s)(-[ft])(?:\s+(\S+))?', re.IGNORECASE)


def _find_invalid_date_tokens(text):
    """Return list of malformed '-f' / '-t' date arguments in text (empty list if all valid)."""
    if not text:
        return []
    bad = []
    f_match = _F_RE.search(text)
    t_match = _T_RE.search(text)
    f_tok = _read_token(f_match) if f_match else None
    t_tok = _read_token(t_match) if t_match else None
    if f_match and f_tok is None:
        bad.append(f_match.group(0).strip())
    if t_match and t_tok is None:
        bad.append(t_match.group(0).strip())
    # Also catch '-f notadate' or bare '-f' that _F_RE/_T_RE did not even match
    stripped = text
    for m in sorted([m for m in (f_match, t_match) if m], key=lambda m: m.start(), reverse=True):
        stripped = stripped[:m.start()] + " " + stripped[m.end():]
    for m in _RAW_DATE_FLAG_RE.finditer(stripped):
        flag = m.group(1)
        arg = m.group(2) or "<missing>"
        bad.append("{0} {1}".format(flag, arg))
    return bad


def _detect_nyaa_html_anomaly(html_text, parsed_hits):
    """Detect Nyaa.si Cloudflare blocks, rate-limit pages, or HTML schema changes.

    Returns (alarm_code, detail_message) if an anomaly is detected, else (None, None).
    """
    if parsed_hits:
        return None, None
    if not html_text or not str(html_text).strip():
        return "NYAA_OUTAGE_OR_RATELIMIT", "Nyaa.si returned an empty HTTP response."
    low = str(html_text).lower()
    if "no results found" in low or "no torrents" in low:
        return None, None
    if ("cloudflare" in low and ("just a moment" in low or "cf-browser-verification" in low or "attention required" in low)) or "429 too many requests" in low or "rate limit" in low:
        return "NYAA_OUTAGE_OR_RATELIMIT", "Nyaa.si returned a rate-limit or Cloudflare/anti-bot challenge page."
    if len(low) > 1500 and "torrent-list" not in low:
        return "NYAA_HTML_SCHEMA_CHANGED", "Nyaa.si returned non-empty HTML without expected 'torrent-list' table (site redesign or proxy/ISP block page)."
    if len(low) > 2500 and "torrent-list" in low and "/view/" in low:
        return "NYAA_HTML_SCHEMA_CHANGED", "Nyaa.si HTML contains '/view/' links but NyaasiParser extracted 0 rows (HTML structure changed)."
    return None, None


def _spawn(fn, *args):
    """Run fn(*args) on a daemon thread; returns a callable that waits for and returns the result.

    Daemon threads (unlike ThreadPoolExecutor workers) never keep the plugin process alive,
    so qBittorrent sees the search finish as soon as the last needed page has been handled,
    even if speculative look-ahead downloads are still in flight.
    """
    box = {}
    done = threading.Event()

    def run():
        try:
            box['value'] = fn(*args)
        except Exception as e:      # propagate to whoever asks for the result
            box['error'] = e
        finally:
            done.set()

    threading.Thread(target=run, daemon=True).start()

    def result():
        done.wait()
        if 'error' in box:
            raise box['error']
        return box['value']
    return result


_BOLD_DIGIT_MAP = str.maketrans("0123456789", "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗")
_NATURAL_SPLIT_RE = re.compile(r'(\d+)')
_WIN_STRCMP_LOGICAL = None
if os.name == 'nt':
    try:
        import ctypes as _ctypes
        _shlwapi = _ctypes.windll.shlwapi
        _shlwapi.StrCmpLogicalW.argtypes = [_ctypes.c_wchar_p, _ctypes.c_wchar_p]
        _shlwapi.StrCmpLogicalW.restype = _ctypes.c_int
        _WIN_STRCMP_LOGICAL = _shlwapi.StrCmpLogicalW
    except Exception:
        _WIN_STRCMP_LOGICAL = None


def _natural_sort_fallback_key(name):
    """Cross-platform Windows Explorer natural sort key (mirrors animanif.ps1 Get-NaturalSortKey)."""
    parts = _NATURAL_SPLIT_RE.split(str(name or ""))
    out = []
    for part in parts:
        if part.isdigit():
            out.append(part.zfill(20))
        else:
            out.append(part.lower())
    return "".join(out)


def _windows_natural_sort(entries, key_fn):
    """Sort entries in exact Windows Explorer Natural Naming Sort Order (StrCmpLogicalW on Windows)."""
    if _WIN_STRCMP_LOGICAL is not None:
        from functools import cmp_to_key
        def _cmp(a, b):
            na = str(key_fn(a) or "")
            nb = str(key_fn(b) or "")
            r = _WIN_STRCMP_LOGICAL(na, nb)
            if r != 0:
                return r
            return -1 if na < nb else (1 if na > nb else 0)
        return sorted(entries, key=cmp_to_key(_cmp))
    return sorted(entries, key=lambda x: (_natural_sort_fallback_key(key_fn(x)), str(key_fn(x) or "")))


def _format_seq_number(num, total_count=0, use_bold=None):
    """Format 1-based sequence number; zero-padded bold Unicode digits when BOLD_RESULT_INDEX=True."""
    bold = BOLD_RESULT_INDEX if use_bold is None else bool(use_bold)
    if bold:
        width = max(2, len(str(max(1, int(total_count or num)))))
        return str(int(num)).zfill(width).translate(_BOLD_DIGIT_MAP)
    return str(int(num))


def _format_auto_selected_name(raw_name, num_str=None, badge=None, pin_top=None):
    """Format an auto-selected torrent name, pinning it to the top of Name sort when PIN_SELECTED_TO_TOP=True."""
    b = str(AUTO_SELECT_BADGE if badge is None else badge or "🌟").replace('|', ' ').strip() or "🌟"
    pin = bool(PIN_SELECTED_TO_TOP if pin_top is None else pin_top)
    if pin:
        if num_str:
            return "# [{0}] {1} {2}".format(num_str, b, raw_name)
        return "# {0} {1}".format(b, raw_name)
    if num_str:
        return "{0} [{1}] {2}".format(b, num_str, raw_name)
    return "{0} {1}".format(b, raw_name)


_INLINE_AL_STATUS_RE = re.compile(r'(?:^|\s)-al:([a-z,]+)(?=\s|$)', re.IGNORECASE)
_INLINE_MIN_SEEDS_RE = re.compile(r'(?:^|\s)-min\s+(\d+)(?=\s|$)', re.IGNORECASE)
_INLINE_SIZE_RE = re.compile(r'(?:^|\s)-size\s+([<>]?[0-9.]+[kmgt]?i?b?(?:\.\.[0-9.]+[kmgt]?i?b?)?)(?=\s|$)', re.IGNORECASE)
_INLINE_FLAG_DEDUP_RE = re.compile(r'(?:^|\s)-dedup(?=\s|$)', re.IGNORECASE)
_INLINE_FLAG_UNWATCHED_RE = re.compile(r'(?:^|\s)-(?:unwatched|new)(?=\s|$)', re.IGNORECASE)
_INLINE_FLAG_PIN_RE = re.compile(r'(?:^|\s)-pin:(on|off)(?=\s|$)', re.IGNORECASE)
_SIZE_UNIT_MULT = {
    "": 1, "b": 1,
    "k": 1024, "kb": 1000, "kib": 1024,
    "m": 1024 ** 2, "mb": 1000 ** 2, "mib": 1024 ** 2,
    "g": 1024 ** 3, "gb": 1000 ** 3, "gib": 1024 ** 3,
    "t": 1024 ** 4, "tb": 1000 ** 4, "tib": 1024 ** 4,
}
_AL_STATUS_SHORTHAND = {
    "current": "CURRENT", "watching": "CURRENT",
    "plan": "PLANNING", "planning": "PLANNING", "ptw": "PLANNING",
    "completed": "COMPLETED", "done": "COMPLETED",
    "repeating": "REPEATING", "rewatch": "REPEATING",
    "paused": "PAUSED", "dropped": "DROPPED",
}


def _parse_human_size_bytes(size_str):
    """Parse human-readable size ('1.40 GiB', '500M', '200 MiB') into integer bytes, or None."""
    m = re.match(r'^\s*([0-9]+(?:\.[0-9]+)?)\s*([a-zA-Z]*)\s*$', str(size_str or ""))
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    mult = _SIZE_UNIT_MULT.get(unit)
    return int(val * mult) if mult else None


def parse_inline_operators(text):
    """Extract v4.0 inline query operators (-al:status, -min, -size, -dedup, -unwatched, -pin:off)."""
    ops = {
        "al_statuses": None,
        "use_anilist": False,
        "min_seeds": None,
        "min_size_bytes": None,
        "max_size_bytes": None,
        "dedup": bool(ENABLE_GROUP_DEDUP),
        "unwatched_only": bool(ANILIST_UNWATCHED_ONLY),
        "pin_override": None,
    }
    if not ENABLE_INLINE_OPERATORS or not text:
        return text, ops
    clean = str(text)

    m_al = _INLINE_AL_STATUS_RE.search(clean)
    if m_al:
        parts = [p.strip().lower() for p in m_al.group(1).split(",") if p.strip()]
        mapped = [_AL_STATUS_SHORTHAND.get(p, p.upper()) for p in parts]
        valid = [s for s in mapped if s in _VALID_ANILIST_STATUSES]
        if valid:
            ops["al_statuses"] = tuple(dict.fromkeys(valid))
            ops["use_anilist"] = True
        clean = _INLINE_AL_STATUS_RE.sub(" ", clean)

    m_min = _INLINE_MIN_SEEDS_RE.search(clean)
    if m_min:
        ops["min_seeds"] = int(m_min.group(1))
        clean = _INLINE_MIN_SEEDS_RE.sub(" ", clean)

    m_sz = _INLINE_SIZE_RE.search(clean)
    if m_sz:
        spec = m_sz.group(1).strip()
        if ".." in spec:
            lo_s, hi_s = spec.split("..", 1)
            ops["min_size_bytes"] = _parse_human_size_bytes(lo_s) if lo_s else None
            ops["max_size_bytes"] = _parse_human_size_bytes(hi_s) if hi_s else None
        elif spec.startswith(">"):
            ops["min_size_bytes"] = _parse_human_size_bytes(spec[1:])
        elif spec.startswith("<"):
            ops["max_size_bytes"] = _parse_human_size_bytes(spec[1:])
        clean = _INLINE_SIZE_RE.sub(" ", clean)

    if _INLINE_FLAG_DEDUP_RE.search(clean):
        ops["dedup"] = True
        clean = _INLINE_FLAG_DEDUP_RE.sub(" ", clean)

    if _INLINE_FLAG_UNWATCHED_RE.search(clean):
        ops["unwatched_only"] = True
        clean = _INLINE_FLAG_UNWATCHED_RE.sub(" ", clean)

    m_pin = _INLINE_FLAG_PIN_RE.search(clean)
    if m_pin:
        ops["pin_override"] = (m_pin.group(1).lower() == "on")
        clean = _INLINE_FLAG_PIN_RE.sub(" ", clean)

    return " ".join(clean.split()), ops


def _extract_release_group(torrent_name):
    """Extract release group name from '[Group] Title' or 'Title-VARYG'."""
    s = str(torrent_name or "").strip()
    m = re.match(r'^\[([^\]]{2,24})\]', s)
    if m:
        return m.group(1).strip()
    m2 = re.search(r'-([A-Za-z0-9]{3,16})(?:\s*\(|\s*\[|\.[a-z0-9]{2,4}$|$)', s)
    if m2:
        return m2.group(1).strip()
    return ""


def _dedup_entries_by_group(entries, priority_list=None):
    """Keep highest-priority release group per (show_head, season, episode) while preserving unmatched order."""
    prio = [str(g).strip().lower() for g in (GROUP_PRIORITY if priority_list is None else priority_list) if g]
    def _rank(raw_name, item):
        grp = _extract_release_group(raw_name).lower()
        try:
            g_idx = prio.index(grp)
        except ValueError:
            g_idx = len(prio) + 1
        seeds = int(item.get("seeds") or 0) if isinstance(item.get("seeds"), int) else 0
        return (g_idx, -seeds)

    best_by_key = {}
    passthrough = []
    for entry in entries:
        item, raw_name, is_sel, meta = entry
        ep = _extract_episode_number_from_torrent(raw_name)
        head, _, _, _ = _extract_torrent_surfaces(raw_name)
        season = _extract_season_number_from_torrent(raw_name) or 1
        if not head or ep is None:
            passthrough.append(entry)
            continue
        dkey = (head, season, ep)
        cur_rank = _rank(raw_name, item)
        if dkey not in best_by_key or cur_rank < best_by_key[dkey][0]:
            best_by_key[dkey] = (cur_rank, entry)
    return [v[1] for v in best_by_key.values()] + passthrough


def _resolve_status_badge(status):
    """Return status-tier badge when ENABLE_STATUS_TIER_BADGES=True, else AUTO_SELECT_BADGE."""
    if not ENABLE_STATUS_TIER_BADGES:
        return str(AUTO_SELECT_BADGE or "🌟").replace('|', ' ').strip() or "🌟"
    st_map = {
        "CURRENT": STATUS_BADGE_CURRENT,
        "PLANNING": STATUS_BADGE_PLANNING,
        "COMPLETED": STATUS_BADGE_COMPLETED,
        "REPEATING": STATUS_BADGE_REPEATING,
        "PAUSED": STATUS_BADGE_PAUSED,
    }
    return str(st_map.get(str(status or "").upper(), AUTO_SELECT_BADGE) or "🌟").replace('|', ' ').strip() or "🌟"


class _AdaptiveRateController(object):
    """Thread-safe adaptive concurrency & jittered backoff controller for Nyaa.si fetches."""

    def __init__(self, initial_workers):
        self._lock = threading.Lock()
        self.max_workers = max(1, int(initial_workers))
        self.current_workers = self.max_workers
        self.clean_streak = 0
        self.rate_limit_hits = 0

    def on_rate_limit(self, retry_after=None):
        with self._lock:
            self.rate_limit_hits += 1
            self.clean_streak = 0
            if NYAA_ADAPTIVE_RATE_LIMIT and self.current_workers > 1:
                self.current_workers = max(1, self.current_workers // 2)
            base = float(NYAA_BACKOFF_BASE_SEC or 0.5)
            wait = float(retry_after) if retry_after else min(30.0, base * (2 ** min(5, self.rate_limit_hits)))
            wait += random.uniform(0.05, 0.35)
            return wait, self.current_workers

    def on_success(self):
        with self._lock:
            self.clean_streak += 1
            if NYAA_ADAPTIVE_RATE_LIMIT and self.clean_streak >= 4 and self.current_workers < self.max_workers:
                self.current_workers += 1
                self.clean_streak = 0


class nyaasi(object):
    """Class used by qBittorrent to search for torrents."""

    url = 'https://nyaa.si'
    name = 'Nyaa.si'

    use_magnet_links = USE_MAGNET_LINKS
    use_magent_links = USE_MAGNET_LINKS

    show_nyaa_utc_time = SHOW_NYAA_UTC_TIME
    max_pages = MAX_PAGES
    fetch_retries = FETCH_RETRIES
    parallel_fetches = PARALLEL_FETCHES

    # defines which search categories are supported by this search engine
    # and their corresponding id. Possible categories are:
    # 'all', 'movies', 'tv', 'music', 'games', 'anime', 'software', 'pictures',
    # 'books'
    supported_categories = {
            'all': '0_0',
            'anime': '1_0',
            'books': '3_0',
            'music': '2_0',
            'pictures': '5_0',
            'software': '6_0',
            'tv': '4_0',
            'movies': '4_0'}

    class NyaasiParser(HTMLParser):
        """Parses Nyaa.si browse page for search results and stores them."""

        def __init__(self, res, url, use_magnet=True):
            """Construct a nyaasi html parser."""
            try:
                super().__init__()
            except TypeError:
                HTMLParser.__init__(self)

            self.engine_url = url
            self.use_magnet_links = use_magnet
            self.results = res
            self.curr = None
            self.td_counter = -1
            self._in_title_a = False
            self._title_chunks = []

        def handle_starttag(self, tag, attr):
            """Tell the parser what to do with which tags."""
            if tag == 'a':
                self.start_a(attr)
            elif tag == 'td' and self.td_counter == 2 and self.curr is not None:
                attr_dict = dict(attr)
                self.curr['pub_date'] = attr_dict.get('data-timestamp', -1)
                logger.trace("Extracted raw epoch data-timestamp: %s", self.curr['pub_date'])

        def handle_endtag(self, tag):
            """Handle the closing of anchor and table cell tags."""
            if tag == 'a' and self._in_title_a:
                self._in_title_a = False
                inner_title = " ".join("".join(self._title_chunks).split()).strip()
                self._title_chunks = []
                if self.curr and inner_title and len(inner_title) > len(self.curr.get('name') or ''):
                    self.curr['name'] = inner_title
            elif tag == 'td':
                self.start_td()

        def start_a(self, attr):
            """Handle the opening of anchor tags."""
            params = dict(attr)
            if 'title' in params and 'class' not in params \
                    and params['href'].startswith('/view/'):
                hit = {
                        'name': params['title'],
                        'desc_link': self.engine_url + params['href']}
                if not self.curr:
                    hit['engine_url'] = self.engine_url
                    self.curr = hit
                    self._in_title_a = True
                    self._title_chunks = []
                logger.trace("Parser matched release view node: name='%s'", params['title'])
            elif 'href' in params and self.curr:
                if not params['href'].startswith("magnet:?") and \
                        not params['href'].endswith(".torrent"):
                    return

                if not self.use_magnet_links and \
                        params['href'].endswith(".torrent"):
                    self.curr['link'] = self.engine_url + params['href']
                    self.td_counter += 1
                    logger.trace("Matched transport element .torrent link: %s", self.curr['link'])

                elif params['href'].startswith("magnet:?") \
                        and self.use_magnet_links:
                    self.curr['link'] = params['href']
                    self.td_counter += 1
                    logger.trace("Matched transport element Magnet URI link: %s", self.curr['link'])

        def start_td(self):
            """Handle the opening of a table cell tag."""
            if self.td_counter >= 0:
                self.td_counter += 1

            if self.td_counter >= 5:
                if self.curr and 'pub_date' in self.curr:
                    try:
                        ts = int(self.curr['pub_date'])
                        if ts > 0:
                            # Map the explicit timestamp cleanly inside native properties
                            self.curr['date'] = ts
                    except Exception as e:
                        logger.trace("Exception occurred mapping pub_date parameter: %s", str(e))
                        pass

                logger.trace("Appending finalized parsing metadata payload to internal tracking pool: %s", self.curr)
                self.results.append(self.curr)
                self.curr = None
                self.td_counter = -1

        def handle_data(self, data):
            """Extract data about the torrent."""
            if self._in_title_a:
                self._title_chunks.append(data)
                return
            if self.td_counter > 0 and self.td_counter <= 5:
                stripped_data = data.strip()
                logger.trace("Parser payload data extraction: td_counter=%d, string='%s'", self.td_counter, stripped_data)
                if self.td_counter == 1:
                    self.curr['size'] = stripped_data
                elif self.td_counter == 3:
                    try:
                        self.curr['seeds'] = int(stripped_data)
                    except ValueError:
                        self.curr['seeds'] = -1
                elif self.td_counter == 4:
                    try:
                        self.curr['leech'] = int(stripped_data)
                    except ValueError:
                        self.curr['leech'] = -1

    def _parse_page(self, html):
        """Parse one Nyaa result page into a list of hits."""
        hits = []
        parser = self.NyaasiParser(hits, self.url, self.use_magent_links)
        try:
            parser.feed(html)
        except Exception as e:
            logger.error("Parser raised an unexpected error: %s. Using whatever entries were collected before the error.", str(e))
        try:
            parser.close()
        except Exception:
            pass
        return hits

    def _emit_ui_alarm(self, code, headline, action, critical=True, desc_url=None):
        """Emit a high-visibility alarm or advisory banner directly inside qBittorrent's Search UI."""
        if not ENABLE_UI_ALARM_SYSTEM:
            return
        now_ts = int(time.time())
        if self.show_nyaa_utc_time:
            try:
                now_ts = now_ts - time.localtime(now_ts).tm_gmtoff
            except (AttributeError, OverflowError, OSError, ValueError):
                pass
        safe_code = str(code).replace("|", " ").strip()
        safe_head = str(headline).replace("|", " ").strip()
        safe_act = str(action).replace("|", " ").strip()
        ref_url = desc_url or self.url
        if critical:
            logger.critical("UI ALARM [%s] (FETCH STOPPED): %s | ACTION: %s", safe_code, safe_head, safe_act)
            rows = [
                {
                    "link": ref_url + "#alarm-" + safe_code.lower(),
                    "name": "!!! [NYAASI ALARM - {0} - FETCH STOPPED] {1}".format(safe_code, safe_head),
                    "size": "0 B",
                    "seeds": 999999,
                    "leech": 0,
                    "engine_url": self.url,
                    "desc_link": ref_url,
                    "pub_date": now_ts,
                },
                {
                    "link": ref_url + "#action-" + safe_code.lower(),
                    "name": "!!! [ACTION REQUIRED - {0}] {1}".format(safe_code, safe_act),
                    "size": "0 B",
                    "seeds": 999998,
                    "leech": 0,
                    "engine_url": self.url,
                    "desc_link": ref_url,
                    "pub_date": now_ts,
                },
            ]
        else:
            logger.warning("UI ADVISORY [%s]: %s | ACTION: %s", safe_code, safe_head, safe_act)
            rows = [
                {
                    "link": ref_url + "#advisory-" + safe_code.lower(),
                    "name": "!!! [NYAASI ADVISORY - {0}] {1} | {2}".format(safe_code, safe_head, safe_act),
                    "size": "0 B",
                    "seeds": 999990,
                    "leech": 0,
                    "engine_url": self.url,
                    "desc_link": ref_url,
                    "pub_date": now_ts,
                }
            ]
        for row in rows:
            try:
                prettyPrinter(row)
            except Exception as exc:
                logger.error("Failed to emit UI alarm row [%s]: %s", safe_code, exc)

    def search(self, what, cat='all'):
        """Retrieve and parse engine search results with Fail-Fast UI Alarm protection."""
        try:
            self._search_impl(what, cat=cat)
        except Exception as exc:
            logger.exception("Unhandled runtime exception in nyaasi.search(): %s", exc)
            self._emit_ui_alarm(
                "UNEXPECTED_RUNTIME_EXCEPTION",
                "Plugin encountered an unexpected error ({0}: {1}) and stopped fetching.".format(type(exc).__name__, str(exc)),
                "Open nyaasi_plugin.log for the full stack trace and report it on GitHub Issues.",
                critical=True,
            )

    def _search_impl(self, what, cat='all'):
        """Internal implementation of search() wrapped by Fail-Fast UI Alarm protection."""
        logger.debug("Initializing lookup profile. Arguments - query content: '%s', target category: '%s' | log_level=%s",
                     what, cat, logging.getLevelName(logger.level))
        t_start = time.time()
        t_al_load = 0.0
        req_times = []
        first_result = []
        import urllib.parse as urlparse
        _load_external_config()

        unquoted_what = urlparse.unquote(what.replace('+', ' '))
        without_ops, inline_ops = parse_inline_operators(unquoted_what)
        without_al, use_anilist_flag = parse_anilist_flag(without_ops)
        use_anilist = bool(use_anilist_flag or inline_ops.get("use_anilist"))

        # ALARM 5: Fail-fast on malformed -f / -t date tokens BEFORE fetching anything
        bad_dates = _find_invalid_date_tokens(without_al)
        if bad_dates:
            self._emit_ui_alarm(
                "INVALID_DATE_FILTER",
                "Invalid date filter token(s) detected: {0}. Fetch stopped to prevent unfiltered results.".format(", ".join(bad_dates)),
                "Use DD-MM-YYYY or YYYY-MM-DD (optional HH:MM), e.g. -f 06-12-2026 -t 05-12-2026.",
                critical=True,
            )
            if ALARM_ABORT_ON_CRITICAL:
                return

        query_processed, min_ts, max_ts = parse_search_filters(without_al)
        logger.debug("Clean query: '%s' | UTC epoch window: min=%s max=%s | AniList filter: %s",
                     query_processed, min_ts, max_ts, use_anilist)

        anilist_matcher = None
        auto_select_active = (not use_anilist) and bool(AUTO_SELECT_MATCHED)
        if use_anilist or auto_select_active:
            t_al_start = time.time()
            al_titles = _load_anilist_titles_for_search()
            if inline_ops.get("al_statuses") and isinstance(al_titles, dict) and isinstance(al_titles.get("anime"), list):
                allowed_st = set(inline_ops["al_statuses"])
                al_titles = dict(al_titles)
                al_titles["anime"] = [a for a in al_titles["anime"] if (a.get("status") or "").upper() in allowed_st]
            t_match_start = time.time()
            anilist_matcher = AniListTitleMatcher(al_titles)
            t_al_load = time.time() - t_al_start
            logger.debug(
                "AniList matcher ready in %.2fs (load+build total %.2fs, mode=%s): %d raw titles -> %d exact latin, %d romaji, %d CJK terms (threshold=%.1f%%).",
                time.time() - t_match_start,
                t_al_load,
                "FILTER(-al)" if use_anilist else "AUTO_SELECT",
                len(anilist_matcher.raw_titles),
                len(anilist_matcher._latin_terms),
                len(anilist_matcher._fuzzy_romaji),
                len(anilist_matcher._cjk_terms),
                anilist_matcher.threshold_pct,
            )
            al_state = _LAST_ANILIST_LOAD_STATUS.get("state", "ok")
            al_msg = _LAST_ANILIST_LOAD_STATUS.get("message", "")
            # ALARM 1 & 2: AniList API failure or missing auth/cache (strict abort only when -al is requested)
            if not anilist_matcher:
                if use_anilist:
                    if al_state == "api_error":
                        self._emit_ui_alarm(
                            "ANILIST_API_OUTAGE_OR_RATELIMIT",
                            "AniList API failed ({0}) and no local cache is available. Fetch stopped.".format(al_msg or "unreachable"),
                            "Check your internet/AniList status, or run 'python nyaasi.py --reauth' if your token expired.",
                            critical=True,
                            desc_url="https://anilist.co",
                        )
                    else:
                        self._emit_ui_alarm(
                            "ANILIST_AUTH_OR_CACHE_MISSING",
                            "'-al' filter requested but 0 AniList titles are loaded (missing auth or empty cache). Fetch stopped.",
                            "Run 'python nyaasi.py' once in terminal to authorize AniList and sync your list.",
                            critical=True,
                            desc_url="https://anilist.co",
                        )
                    return
                else:
                    logger.warning("AUTO_SELECT_MATCHED is enabled, but 0 AniList titles are loaded; continuing unfiltered without auto-selection.")
                    anilist_matcher = None
                    auto_select_active = False
            elif use_anilist and al_state == "stale_fallback":
                age_h = round(_LAST_ANILIST_LOAD_STATUS.get("cache_age_sec", 0) / 3600.0, 1)
                self._emit_ui_alarm(
                    "ANILIST_API_OUTAGE_OR_RATELIMIT",
                    "AniList live refresh failed ({0}); continuing with stale local cache (~{1}h old).".format(al_msg or "API error", age_h),
                    "Newly added AniList shows may be missing until AniList recovers or you re-run 'python nyaasi.py'.",
                    critical=False,
                    desc_url="https://anilist.co",
                )

        if query_processed:
            query = urlparse.quote_plus(query_processed)
        else:
            query = urlparse.quote_plus(DEFAULT_QUERY)
            logger.debug("Query resolved empty after token stripping. Using default composite query.")

        url = str("{0}/?f=0&c={1}&q={2}&s=id&o=desc".format(self.url, NYAA_CATEGORY, query))
        logger.debug("Constructed query baseline endpoint index URI: %s", url)

        page_cache = {}
        out_lock = threading.Lock()
        seen = set()
        abort_event = threading.Event()
        cancel_event = threading.Event()
        rate_ctrl = _AdaptiveRateController(self.parallel_fetches)
        alarm_emitted = {"done": False}
        advisory_near_misses = []
        advisory_new_seasons = {}
        state = {'shown': 0, 'selected': 0, 'pipe_closed': False}
        buffered_entries = []
        eff_pin_top = PIN_SELECTED_TO_TOP if inline_ops.get("pin_override") is None else bool(inline_ops["pin_override"])
        eff_dedup = bool(inline_ops.get("dedup"))
        eff_unwatched = bool(inline_ops.get("unwatched_only"))
        use_buffered_natural_sort = (bool(NATURAL_SORT_ORDER) or eff_dedup) and (bool(SHOW_RESULT_INDEX) or bool(auto_select_active) or bool(use_anilist) or eff_dedup)

        def trigger_critical_alarm(code, headline, action, desc_url=None):
            with out_lock:
                if alarm_emitted["done"]:
                    return
                alarm_emitted["done"] = True
            if ALARM_ABORT_ON_CRITICAL:
                abort_event.set()
            self._emit_ui_alarm(code, headline, action, critical=True, desc_url=desc_url)

        def deliver(each, real_ts):
            """Print one result (once). Works on a copy so the cached page keeps its real timestamp."""
            if state['pipe_closed'] or abort_event.is_set():
                return
            key = each.get('desc_link')
            with out_lock:
                if key in seen or state['pipe_closed'] or abort_event.is_set():
                    return
            if inline_ops.get("min_seeds") is not None:
                try:
                    if int(each.get("seeds", 0)) < int(inline_ops["min_seeds"]):
                        return
                except (TypeError, ValueError):
                    pass
            if inline_ops.get("min_size_bytes") is not None or inline_ops.get("max_size_bytes") is not None:
                sz_b = _parse_human_size_bytes(each.get("size", ""))
                if sz_b is not None:
                    if inline_ops.get("min_size_bytes") is not None and sz_b < inline_ops["min_size_bytes"]:
                        return
                    if inline_ops.get("max_size_bytes") is not None and sz_b > inline_ops["max_size_bytes"]:
                        return

            is_auto_selected = False
            match_meta = {}
            if anilist_matcher is not None:
                t_name = each.get('name', '')
                score, matched_term, match_meta = anilist_matcher.match_full_info(t_name)
                if use_anilist:
                    if score < anilist_matcher.threshold_pct or (eff_unwatched and not match_meta.get("is_unwatched", True)):
                        logger.debug("AniList SKIP (%.1f%% < %.1f%%): %s", score, anilist_matcher.threshold_pct, t_name)
                        if ENABLE_UNMATCHED_ADVISORY_ALARM:
                            if 80.0 <= score < anilist_matcher.threshold_pct:
                                with out_lock:
                                    if len(advisory_near_misses) < 5:
                                        advisory_near_misses.append((score, t_name, matched_term))
                            else:
                                blk_s, blk_title = anilist_matcher.detect_season_blocked_franchise(t_name)
                                if blk_s is not None and blk_title:
                                    with out_lock:
                                        advisory_new_seasons.setdefault((blk_title, blk_s), t_name)
                        with out_lock:
                            seen.add(key)
                        return
                    logger.debug("AniList MATCH (%.1f%% via '%s'): %s", score, matched_term, t_name)
                elif auto_select_active:
                    if score >= anilist_matcher.threshold_pct and (not eff_unwatched or match_meta.get("is_unwatched", True)):
                        is_auto_selected = True
                        logger.debug("AniList AUTO-SELECT (%.1f%% via '%s'): %s", score, matched_term, t_name)
            with out_lock:
                if key in seen or state['pipe_closed'] or abort_event.is_set():
                    return
                seen.add(key)
                item = dict(each)
                if real_ts > 0:
                    item['pub_date'] = real_ts
                    if self.show_nyaa_utc_time:
                        try:
                            item['pub_date'] = real_ts - time.localtime(real_ts).tm_gmtoff
                        except (AttributeError, OverflowError, OSError, ValueError):
                            pass
                if isinstance(item.get('name'), str) and '|' in item['name']:
                    item['name'] = item['name'].replace('|', ' ')
                raw_name = item.get('name', '')
                if ANILIST_SHOW_PROGRESS_BADGE and (is_auto_selected or use_anilist) and match_meta.get("progress"):
                    ep_tot = match_meta.get("episodes") or "?"
                    raw_name = "{0} [Ep {1}/{2}]".format(raw_name, match_meta["progress"], ep_tot)
                    item["name"] = raw_name
                if use_buffered_natural_sort:
                    buffered_entries.append((item, raw_name, bool(is_auto_selected), match_meta))
                    return
                if auto_select_active:
                    if is_auto_selected:
                        sel_num = _format_seq_number(state['selected'] + 1) if SHOW_RESULT_INDEX else None
                        sel_badge = _resolve_status_badge(match_meta.get("status"))
                        item['name'] = _format_auto_selected_name(raw_name, num_str=sel_num, badge=sel_badge, pin_top=eff_pin_top)
                elif SHOW_RESULT_INDEX:
                    seq_num = _format_seq_number(state['shown'] + 1)
                    item['name'] = "[{0}] {1}".format(seq_num, raw_name)
                try:
                    prettyPrinter(item)
                    state['shown'] += 1
                    if is_auto_selected or use_anilist:
                        state['selected'] += 1
                    if not first_result:
                        first_result.append(time.time() - t_start)
                except (BrokenPipeError, OSError) as e:
                    if isinstance(e, BrokenPipeError) or getattr(e, 'errno', None) in (errno.EPIPE, errno.EINVAL):
                        state['pipe_closed'] = True
                        logger.debug("Output pipe closed by qBittorrent (%s); stopping result emission.", str(e))
                    else:
                        logger.error("Skipping malformed entry '%s': %s", each.get('name'), str(e))
                except Exception as e:
                    logger.error("Skipping malformed entry '%s': %s", each.get('name'), str(e))

        def in_window(real_ts):
            if real_ts > 0:
                if max_ts is not None and real_ts > max_ts:
                    return False
                if min_ts is not None and real_ts < min_ts:
                    return False
            return True

        def emit(hits):
            """Print every in-range result of a page the moment it arrives, whatever order pages finish in."""
            if abort_event.is_set():
                return
            for each in hits:
                if abort_event.is_set():
                    break
                try:
                    real_ts = int(each.get('pub_date', -1))
                except (ValueError, TypeError):
                    real_ts = -1
                if in_window(real_ts):
                    deliver(each, real_ts)

        def get_page(page_num, attempts):
            """Fetch + parse a page (cached). Triggers critical UI alarm on outage/rate-limit/schema change."""
            if abort_event.is_set():
                return None
            if page_num in page_cache:
                return page_cache[page_num]
            target = url + "&p={}".format(page_num)
            last_err = ""
            mirrors = tuple(NYAA_MIRRORS) if NYAA_MIRRORS else (self.url,)
            for attempt in range(1, attempts + 1):
                if abort_event.is_set() or (NYAA_CANCEL_LOOKAHEAD and cancel_event.is_set()):
                    return None
                t_req = time.time()
                res = None
                try:
                    res = retrieve_url(target)
                    req_elapsed = time.time() - t_req
                    req_times.append(req_elapsed)
                    rate_ctrl.on_success()
                except Exception as e:
                    res = None
                    last_err = str(e)
                    req_elapsed = time.time() - t_req
                    if "429" in last_err or "Too Many Requests" in last_err:
                        w_s, new_w = rate_ctrl.on_rate_limit()
                        logger.warning("Nyaa.si rate-limit (429) on page %d; downshifted workers=%d, sleeping %.2fs.", page_num, new_w, w_s)
                        if attempt < attempts:
                            time.sleep(w_s)
                            continue
                    if len(mirrors) > 1 and not abort_event.is_set():
                        for mir in mirrors[1:]:
                            mir_url = target.replace(self.url, mir.rstrip("/"), 1)
                            try:
                                req_m = urllib.request.Request(mir_url, headers={"User-Agent": _ANILIST_USER_AGENT})
                                with urllib.request.urlopen(req_m, timeout=int(NYAA_REQUEST_TIMEOUT or 15)) as resp_m:
                                    res = resp_m.read().decode("utf-8", errors="replace")
                                logger.info("Mirror failover succeeded via %s for page %d.", mir, page_num)
                                break
                            except Exception as me:
                                last_err = str(me)
                if res is not None:
                    hits = self._parse_page(res)
                    # ALARM 3 & 4: Detect Cloudflare/rate-limit page or Nyaa.si HTML schema redesign
                    anom_code, anom_msg = _detect_nyaa_html_anomaly(res, hits)
                    if anom_code:
                        act = (
                            "Wait 30-60s, lower PARALLEL_FETCHES in nyaasi.py, or verify Nyaa.si in your browser."
                            if anom_code == "NYAA_OUTAGE_OR_RATELIMIT"
                            else "Nyaa.si changed its HTML layout or ISP/proxy injected a block page; check nyaasi_plugin.log and update nyaasi.py."
                        )
                        trigger_critical_alarm(anom_code, anom_msg, act, desc_url=target)
                        return None
                    logger.debug("Fetched page %d in %.2fs (%d entries).", page_num, req_elapsed, len(hits))
                    page_cache[page_num] = hits
                    emit(hits)
                    return hits
                if attempt < attempts:
                    time.sleep(0.5 * attempt)
            if attempts >= self.fetch_retries:
                trigger_critical_alarm(
                    "NYAA_OUTAGE_OR_RATELIMIT",
                    "Nyaa.si page {0} failed after {1} attempts ({2}). Fetch stopped to prevent incomplete results.".format(
                        page_num, attempts, last_err or "HTTP/network error"
                    ),
                    "Check internet/DPI bypass/Nyaa.si status or lower PARALLEL_FETCHES in nyaasi.py.",
                    desc_url=target,
                )
            return None

        workers = max(1, int(self.parallel_fetches))
        futures = {}

        def request(page_num):
            """Start (or reuse) a background download of a page. One download per page, ever."""
            if abort_event.is_set():
                return lambda: None
            if page_num not in futures:
                futures[page_num] = _spawn(get_page, page_num, 1)
            return futures[page_num]

        def oldest_of(hits):
            """Oldest timestamp on a page; 0 for an empty page; None if unknown/failed."""
            if hits is None:
                return None
            if not hits:
                return 0
            stamps = []
            for h in hits:
                try:
                    ts = int(h.get('pub_date', -1))
                except (ValueError, TypeError):
                    continue
                if ts > 0:
                    stamps.append(ts)
            return min(stamps) if stamps else None

        def scan(pages):
            pages = [p for p in pages if 1 <= p <= self.max_pages]
            for p in pages:
                if abort_event.is_set():
                    return None, None
                request(p)
            last_newer = None
            for p in pages:
                if abort_event.is_set():
                    return last_newer, None
                oldest = oldest_of(futures[p]())
                if oldest is not None and oldest > max_ts:
                    last_newer = p
                else:
                    return last_newer, p
            return last_newer, None

        def find_start_page():
            if max_ts is None or abort_event.is_set():
                return 1
            newer, hi = 0, None

            def stamps_of(page_num):
                out = []
                for h in page_cache.get(page_num) or []:
                    try:
                        t = int(h.get('pub_date', -1))
                    except (ValueError, TypeError):
                        continue
                    if t > 0:
                        out.append(t)
                return out

            def estimate_page():
                top, bottom = stamps_of(1), stamps_of(newer)
                if not top or not bottom or max(top) <= min(bottom):
                    return None
                pages_per_sec = newer / float(max(top) - min(bottom))
                return int(newer + (min(bottom) - max_ts) * pages_per_sec) + 1

            wave = list(range(1, workers + 1))
            estimated = False
            while wave and not abort_event.is_set():
                wave = [p for p in wave if p <= self.max_pages]
                if not wave:
                    break
                last_newer, first_not_newer = scan(wave)
                if last_newer is not None:
                    newer = last_newer
                if first_not_newer is not None:
                    hi = first_not_newer
                    break
                if not estimated:
                    estimated = True
                    est = estimate_page()
                    if est:
                        start = max(newer + 1, est - workers // 2)
                        wave = list(range(start, start + workers))
                        continue
                wave = [newer * 2, newer * 4, newer * 8, newer * 16]
            if hi is None:
                return newer + 1
            while hi - newer > 1 and not abort_event.is_set():
                gap = hi - newer - 1
                k = min(gap, max(1, workers - 1))
                picks = sorted({newer + (j * (gap + 1)) // (k + 1) for j in range(1, k + 1)} - {newer, hi})
                if not picks:
                    break
                last_newer, first_not_newer = scan(picks)
                if last_newer is not None:
                    newer = last_newer
                if first_not_newer is not None:
                    hi = first_not_newer
            logger.debug("Seek complete: starting at page %d", hi)
            return hi

        stop_searching = False
        pending = {}

        t_seek_start = time.time()
        first_page = find_start_page()
        t_seek = time.time() - t_seek_start
        next_submit = first_page
        next_process = first_page

        while not stop_searching and not abort_event.is_set() and next_process <= self.max_pages:
            while len(pending) < workers and next_submit <= self.max_pages and not abort_event.is_set():
                pending[next_submit] = request(next_submit)
                next_submit += 1

            p_num = next_process
            hits = pending.pop(p_num)()
            if hits is None and not abort_event.is_set():
                hits = get_page(p_num, self.fetch_retries)
            if hits is None:
                if not abort_event.is_set():
                    trigger_critical_alarm(
                        "NYAA_OUTAGE_OR_RATELIMIT",
                        "Page {0} could not be retrieved after {1} attempts. Fetch stopped.".format(p_num, self.fetch_retries),
                        "Check Nyaa.si availability or lower PARALLEL_FETCHES in nyaasi.py.",
                        desc_url=url + "&p={0}".format(p_num),
                    )
                break

            logger.debug("Processing %d entries from page %d", len(hits), p_num)
            for each in hits:
                if abort_event.is_set():
                    break
                try:
                    real_ts = int(each.get('pub_date', -1))
                except (ValueError, TypeError):
                    real_ts = -1

                if real_ts > 0:
                    if max_ts is not None and real_ts > max_ts:
                        continue
                    if min_ts is not None and real_ts < min_ts:
                        logger.debug("Entry '%s' [%d] is older than the lower bound [%d]; ending search.", each.get('name'), real_ts, min_ts)
                        stop_searching = True
                        if NYAA_CANCEL_LOOKAHEAD:
                            cancel_event.set()
                        break

                deliver(each, real_ts)

            if stop_searching or abort_event.is_set():
                break
            if len(hits) < 75:
                logger.debug("Page %d returned %d entries (<75): last page.", p_num, len(hits))
                break
            next_process += 1

        # Emit buffered entries in exact Windows Explorer Natural Naming Sort Order
        if use_buffered_natural_sort and buffered_entries and not abort_event.is_set():
            work_entries = _dedup_entries_by_group(buffered_entries) if eff_dedup else buffered_entries
            if auto_select_active:
                matched_buf = _windows_natural_sort([e for e in work_entries if e[2]], key_fn=lambda e: e[1]) if NATURAL_SORT_ORDER else [e for e in work_entries if e[2]]
                unmatched_buf = _windows_natural_sort([e for e in work_entries if not e[2]], key_fn=lambda e: e[1]) if NATURAL_SORT_ORDER else [e for e in work_entries if not e[2]]
                ordered_entries = matched_buf + unmatched_buf
                total_numbered = len(matched_buf)
            else:
                ordered_entries = _windows_natural_sort(work_entries, key_fn=lambda e: e[1]) if NATURAL_SORT_ORDER else work_entries
                total_numbered = len(ordered_entries)

            for item, raw_name, is_sel, m_meta in ordered_entries:
                if state['pipe_closed'] or abort_event.is_set():
                    break
                if auto_select_active:
                    if is_sel:
                        num_str = _format_seq_number(state['selected'] + 1, total_numbered) if SHOW_RESULT_INDEX else None
                        sel_badge = _resolve_status_badge((m_meta or {}).get("status"))
                        item['name'] = _format_auto_selected_name(raw_name, num_str=num_str, badge=sel_badge, pin_top=eff_pin_top)
                elif SHOW_RESULT_INDEX:
                    num_str = _format_seq_number(state['shown'] + 1, total_numbered)
                    item['name'] = "[{0}] {1}".format(num_str, raw_name)
                try:
                    prettyPrinter(item)
                    state['shown'] += 1
                    if is_sel or use_anilist:
                        state['selected'] += 1
                    if not first_result:
                        first_result.append(time.time() - t_start)
                except (BrokenPipeError, OSError) as e:
                    if isinstance(e, BrokenPipeError) or getattr(e, 'errno', None) in (errno.EPIPE, errno.EINVAL):
                        state['pipe_closed'] = True
                        logger.debug("Output pipe closed by qBittorrent (%s); stopping result emission.", str(e))
                    else:
                        logger.error("Skipping malformed entry '%s': %s", raw_name, str(e))
                except Exception as e:
                    logger.error("Skipping malformed entry '%s': %s", raw_name, str(e))

        # ALARM 6 (Advisory): Surface any close near-misses (80%..89.9%) or un-added franchise seasons
        if ENABLE_UNMATCHED_ADVISORY_ALARM and not abort_event.is_set() and use_anilist and anilist_matcher is not None:
            if advisory_near_misses:
                sample = "; ".join("{0} ({1:.0f}% vs {2})".format(nm[:45], sc, trm[:30]) for sc, nm, trm in advisory_near_misses[:3])
                self._emit_ui_alarm(
                    "UNMATCHED_NEAR_MISS",
                    "{0} skipped release(s) scored 80%-89.9%: {1}".format(len(advisory_near_misses), sample),
                    "If one is your show, add it to ANILIST_CUSTOM_ALIASES in nyaasi.py.",
                    critical=False,
                )
            if advisory_new_seasons:
                sample_ns = ", ".join("{0} S{1:02d}".format(bt, bs) for (bt, bs) in sorted(advisory_new_seasons.keys())[:4])
                self._emit_ui_alarm(
                    "NEW_SEASON_NOT_IN_ANILIST",
                    "Skipped {0} franchise season(s) not on your AniList ({1}).".format(len(advisory_new_seasons), sample_ns),
                    "Add those season(s) to AniList (CURRENT/PLANNING) to include them automatically.",
                    critical=False,
                    desc_url="https://anilist.co",
                )

        total = time.time() - t_start
        reqs = list(req_times)
        logger.info("Search done in %.2fs | al_load %.2fs | seek %.2fs | first result at %s | %d results | al=%s | aborted=%s | q='%s' | %d requests, avg %.2fs, slowest %.2fs",
                    total, t_al_load, t_seek,
                    ("%.2fs" % first_result[0]) if first_result else "n/a",
                    state['shown'], "ON" if use_anilist else "OFF",
                    "YES" if abort_event.is_set() else "NO",
                    query_processed if query_processed else "<DEFAULT>",
                    len(reqs),
                    (sum(reqs) / len(reqs)) if reqs else 0.0,
                    max(reqs) if reqs else 0.0)



# ============================================================================
#  DOMAIN 5 & 6: SELF-DIAGNOSTICS (--doctor), TITLE DEBUGGER (--test) &
#  SELF-CONTAINED CONTROL CENTER GUI + CENTRALIZED LOG VIEWER
# ============================================================================

_CONTROL_CENTER_HTML_GZ_B64 = "H4sIAJGSFmsC/9U923LbxpLv/ooJnHWIPSREUpSsK122LMfaKLZXkpOz5XLZQ2BIIgIBGAB1iY+qzgfs476fqv208wX7CdvdMwMMLrxI9j5sEpvAYKZ7pqfv00AOfnj59ujiP94ds2k2C4aPDvCHBTycHFoitLBBcA9+ZiLjzJ3yJBXZoTXPxp0dSzeHfCYOrStfXMdRklnMjcJMhNDt2vey6aEnrnxXdOimzfzQz3wedFKXB+Kwh0AyPwvE8M0t507qs+ehf+qnGTsCKEkUsCMAJRJ2NXC6Bxuy66ODNLvFX8b2kijK2Fe4YqzTGU322OPuqNfrjfbhNuahCKAF7nf7T7HF5YmHDdv93uYmNoyixBMJNPUHm/0B31eAMnGTQaPYFt6YBs7mmcCRO4J3RxxbuOvCzKBpc2fkjXeKpk4f+/V2XGhU4KJLxNB3t7YE9rvmSQgN461d0aWJigSnIMYD+IemmfgIeTzYHMMIPaeEuwJatwdPBzs0zBOj+aQ0Az8cRwUqGHgHf/6VfWWj6KaT+n/6IfSXa4al3+zTc9zzNrR6t9BxxpOJD7Pr7rOYex4NgOup8CdTmFOv2/2XfTbi7uUkieYhkOSKJy2kvL0PGx9EiW5BEtpy7mPYys6Yz/zgdo9Z52ISCfb+xGqzDo/jQHTS2zQTszZ7Efjh5a/cPaf7VzCqzc6iUZRFbZbyMO2kIvHH+xIerAao0duMYRXRlUjGQXS9x6a+54lQrssB6LAiz0/jgAPmcSBuSiu5mu4zYkt5d62GpT4QlicwVD3s93cQS33VxGCwcEXRREGOb1gaBb6naUNPFS0qs8G/O56fCDfzIyA7kHA+C1V7Ok2AIER/mtgo4aEH08o3prcNqORffZqh3tksi2aLJ2JCm/bKm27SdgthUsO1ItrTbjff5sfjMexFZT088Cdhx4ftS2ExJLr7bMLjPUYkNBA7sGeA2sTXq1I5mYx4a2u73dvZbfcHO22nt11lMylzirg5YYAa7KlBkYR7/hxmtLu7W1vTdrdM39ggCFCAdatkoWmWJkHaQdM15Fe4LiAH9DWkqNcFYDsmu3aAbHyeRfvrcgURcjMnJGIazWGvw4JXpYCi8HVoL/ZYIMZZmaygScI05gkQTlPIZBbzMZG1ca35unaR/XoNxKYNcOdJioPjyJfMYFKy7yCLFTpCb8kWbsk6nPXHPM388W1HmZw9BvMGWzMS2bVANUBL8SURnV4/rRFubxpJPqyxXX9rq63/ON1Bs3qrgnM47NiVaIJXYuNNuyJGinSqrTZgc8vE5Yy4NxEV4ekitQtmg03ZXiwAdVWGltFexdblRebTWLrW/tYikS20bWcMVpy2oSwtJa2WRfESlXYfCdrOJWjG/dAU1jWhzPywo+RN6w6YnbQZ2r5s9deyGat0dVmvdVmf9vl7yEajiZHL6JCfVWGwrWbNWWJjEwYnoqV1C7yWjchC8lqquqmy6+vxseGK5JSsGU0tIdurtVYzIRboGlhJoWRKUl6RhjohYagTJz4Yo9uKlIGjJIDEE5w0jG71Nrc8MWmD89vfGbhP4aK/tb0pRnZVs+S+4lJs+YTHfpDhBozItQlFmrZ6Ts82RngQKyxQoJu77e0d/M/pDexGFWd0GWyZJHD5Ft8ysESXTRg2B+3e7tP27kA5Bg0YjC4lDDvbYsxdhUFJiKkI6ia60EzApeAS4l8Fv2Z8RJJtcnsYhaLyuLAPea9RELmXqtsk8b1O33yKLfv0N3DxDNoy0ZFaCFg1EbHgWavfRoU04zetbpv1xoltK3GSnFpAHtwX8mAhZNJC0ksqVNggR3cZ+5UNK0nnarmuWK2ybUPaV5A5l51gFDT5k40WjfwjEthxlMDU53EsEpensF+ByIDlO6gsCRvYfjErY7riVUw7zZ6yIhBZroExGUPqFMh0Plp78ibUYoeRtP+HNB+oSKO+65UpTPtmQAH/Sl4pxWzk9pWJUden38PG0bTGvgi8FWZIGsOMJ9lqoFICBtpzLTnC3SWGXSqk7fZWt/0U9NF27tPRBPcCnmYdd+rTXCtApCpRmPLWgvJjivxNBdbgoow7mKnRbNZsxHvjrfHufiViP+KpC1zB2VHkCQjbj8CsRzBd0A5RGBF1GiykwumJ1K2ydmn/VzA3mrpOHrQ7gxywmyWBEaPvSDarODUPYiICIkKv6i76YTzPPmS3sTi0UINYH9ultnA+G4mk2hrzNL2G7cT2VATgS7ZJ/0CAxVXmqhS7LUiurJTfRS5Pk39TcoN2q/JZODiaBfxwKhIfZCOaZ7ghpnGjte6NI3ee6gXqO71Meb/KAUJgBWGIg3NnmrRnIuQEwTZnvsuDb+ZTxYgyDrn2M3eKIUikvbhEgFUEc22wkR8SPyqjrfZtQATTc+33qzCJQgA5QpuS3RJjFrKpx2kxTWFvZSyUT4SPYB0gIA2OqR+mQg42+eZxf3tzMNhdFP6VXdWtdA3uMqa2NxJgNcWiGWopsiwj2UZcp9mcbjAtoUTc1GeSZc2l7A745mintpQtynPUFlKj+547Fe6l8NhfDNIujVg3+zVfsjFwXYqkIJLhZtAlelp/bWEc1xjAlJFkEViFEqXH/o0AzaRzjTsmAXu1POXj7rj3tM8Xb3Apf1ayyJVQfKshVlLIUeNyD9Ov0tqTYyzp2m3jv86WmQkuJX+q7vKfYMk8tGHAqooGsR8Epvkuy2Ap57ezIudn+lYLkoCIbc14ozGYoPGY4W+MiQZb7d7WTrvXq4AYu97mwDNBiGRlVLWzKGQKoglY0CiQGYmmpMZ1gpYN/zZD70bzWPX3url6QzSBuBJBQ5BPQAsfPbgKOjKmz/drsGC/DEa7V+SPVnJxunJpRL+MH9TMjcze2kH86lR2TkYQospuP+4+7Y56/fs77jumMQIr6bboqIN1WH9zC5UOEake4H4fW5pvL6qACq8k0fUCRtkpDUVJHiw9z6i40pRjrDqKJWFADtV7ow/QGhNgxNNXhmO5PWjyK6WkgLczLscOpQTsoDkqNJPzWsgqezioaqyu4akgR16cPT86LtaknD48IbSNXi+PX7z/udqLTg3NXidvXr2tdsJwwuzz+/OzNydvarBQz9n7K/Rc3wR0fHb29qwKBnRdI5RKBikHcnR2cnFy9PzU2NSawKngF7xWU85m6cQY5I3E0zHwCbrnnRG4nZeY6oKfDrZA+xR0IaUCYA/iRHSkwiRoXuR2Mj6iNGnZf8/1Q8DjVFDWmK4WxUgFJDwgN28xEqwf5eQ89jQXsXsd/Jn4qjuh1WVdGdb05ZIcCqIBcjl/pFHYicj3/S6q7Wk5J5EfETScMj9Uf+V68UbrRc0s7sjbEj1NQz/Jbjse1h7o3S/p3UbD1hzdKRmqpQ0PNlSVw8GGKsLAI3r48fwr5sJS0kOLx7GFZRAHHI9RdKs6wKYn8MzoTyecqh2eTHvD//nHf/6D6doLXXNxAPQJ9RggiDWU5RfYPITp9HII8fAcdGAHB3LQvx778sIHHkzw8JC9C+bgObDX89HBRqwmswGzUZd4oqRwwKXFfE9e5MDV2aZeKxlgi3k848i/hxbuFZadWMO36oo94TMQ0POMZxBvlpZBh1USyQi1NXSAcb/ki5LIqrgLZKngiTu1YL34qxC9lJu2DJMa1husjYmHfuCnmTXUpTAS168cwg1g/CXI8pG93trYQpGBsru0hm/khcbmJ0mULKNhPnD9lX2Zi+TWGv47/rTZS+HNY4XuwhdLkamRu/fYLvD4INgGKs5Rrb589/zdiUJ2xCFcW7pnemxve22EmUgzlJQLOjq7oDvNJZELItGEcHh68tvx2ijAgAHPYkFUAgbhT5C2U2hZshA5oNuI4GADZK2uIYzj2EIQ8Tkpo0OrUJlkBaRyNG2HxO2OJ52YZ1PMysOUo3Dsg8YOQc+k/ieXbsk6GPqgJvAYL6gDKbWgDFwufgUWGSZpsSh0A9+9hDlDm0TRskFA4Y4dTfFcKmVZxM7BB4izRdQ1cMmjLANuIlKRFYDP8Ba4dsznQZZWqanWcbBBqnj46FGZrnjSrBUyqnNgDvVEHpc2ElvbBPKUzeBMuY3oO6MVzAeXcZqHuZKCpZZmrVnaEVZmrtzqSWjGLUE8tN6HuBceVgoi+a2hYj29ttJu12eqjozN5cjcmZFzJcxf5rBBHXk6aTGgkSumUQBEPbReUSODrcpAWaaO41ianNJQ97tIMdhlAg0cTQNeYQ4+bWVTP3WueDAXtjmLGrOYXDIPpYC3soSGnc1DJfJVplvO4kv5mW5rTGxY0w3JVcR4ZeKqjFzBYamsZ8iJr88utYUlToHGwr42spc8U5TdddfOZeyb+1ceAQ+BJcwGqR+Uo/Ab2ABf64RyN9gSiQhAdAyPpN4znY+KnjHo8He32RQWu6k6l9l7vfnlNaloOFZOD66H//z7f62cHFbBwv3wNOLo0AKnfssUZXoCRRq2RaQrZxldJWQamic5XKSqHzS5islip5g0WjlDsF7WkELYlaTE0C79E9bDfnnROM/qbZWN+wt5Fg81Sw9RgffBhwFRZc+lwgLh61e6LNLiRfaNYknU4DslBX4fPXEbuoo1SVHAbV4+/Sa6rmufNbSZzGpf8FHrJ+nR/GTvFxpuzINUq7hX8yAAB5hPIJzKfDdlmFugbva3Yka/BfCOBTSgi4OrexuLkFV9n/UR1a07IIHQ1KDfKTVoCjaDrrE/xkB6o+vO0L46CKeSBSwkNZNUEHHW9l37LdKMTkUCWhn+XIM7CjqccQjv8eQruEXP5sCF2LZRUukBGwmKCs1uTnyrnjoVzGbghoHvjGcKUwD6KWW30TyBGB+8UbTvhGyecLIj8F8GDjWonlsWgo1mMuiBwDibsj9FEuHJHebH4BcsdyI8p0LUuCR9y1TMAnE8oTMBpoIz4BWYGoYvR2AVM3Y+FSJbLqRm9iDPFRSpAtPtpURBeSOfKkdYJQnq4kwqiegOal/vzwbLm/Yg4kDSNz0C5ZFv6ZOZx9PpPlNezug2F/i0yXurY5+H1xhHCq+GKRTXVSxvQ9h+ARYdWlP2ZJLt5+jiJJrArq5G6GGUVwX8ixAxcHCMR6yCp4JhSiRmsG0a3Uq4M3AYet0q4F/90J/NZ8CBwsOIUjp3K4HhzjJwDH91nP7PVZjn+DBBuVwXXAwiH43HVUAv/ZTSbrLXY/ah2/vIMAGjOwJFcCx4ppOVOMasu93p9Tv9bn+bdTLW3dJ3VbTHN+DYsfcXRxhKgi7xQw+NQ12R1eRuiQ0Fx156kcrhXOxWFv6kzoXU5RlFWMpuO8+pyKDkDXA1aHx2HoH6OFdOPYkyQUHQVD6TFtAN+2/Mct1J5jmU5lkWrmAmJlHii7TNzqhOAJRGm71TYlHJ2TROuMD0bTPOEzELZuzxmHxDleCB6bTZC+5eAodqIoNt0BmfxqkWKL5tqiqN0zxRpcMpO1So8Db7mXQDZYvAckuTU8rzUfKocd4a37fNusgHNU/8LaaY+m32O0lWqnJN52pUm53/fiZDhzZ7HvBkprkDHI7JIuYwcDZPfu3Z68TUo7XMKa6HYv7hKfIMZbM6xMawA6P5BIt9W0oFEWilbewiO9yv2e4mR1h5vvvl4+VKNmNJCgBxd+hRJQHw4Xw+St+RWfnIXkeZCNhJOJ3PeJiy8z7rgNVgrV53pxvb7MPTF7tHg6Pt3kdndnllVdQt5QG+CWBlJUucep2iME6cwghDhHKmgfYDk4vosOKvVDFNzmpdncdJfkSgT2YMWsIdEnN4hMiYVQC30Nf0wzQGTmNA/wTMCfiA6TwZwzSp6IsDuA1ludu5jzAjtkndKIFGfLUqdz6UtwIBL8xprShtCaMeh1d+EoUz9FylYL0WPADXsxScaJ71VGamzLXrJXjy8Ed0oBGdS/cyJ32N8+UZm06d6UM3lTojgKqlwiUZHfccZAn8mQ4VErjCO52jU7cvRcb9QN1v4IgNOboCkU6OJER03gNc9KG1aS2OXHI+MNdKnCBuQDWBHxGgfvAKEsNmZl4+C3lWZXIjrfU7ehMyub2YWfTaygqmu4CJzMhSpaMwU/GbL64LjadCrZie43nyOspPzcmoybEawhCjlyypkQtV5QgdLAlKV2UJdJFN6aQMGg+t56enZqQtMlibDCFaP8Gzn2C74WfNaFqhMeFTOcJCDPQUcdDFw7FQLmghFnqKWFTK6KFYsBxiIRJ8iDjw9+EoVDXFQizqOSLCy4cjomqLhWjoKSKhi4dj0eUYCxHpDogLr9fPrTTbfkr3SXe/bPtV/I+qoZ747+1WEv9meqmMVpYxS1wgSp1cLKsg+1sSpDzwAM1DvwCUUpwLjhMUkigmBae8DClCQxq3x5SkyC4rRkqx0CMV9681klhdD5QsvdY4zb96qLpfc7RkSj1W8d5aI3NG04N1w5rj3756lQ+F6+ZRaItw91f5bsWZZMznKfGIIQAZ+PYBMsI7fIgcRhfsAuz1AvZf5oOUePVMjCHGnD4AjLjBT3RoOMd0ty6YegbVBZ840cCO8GY9P7Ri70bRTSHWeDNcM/FQOXilC/1TOlzkqXZ06VLDf3SQ0tnw8JELwXvGLt7+cvyGHbJQXLP3Z6dSmbzjCZ+lLZk1AZsvA1BHqh/bmYisBWAvRWjZ7G9/w6r3R4HI2PnR6+NfnwOwDx9lw2/PT98fn0PD1zvZcPr250+vTk4vjs+gkSx00f7u+fvz45fQTh5n0X5x8it1D+dBsP/o0XgeSieJ1tWapRDZ++lxktj0YolcFYQrhwz8zTk6yDjf40Dg5YvbE6+lKEJFoSJwUMUeqbchDxnAU+2k9BxZz3SEviI8JUTsGbPUh0sstgfX8v1SqzROxX24TCrapqfEPBf+TEDc0YKunzI9iU+IGwyIftiy2eGQfW2Eh8VS1j67a7PNfrcLEO4ePeJ4LsJy2vDYb2EpQpvNRDaNgAt+Pr6w5AdPDpGQJrFAIaS4R6pvm8lT1XQPmqy/dlSBVOeCNnxPccwdu8Op+2PWoq+o/HAod8hWr/cgUEcB+mAp+nYuwKhZH3ER+BUUldjYwMDM2i+GEcBD9m/nb9/A6hM/nPjjW0Jj6++7yJnjlvBr7meMdIVaMsKgjrIT2uy8X0KHBS1bz/2HxIkubZZNsU4XZeAYE0ItHIPV6LDpwN8t6/XFxTtmsb/AeBnF2QQhEdk8kdUqtAs5/YtzHd+TFMmZkdIz56Rto+R5ELQs4zMDlu2Mo+SYw1pGyAAjh+QZI0tHateWrgmDzXQQMTANvmrLDmEDABnNaxmyPKgoUMWIKl6GKnZ8jzBQFIKE0KgkjWXHF6AwDxcgb302lvmhqO/58avv3VkfP5fnXZdYo4bDrohsgfxZce3QW4VvMIn/ofvRHOEAR81AvvZgDZoN9OoovrKZYXlwXx+6d9zzjq9gHNJUhOAUWmREgJ5SvAsuKW2ljZQteAliucuXWHXSGgd8UuGmKqGK8hS7pjhwOOou810SUmBSoZQYOBGhlxeImMqCDi2kupDmYA+0PWY6KK8rb1TmVN4QzeSlzu/hnVQf0mLkdMNCH6n3WhLPB2xx6PojSqJsdTQg24nnqRyGhb7EQ29Hf8D2OJfiNlVAin2ZEHD1wgSuZgph/DJLoRKTyPD6TQvSGjjOVuK/b8CTXwdZAnBUg0VDbDmywtiKBpOPTiDCSTaVgxC344fAT68vfj1FXap0Z9G9Rk/lR8hJ4qvch8o2SwIDsT7ul/qgOjSW4SaCZ0KtBLnsyrL1AOgqVccbfNMWpkNEs8zHmrkBDxpRhRLUzGl0DcaVo7PY1J/eoz1ktA55Q96GXR1Zmjq9Fbzm3LFvZfL0GoBV6mAS+7PpZcm3i60hKDG1prt62YZ8HTjvhDeq1+fKzOnt3jVnjn2rM8c2K4dJeg0xYiQp1dsoigLLztlBQSkvL+Aj8J50ZSRpKHAezZiU3vsjB5bU+CUpcb1+i/34FRkM9Ix6P5BUjHU3LFXVyRcG81q5gw1CixQpTa1sQiyZ+rabFCvFoKBZhdQfVe6GpYF08QTk0VHz2jc0K1WxaQ2C/9yB5wWRSwMN3Wnku6JMRdq9VCzbPBlfFfvHFGAJLkXG/vCx0FSuKbYFDnBtluCQkZ2JgxwqGYzDOHefbstKxjV743rPyeNqwSCbVqzuXdum0XIhAgwmQ6qZo+ERfn8OTMcRGt8WdDfmcmdcU89v2kRa09ItVCxkTijFrxCt3GE/hMgJ9qPSPA4injXsOzDlkj1RLFtMChoUUKZfnjce1mej0eI4IBTisrpOr2kQlgegHz4H2z3GNxPkKGxWWhcum8bxm8Zx0KzH8ZvyCjRLwW/5QX1XJQX0phrs0rC9TTvxjMX4Cc4ToGZ598kYdAFyr4veHPV6hdRq7lcSiyrfNHJpjX9gKWvwDx1w1/mEopBFbKK/AWDOEkIQTebnScJvHT+lXymaz5D2zh+RH7aABBZSoJBcZSdLsIykIfLQUTSb8U4qgGxU3kSoUqs05Ns2s7wLDrihPqy0Dfp7xuNWSh6wcsZB8cm06QuwUIKH32GvMl7dqu8nuLRKcELBAURDl3/tAi0dZWwXCgt79iz319YVme+vB0t8bPhd5T74NuSChwgxf0gOqfkUequHchZ3djm4KFWffzGjCwwsWl9yL494o+4mLovHpPNZGFI0yhWf30ez9wOZXDBDhm8KnpAbzMFBa6V25Sl6beZjubyG7AxCf4ZaW9yYsVVOhEqiBusMddk7zTLD754Zsy1lLzCtY23A3xuyGFGzZ554o7xFCg7OjEuPQj7P83D0XEo6Pv96J5+Xoz310dZFIYyuRq+G4dYVhjYydXIlq9ppIwdOrnuXwoxv6yBVHXsBOJYNpnpbChQrvqtQCVCkisY/udEcWgFgdw1wmO+ugpPEdTBVeXr82/EpTU6eT6yAWDlmsXNF8XCQpXeQauTU7yQV9JR89AkkUtCHkhBRvbjWMuJVGqbC/cLILaUar0+lBAZ/Z+ZO2DA/C0sqZiLXlSswUG38ciyUPaphodaU/fPv/22QRQ+ZpyLJ6eJiOZOnaVExKvclgPUmyhhWrwvvm5ZoyZKFah28gimVu5FBomIOUkfMpUqVlrDxhWvKpVuvOPCBhwUPqJdUxbNkF+HMRJryiWgzbWEa1Jn5Fk+jOktE2qDNcBg6Me/enmOW+qtyRva04rp7qKgDuv/nkt60d0zv1zlVzMN2UWoa1qrEGTUAMXdLfcHDn82E54N7E9yCy2HWvdvWYnagt7DGxBP3YYLSK4QVLqjuPPU1t15vtexomsfSyuV7iTwI8pfekAz4fhTz1MuKSxYmRz9gZXlV1CS6iC74SC4P1WLeUCR19euxRp48U0cbC3Lk1mOzRkr2lsPpspKpuV9p09mcaqzrJUyOUcRE+ZeaC9IgsXKeWhfWZ6d93JYn0y3LExwq/RWgbnDVCYuMpd49Pz/HENCKKFXdKj/FM3h6it8TIHcLRN3IkUmaJ8viLqN7llQJDFRJsyQKJ8Mfv7oOGoI7/EIBtUiiURcjr0XfbYLOQXpn0SA53bs8z6UG4SOPCtnuqC1PfElSlgKZpORMs2XJZfWOf83jISWI0oLq5e0vVkmW1KvaBk8A5WZxIDKhXYXqeHuxbClodHh2T9kyCj2NmEB+l3nZcW5RFasUq4oc8kM+AmHm61U2bZ6thKsqRAkWXFetL85Wvsdo7a9t7hBwydzJJer9raOpnIQmWICKh61t1m/YiIZpHjfshtqGwnab5UvBlTrJLZ3YQ+uK+OtxqXgv/5LUA8818aNEKOg4G1po5WDOLAYol57kc8+rCn4o7pYeNZaLW6qSZIB8hnWiKQCh+hbSPkW5i9UU7Bmzb3SOvmBgH2J15fuzkyMQQYgdQUkt9iqKkjDbSHVZ9v4SFvxMLIgHnc/IGTn88Wuxx3dPvsD9l7snqJkOB93u59U6R56ZNjheWZTx4BOeNab38LrwndaaH48s7+ALS59Gt5kCZ7MN1uv2B5ggeIUfCGz1pEf/ywurdCYX3SyTcl2AUyIa/S+BAC+ixSJZv8jQY+4K8zJKX3+uVvYk4HyXbYL8GBeaA1BMhSmodkFmR3HBbrQzd3KIvF40apZOqFvq8li8hmm3QMDTiV1YHDppotnaKl1o5V9JvSlZPFo1LPOz+QJDwwue+mtE+IanNXyD0cKEaTLJAnh8N1K93qfSPU5+5pWfohbCZNNcUjeJguAiwrRccf+aXjisqbmy8jLWn0rhUrUZKiea6pxSIigP2tr48ORgaH3cmLQZuSKtr8x6YoEMUzU9aucDugsyuhnSzYRufrJ+wpsv8whu2d0H96PdmNup1EXmKrUQ+5r3n6vYuqeMYrYhwwfTdASysg+ZZ60oqUmp5TiVCTfrwnFrCQfaBx1q4FLWCCJxRD7+Pr6AUWS3In4gqlD3xUFEyWiYy8RhMNNahfuSyIHGrBM5FJxplB/SIqpVddNEjNHdLNYjhzyjCjtQxw0mgWqw7LvPTWxXekNekk+Fc/AAIwD1EH0We32nRaVENhD8/QO2zzLVAa4xqlQj33PH6Ia15BMjR3OnUjP25yURKq383nFc5TX4FTymVy5HPSBY1YwmX3DXWRo+hyD9CaOs0hKOU2/or7HIMv7qGzz7j0pyYFZWgpye4Ld1wIXQhYePaiqaPXmyxFXmuR9QOHau/EBamrt2drWyqo3vH2MFIxgrVZV6sKG++LYh/+98/wsGkMM/rm8AAA=="
_LOG_LINE_RE = re.compile(r'^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2},\d{3})\s+\[([A-Z]+)\]\s+(.*)$')


def _get_log_file_path():
    for h in logger.handlers:
        bf = getattr(h, "baseFilename", None)
        if bf:
            return bf
    return _find_data_file("nyaasi_plugin.log")


def _read_parsed_logs(level_filter="ALL", query="", tail=400):
    log_path = _get_log_file_path()
    if not os.path.isfile(log_path):
        return {"path": log_path, "size_bytes": 0, "total_lines": 0, "entries": []}
    size_bytes = os.path.getsize(log_path)
    entries = []
    q_low = str(query or "").strip().lower()
    lvl_f = str(level_filter or "ALL").strip().upper()
    try:
        with open(log_path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except Exception:
        lines = []
    for ln in lines[-2000:]:
        ln = ln.rstrip("\r\n")
        m = _LOG_LINE_RE.match(ln)
        if m:
            ts, lvl, msg = m.group(1), m.group(2), m.group(3)
        else:
            ts, lvl, msg = "", "INFO", ln
        if lvl_f != "ALL" and lvl != lvl_f:
            continue
        if q_low and q_low not in msg.lower() and q_low not in lvl.lower():
            continue
        entries.append({"ts": ts, "level": lvl, "msg": msg})
    return {
        "path": log_path,
        "size_bytes": size_bytes,
        "total_lines": len(lines),
        "entries": entries[-int(tail):],
    }


def run_doctor():
    """Run full self-diagnostics across Python, Win32 APIs, DPAPI, Config, AniList, Mirrors, and Logs."""
    _load_external_config()
    checks = []
    checks.append({
        "name": "Python Runtime",
        "status": "PASS",
        "detail": "{0} on {1}".format(sys.version.split()[0], sys.platform),
    })
    if os.name == "nt":
        checks.append({
            "name": "Windows Explorer Natural Sort (StrCmpLogicalW)",
            "status": "PASS" if _WIN_STRCMP_LOGICAL is not None else "WARN",
            "detail": "shlwapi.dll::StrCmpLogicalW active" if _WIN_STRCMP_LOGICAL is not None else "Using fallback natural sort",
        })
        dpapi_ok = False
        try:
            probe = _dpapi_protect("nyaasi-doctor-probe")
            dpapi_ok = (probe is not None and _dpapi_unprotect(probe) == "nyaasi-doctor-probe")
        except Exception:
            dpapi_ok = False
        checks.append({
            "name": "Windows DPAPI Token Encryption (crypt32.dll)",
            "status": "PASS" if dpapi_ok else "WARN",
            "detail": "CryptProtectData/CryptUnprotectData round-trip verified" if dpapi_ok else "DPAPI unavailable",
        })
    else:
        checks.append({"name": "Platform Collation", "status": "PASS", "detail": "POSIX natural sort fallback active"})

    cfg_path = _find_data_file(ANILIST_CONFIG_FILENAME)
    checks.append({
        "name": "External Config (nyaasi_config.json)",
        "status": "PASS",
        "detail": "{0} ({1} active overrides)".format(cfg_path, len(_ACTIVE_CONFIG_OVERRIDES)),
    })

    auth_path = _find_data_file(ANILIST_AUTH_FILENAME)
    auth = _load_auth_payload(auth_path)
    checks.append({
        "name": "AniList OAuth2 Token",
        "status": "PASS" if (auth and auth.get("access_token")) else "WARN",
        "detail": "Authorized as {0} (DPAPI={1})".format(auth.get("username") or "user", bool(auth.get("dpapi_protected"))) if (auth and auth.get("access_token")) else "No saved token (run Sync/Authorize)",
    })

    cache_path = _find_data_file(ANILIST_CACHE_FILENAME)
    cache = _read_json_file(cache_path)
    if cache and isinstance(cache.get("all_titles"), list):
        age_s = int(max(0, time.time() - float(cache.get("fetched_at", 0))))
        checks.append({
            "name": "AniList Title Cache",
            "status": "PASS",
            "detail": "{0} anime, {1} titles (age {2}s, TTL {3}s)".format(
                cache.get("anime_count", 0), len(cache["all_titles"]), age_s, ANILIST_CACHE_TTL
            ),
        })
    else:
        checks.append({"name": "AniList Title Cache", "status": "WARN", "detail": "Cache missing or empty"})

    log_path = _get_log_file_path()
    log_sz = os.path.getsize(log_path) if os.path.isfile(log_path) else 0
    checks.append({
        "name": "Centralized Logger",
        "status": "PASS",
        "detail": "Level={0}, Redact={1}, Size={2:.1f} KB ({3})".format(
            LOG_LEVEL, LOG_REDACT_SECRETS, log_sz / 1024.0, os.path.basename(log_path)
        ),
    })

    overall = "PASS" if all(c["status"] == "PASS" for c in checks) else ("FAIL" if any(c["status"] == "FAIL" for c in checks) else "WARN")
    return {"overall": overall, "version": "4.0", "checks": checks}


def run_title_test(torrent_title):
    """Debug how nyaasi.py v4.0 parses and scores a single torrent title against your AniList cache."""
    _load_external_config()
    cache_path = _find_data_file(ANILIST_CACHE_FILENAME)
    cache = _read_json_file(cache_path) or {}
    matcher = AniListTitleMatcher(cache)
    head, core, full, segs = _extract_torrent_surfaces(torrent_title)
    season = _extract_season_number_from_torrent(torrent_title)
    ep = _extract_episode_number_from_torrent(torrent_title)
    grp = _extract_release_group(torrent_title)
    sc, term, meta = matcher.match_full_info(torrent_title)
    matched = bool(sc >= matcher.threshold_pct)
    return {
        "input_title": torrent_title,
        "matched": matched,
        "score_pct": round(sc, 2),
        "threshold_pct": matcher.threshold_pct,
        "matched_via": term,
        "release_group": grp,
        "detected_season": season,
        "detected_episode": ep,
        "anilist_meta": meta,
        "formatted_preview": _format_auto_selected_name(torrent_title, _format_seq_number(1, 37), _resolve_status_badge(meta.get("status"))) if matched else torrent_title,
        "surfaces": {"head": head, "core": core, "segments": segs},
    }


def run_gui_server(port=0, token=""):
    """Run the self-contained loopback HTTP + REST API server for NyaasiControlCenter.exe."""
    _load_external_config()
    session_token = str(token or secrets.token_hex(16))
    html_bytes = gzip.decompress(base64.b64decode(_CONTROL_CENTER_HTML_GZ_B64))

    class ControlCenterHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            logger.trace("ControlCenter: " + format, *args)

        def _authorized(self, parsed):
            hdr = self.headers.get("X-Control-Token", "")
            qs = urllib.parse.parse_qs(parsed.query)
            qtok = (qs.get("token") or [""])[0]
            return secrets.compare_digest(hdr, session_token) or secrets.compare_digest(qtok, session_token)

        def _send_json(self, obj, code=200):
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self):
            try:
                n = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                n = 0
            raw = self.rfile.read(max(0, n)).decode("utf-8", errors="replace")
            return json.loads(raw) if raw else {}

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(html_bytes)
                return

            if not self._authorized(parsed):
                self._send_json({"error": "Unauthorized"}, code=403)
                return

            if parsed.path == "/api/config":
                _load_external_config()
                vals = {}
                for item in CONFIG_SCHEMA:
                    v = globals().get(item["key"])
                    vals[item["key"]] = list(v) if isinstance(v, tuple) else v
                cache = _read_json_file(_find_data_file(ANILIST_CACHE_FILENAME))
                al_summary = None
                if cache:
                    al_summary = {
                        "anime_count": cache.get("anime_count", 0),
                        "title_count": cache.get("title_count", 0),
                        "username": cache.get("username", ""),
                        "fetched_at": cache.get("fetched_at", 0),
                    }
                self._send_json({
                    "version": "4.0",
                    "python": sys.version.split()[0],
                    "config_filename": ANILIST_CONFIG_FILENAME,
                    "override_count": len(_ACTIVE_CONFIG_OVERRIDES),
                    "schema": CONFIG_SCHEMA,
                    "values": vals,
                    "anilist": al_summary,
                })
                return

            if parsed.path == "/api/doctor":
                self._send_json(run_doctor())
                return

            if parsed.path == "/api/logs":
                qs = urllib.parse.parse_qs(parsed.query)
                lvl = (qs.get("level") or ["ALL"])[0]
                q = (qs.get("q") or [""])[0]
                tail = int((qs.get("tail") or ["400"])[0])
                self._send_json(_read_parsed_logs(lvl, q, tail))
                return

            if parsed.path == "/api/logs/export":
                lp = _get_log_file_path()
                raw = open(lp, "rb").read() if os.path.isfile(lp) else b""
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="nyaasi_plugin.log"')
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return

            self._send_json({"error": "Not found"}, code=404)

        def do_POST(self):
            parsed = urllib.parse.urlparse(self.path)
            if not self._authorized(parsed):
                self._send_json({"error": "Unauthorized"}, code=403)
                return
            try:
                body = self._read_json_body()
            except Exception as exc:
                self._send_json({"error": "Invalid JSON: " + str(exc)}, code=400)
                return

            if parsed.path == "/api/save":
                cfg_path, cnt = _save_external_config(body.get("values") or {})
                logger.info("Control Center saved %d settings to %s.", cnt, cfg_path)
                self._send_json({"ok": True, "config_path": cfg_path, "override_count": cnt})
                return

            if parsed.path == "/api/reset":
                cfg_path = _reset_external_config()
                logger.info("Control Center reset settings to v4.0 defaults (%s).", cfg_path)
                self._send_json({"ok": True, "config_path": cfg_path})
                return

            if parsed.path == "/api/test":
                self._send_json(run_title_test(body.get("title") or ""))
                return

            if parsed.path == "/api/logs/level":
                lvl = str(body.get("level") or "DEBUG").strip().upper()
                cur = dict(_ACTIVE_CONFIG_OVERRIDES)
                cur["LOG_LEVEL"] = lvl
                _save_external_config(cur)
                logger.info("Centralized log level changed via Control Center -> %s", lvl)
                self._send_json({"ok": True, "level": lvl})
                return

            if parsed.path == "/api/logs/clear":
                lp = _get_log_file_path()
                try:
                    open(lp, "w", encoding="utf-8").close()
                except Exception as exc:
                    self._send_json({"error": str(exc)}, code=500)
                    return
                self._send_json({"ok": True})
                return

            if parsed.path == "/api/anilist/sync":
                auth = _load_auth_payload(_find_data_file(ANILIST_AUTH_FILENAME))
                if not auth or not auth.get("access_token"):
                    self._send_json({"error": "Not authorized yet. Run `python nyaasi.py` once to authorize AniList."}, code=400)
                    return
                try:
                    fresh = fetch_anilist_anime_lists(
                        auth["access_token"],
                        user_id=auth.get("user_id"),
                        username=auth.get("username"),
                        statuses=ANILIST_STATUSES,
                        timeout=ANILIST_API_TIMEOUT,
                    )
                    _atomic_write_json(_find_data_file(ANILIST_CACHE_FILENAME), fresh, restrict_perms=False)
                    self._send_json({"ok": True, "anime_count": fresh["anime_count"], "title_count": fresh["title_count"]})
                except Exception as exc:
                    self._send_json({"error": str(exc)}, code=500)
                return

            if parsed.path == "/api/anilist/logout":
                for fn in (ANILIST_AUTH_FILENAME, ANILIST_CACHE_FILENAME):
                    fp = _find_data_file(fn)
                    if os.path.isfile(fp):
                        try:
                            os.remove(fp)
                        except OSError:
                            pass
                self._send_json({"ok": True})
                return

            self._send_json({"error": "Not found"}, code=404)

    srv = _ReusableHTTPServer(("127.0.0.1", int(port)), ControlCenterHandler)
    actual_port = srv.server_address[1]
    url = "http://127.0.0.1:{0}/?token={1}".format(actual_port, session_token)
    print("READY " + url, flush=True)
    logger.info("Control Center loopback server listening on 127.0.0.1:%d", actual_port)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


def run_gui_tk():
    """Zero-dependency pure-Python tkinter desktop fallback Control Center (no web browser)."""
    import tkinter as tk
    from tkinter import ttk, messagebox
    _load_external_config()
    root = tk.Tk()
    root.title("Nyaa.si AniList Control Center v4.0 (Fallback Desktop GUI)")
    root.geometry("920x660")
    root.configure(bg="#0b111b")

    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True, padx=10, pady=10)
    vars_map = {}
    group_titles = {
        "search": "Search & Display",
        "anilist": "AniList & Matching",
        "network": "Network & Mirrors",
        "query": "Query & Dedup",
        "security": "Auth, Security & Logs",
    }
    for gkey, gtitle in group_titles.items():
        frame = tk.Frame(nb, bg="#111927")
        nb.add(frame, text=gtitle)
        canvas = tk.Canvas(frame, bg="#111927", highlightthickness=0)
        sb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg="#111927")
        inner.bind("<Configure>", lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        for item in CONFIG_SCHEMA:
            if item["group"] != gkey:
                continue
            row = tk.Frame(inner, bg="#162133", padx=8, pady=6)
            row.pack(fill="x", padx=8, pady=3)
            tk.Label(row, text=item["key"], fg="#f1f5f9", bg="#162133", font=("Consolas", 10, "bold")).pack(anchor="w")
            tk.Label(row, text=item["desc"], fg="#8ea0ba", bg="#162133", font=("Segoe UI", 9)).pack(anchor="w")
            cur = globals().get(item["key"])
            if item["type"] == "bool":
                v = tk.BooleanVar(value=bool(cur))
                tk.Checkbutton(row, variable=v, bg="#162133", fg="#e6edf7", selectcolor="#0b111b").pack(anchor="w")
            else:
                txt = ", ".join(cur) if isinstance(cur, (list, tuple)) else str(cur)
                v = tk.StringVar(value=txt)
                tk.Entry(row, textvariable=v, width=60, bg="#0b111b", fg="#e6edf7", insertbackground="#38bdf8").pack(anchor="w", pady=2)
            vars_map[item["key"]] = (item, v)

    def _on_save():
        out = {}
        for k, (item, v) in vars_map.items():
            out[k] = v.get()
        p, cnt = _save_external_config(out)
        messagebox.showinfo("Saved", "Saved {0} settings to {1}".format(cnt, p))

    bar = tk.Frame(root, bg="#0b111b")
    bar.pack(fill="x", padx=10, pady=(0, 10))
    tk.Button(bar, text="Save to nyaasi_config.json", command=_on_save, bg="#0284c7", fg="#ffffff", padx=14, pady=6).pack(side="right")
    root.mainloop()
    return 0


def launch_control_center_gui():
    """Launch NyaasiControlCenter.exe (self-contained native WebView2 window) or tkinter fallback."""
    script_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
    exe_path = os.path.join(script_dir, "NyaasiControlCenter.exe")
    if os.name == "nt" and os.path.isfile(exe_path):
        subprocess.Popen([exe_path, "--script", os.path.abspath(__file__)])
        return 0
    return run_gui_tk()


if __name__ == '__main__':
    sys.exit(run_anilist_setup_and_sync())
