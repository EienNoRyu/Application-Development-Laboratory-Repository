# -*- coding: utf-8 -*-
#VERSION: 3.9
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

# ============================================================================

import argparse
import calendar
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


configure_logging(LOG_LEVEL)

try:
    from HTMLParser import HTMLParser
except ModuleNotFoundError:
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
_ANILIST_USER_AGENT = "nyaasi-qbt-plugin/3.9"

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
        media {
          id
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

    return {
        "id": media.get("id"),
        "romaji": (title_obj.get("romaji") or "").strip() or None,
        "english": (title_obj.get("english") or "").strip() or None,
        "native": (title_obj.get("native") or "").strip() or None,
        "userPreferred": (title_obj.get("userPreferred") or "").strip() or None,
        "synonyms": [s.strip() for s in synonyms if isinstance(s, str) and s.strip()],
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
            })
        else:
            query_str = urllib.parse.urlencode({
                "client_id": client_id,
                "response_type": "token",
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

    auth = _read_json_file(auth_path)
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

    __nonzero__ = __bool__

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
                for rvar in self._fuzzy_romaji:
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
                for lvar in self._fuzzy_latin:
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

    auth = _read_json_file(auth_path) or {}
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
        _atomic_write_json(auth_path, tok_info, restrict_perms=True)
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


class nyaasi(object):
    """Class used by qBittorrent to search for torrents."""

    url = 'https://nyaa.si'
    name = 'Nyaa.si'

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
        try:
            import urllib.parse as urlparse
        except ImportError:
            import urllib as urlparse

        unquoted_what = urlparse.unquote(what.replace('+', ' '))
        without_al, use_anilist = parse_anilist_flag(unquoted_what)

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
        alarm_emitted = {"done": False}
        advisory_near_misses = []
        advisory_new_seasons = {}
        state = {'shown': 0, 'selected': 0, 'pipe_closed': False}
        buffered_entries = []
        use_buffered_natural_sort = bool(NATURAL_SORT_ORDER) and (bool(SHOW_RESULT_INDEX) or bool(auto_select_active) or bool(use_anilist))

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
            is_auto_selected = False
            if anilist_matcher is not None:
                t_name = each.get('name', '')
                score, matched_term = anilist_matcher.match_details(t_name)
                if use_anilist:
                    if score < anilist_matcher.threshold_pct:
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
                    if score >= anilist_matcher.threshold_pct:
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
                if use_buffered_natural_sort:
                    buffered_entries.append((item, raw_name, bool(is_auto_selected)))
                    return
                if auto_select_active:
                    if is_auto_selected:
                        sel_num = _format_seq_number(state['selected'] + 1) if SHOW_RESULT_INDEX else None
                        item['name'] = _format_auto_selected_name(raw_name, num_str=sel_num)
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
            for attempt in range(1, attempts + 1):
                if abort_event.is_set():
                    return None
                t_req = time.time()
                try:
                    res = retrieve_url(target)
                    req_elapsed = time.time() - t_req
                    req_times.append(req_elapsed)
                except Exception as e:
                    res = None
                    last_err = str(e)
                    logger.warning("Fetch of page %d failed (attempt %d/%d): %s", page_num, attempt, attempts, last_err)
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
            if auto_select_active:
                matched_buf = _windows_natural_sort([e for e in buffered_entries if e[2]], key_fn=lambda e: e[1])
                unmatched_buf = _windows_natural_sort([e for e in buffered_entries if not e[2]], key_fn=lambda e: e[1])
                ordered_entries = matched_buf + unmatched_buf
                total_numbered = len(matched_buf)
            else:
                ordered_entries = _windows_natural_sort(buffered_entries, key_fn=lambda e: e[1])
                total_numbered = len(ordered_entries)

            for item, raw_name, is_sel in ordered_entries:
                if state['pipe_closed'] or abort_event.is_set():
                    break
                if auto_select_active:
                    if is_sel:
                        num_str = _format_seq_number(state['selected'] + 1, total_numbered) if SHOW_RESULT_INDEX else None
                        item['name'] = _format_auto_selected_name(raw_name, num_str=num_str)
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


if __name__ == '__main__':
    sys.exit(run_anilist_setup_and_sync())
