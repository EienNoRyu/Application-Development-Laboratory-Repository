#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""12-Scenario Absolute-Limit Stress Test & Programmatic LBBDSA Suite for nyaasi.py."""

import concurrent.futures
import json
import os
import subprocess
import sys
import time
import urllib.parse


import re

_BOLD_TO_ASCII = str.maketrans("𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗", "0123456789")
_DISPLAY_PREFIX_RE = re.compile(
    r'^(?:#\s+(?:\[([0-9𝟎-𝟗]+)\]\s+)?(?:\[\u2605\]|🌟|⭐|★)\s+|'
    r'(?:(?:\[\u2605\]|🌟|⭐|★)\s+)?\[([0-9𝟎-𝟗]+)\]\s+|'
    r'(?:\[\u2605\]|🌟|⭐|★)\s+)'
)

def strip_display_prefix(name):
    return _DISPLAY_PREFIX_RE.sub('', name or '', count=1)

def extract_seq_index(name):
    m = _DISPLAY_PREFIX_RE.match(name or '')
    if not m:
        return None
    raw_num = m.group(1) or m.group(2)
    return int(raw_num.translate(_BOLD_TO_ASCII)) if raw_num else None

def is_auto_selected_row(name, badge, pin_top=True):
    s = name or ''
    if pin_top:
        return s.startswith('# ') and ((badge + ' ') in s[:24])
    return s.startswith(badge + ' ')

def run_nova2_query(nova2_path, engines_dir, query, timeout_sec=180):
    """Run a real live search through qBittorrent's native nova2.py engine."""
    cmd = [sys.executable, nova2_path, "nyaasi", "all", query]
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    t0 = time.time()
    proc = subprocess.run(
        cmd,
        cwd=engines_dir,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_sec,
        env=env,
    )
    elapsed = time.time() - t0
    rows = []
    for line in proc.stdout.splitlines():
        if "|" in line:
            parts = line.split("|")
            if len(parts) >= 2:
                rows.append({
                    "link": parts[0].strip(),
                    "name": urllib.parse.unquote(parts[1].strip()),
                    "size": parts[2].strip() if len(parts) > 2 else "",
                    "pub_date": parts[7].strip() if len(parts) > 7 else "",
                })
    return {
        "query": query,
        "returncode": proc.returncode,
        "elapsed_sec": round(elapsed, 2),
        "count": len(rows),
        "names": [r["name"] for r in rows],
        "stderr": proc.stderr.strip()[:1000],
    }


def main():
    app_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    engines_dir = os.environ.get("QBT_ENGINES_DIR", "")
    nova2_path = os.environ.get("QBT_NOVA2_PATH", "")
    out_report = os.environ.get("LBBDSA_REPORT_PATH", os.path.join(app_root, "lbbdsa_programmatic_report.json"))

    if engines_dir and os.path.isdir(engines_dir):
        sys.path.insert(0, engines_dir)
    else:
        sys.path.insert(0, app_root)

    import nyaasi

    report = {
        "plugin_version": getattr(nyaasi, "_ANILIST_USER_AGENT", "unknown"),
        "python_version": sys.version,
        "platform": sys.platform,
        "deterministic_replay": {},
        "edge_case_unit_tests": {},
        "adversarial_and_concurrency": {},
        "live_stress_searches": [],
        "live_pair_audits": {},
        "all_passed": False,
    }

    with open(os.path.join(app_root, "test_data", "nyaasi_anilist_cache.json"), encoding="utf-8") as f:
        cache = json.load(f)
    with open(os.path.join(app_root, "test_data", "logged_torrents_2026_12_05_06.json"), encoding="utf-8") as f:
        gt = json.load(f)

    t0 = time.time()
    matcher = nyaasi.AniListTitleMatcher(cache)
    build_ms = round((time.time() - t0) * 1000, 1)

    # 1. Deterministic 170-torrent replay (2026-12-05 + 2026-12-06)
    t1 = time.time()
    failures = []
    match_cnt = 0
    skip_cnt = 0
    for item in gt:
        sc, term = matcher.match_details(item["name"])
        actual = "MATCH" if sc >= matcher.threshold_pct else "SKIP"
        if actual == "MATCH":
            match_cnt += 1
        else:
            skip_cnt += 1
        if actual != item["expected"]:
            failures.append({
                "day": item["day"], "name": item["name"],
                "expected": item["expected"], "actual": actual,
                "score": sc, "term": term,
            })
    report["deterministic_replay"] = {
        "total": len(gt), "matches": match_cnt, "skips": skip_cnt,
        "failures": failures, "passed": len(failures) == 0,
        "matcher_build_ms": build_ms, "replay_ms": round((time.time() - t1) * 1000, 1),
    }

    # 2. S07-S09 Edge-Case & Adversarial Unit Tests
    u = {}
    sc_mrm, t_mrm = matcher.match_details("[ToonsHub] Magic Repo Man S01E10 1080p BILI WEB-DL AAC2.0 H.265 (Multi-Subs)")
    u["S07_colon_prefix_magic_repo_man"] = {"passed": sc_mrm == 100.0, "score": sc_mrm, "term": t_mrm}

    m_alias = nyaasi.AniListTitleMatcher(cache, custom_aliases=("BrandNewShorthandX",))
    sc_al, t_al = m_alias.match_details("[SubsPlease] BrandNewShorthandX - 01 (1080p) [ABCDEF12].mkv")
    u["S07_custom_alias_override"] = {"passed": sc_al == 100.0, "score": sc_al, "term": t_al}

    sc_jj1, _ = matcher.match_details("[Erai-raws] JoJo no Kimyou na Bouken: Steel Ball Run - 12 [1080p NF WEB-DL AVC AAC][MultiSub][26992A95]")
    sc_jj2, _ = matcher.match_details("[ToonsHub] JoJos Bizarre Adventure S06E12 1080p NF WEB-DL MULTi AAC2.0 H.264 (JoJo no Kimyou na Bouken: Steel Ball Run, Multi-Audio, Multi-Subs)")
    sc_tr4, _ = matcher.match_details("[ToonsHub] Tokyo Revengers S04E10 1080p UNCENSORED DSNP WEB-DL MULTi AAC2.0 H.264 (Multi-Audio, Multi-Subs)")
    u["S07_multi_season_franchise_guard"] = {
        "passed": sc_jj1 < 90.0 and sc_jj2 < 90.0 and sc_tr4 < 90.0,
        "jojo_erai": sc_jj1, "jojo_toonshub": sc_jj2, "tokyo_revengers_s04": sc_tr4,
    }

    sc_ap, _ = matcher.match_details("[ToonsHub] The Apothecary Diaries S03E10 1080p CR WEB-DL AAC2.0 H.264 (Kusuriya no Hitorigoto, Multi-Subs)")
    sc_cote, _ = matcher.match_details("[ToonsHub] Classroom of the Elite S04E04 1080p CR WEB-DL MULTi DDP2.0 H.264 (Youkoso Jitsuryoku Shijou Shugi no Kyoushitsu e, Multi-Audio, Multi-Subs)")
    u["S07_current_multi_season_preserved"] = {"passed": sc_ap == 100.0 and sc_cote == 100.0, "apothecary": sc_ap, "cote": sc_cote}

    sc_ranma, _ = matcher.match_details("[Erai-raws] Ranma 1/2 (2024) 3rd Season - 10 [1080p NF WEB-DL AVC AAC][MultiSub][EA776D26]")
    sc_sao_ok, _ = matcher.match_details("[SubsPlease] SAO - 01 (1080p) [ABCDEF12].mkv")
    sc_sao_no, _ = matcher.match_details("[SubsPlease] Tales of Sao Paulo - 01 (1080p) [ABCDEF12].mkv")
    sc_mao_no, _ = matcher.match_details("[SubsPlease] Mao Zedong Documentary - 01 (1080p) [ABCDEF12].mkv")
    sc_crc_no, _ = matcher.match_details("[Unknown] Random Unrelated Show - 02 [1080p H.265 AAC2.0][26E92830].mkv")
    u["S08_short_numeric_crc_collision_guard"] = {
        "passed": (sc_ranma == 0.0 and "2" not in matcher._latin_short and sc_sao_ok == 100.0
                   and sc_sao_no == 0.0 and sc_mao_no == 0.0 and sc_crc_no == 0.0),
        "ranma": sc_ranma, "sao_ok": sc_sao_ok, "sao_no": sc_sao_no, "mao_no": sc_mao_no, "crc_no": sc_crc_no,
    }

    m_block = nyaasi.AniListTitleMatcher(cache, blocklist=("Magical Explorer",))
    sc_blk, _ = m_block.match_details("[SubsPlease] Magical Explorer - 10 (1080p) [ABCDEF12].mkv")
    u["S08_blocklist_override"] = {"passed": sc_blk == 0.0, "score": sc_blk}

    # Edge Case 3C (discovered in Phase 1 Stress Sniffing): Single-word Latin titles ('Another')
    sc_an_ok, _ = matcher.match_details("[SubsPlease] Another - 01 (1080p) [ABCDEF12].mkv")
    sc_an_fp, _ = matcher.match_details("[Judas] Unrelated Cooking Adventure in Another World - S01E01 [1080p].mkv")
    sc_shinja, term_shinja = matcher.match_details("[Judas] Shinja Zero no Megami-sama to Hajimeru Isekai Kouryaku (Full Clearing Another World under a Goddess with Zero Believers) - S01E04 [1080p].mkv")
    u["S08_single_word_another_collision_guard"] = {
        "passed": (sc_an_ok == 100.0 and sc_an_fp == 0.0 and sc_shinja == 100.0 and "205896" in term_shinja),
        "another_exact": sc_an_ok, "another_unrelated_fp": sc_an_fp, "shinja_term": term_shinja,
    }

    m_uni = nyaasi.AniListTitleMatcher([
        "Hyouken no Majutsushi ga Sekai wo Suberu II",
        "Dan Da Dan",
        "Tōkyō Ghoul",
    ])
    sc_u1, _ = m_uni.match_details("[Erai-raws] Hyouken no Majutsushi ga Sekai o Suberu II - 09 [1080p CR WEB-DL AVC AAC][678DDCE5]")
    sc_u2, _ = m_uni.match_details("[SubsPlease] DanDaDan - 05 (1080p) [1234ABCD].mkv")
    sc_u3, _ = m_uni.match_details("[Judas] Tokyo Ghoul - 01 [1080p][HEVC x265 10bit].mkv")
    u["S09_romaji_diacritic_compact_unicode"] = {
        "passed": sc_u1 == 100.0 and sc_u2 == 100.0 and sc_u3 == 100.0,
        "wo_vs_o": sc_u1, "dandadan_compact": sc_u2, "diacritic_macron": sc_u3,
    }
    report["edge_case_unit_tests"] = u

    # 3. S10 Concurrency Load Stress (8 threads x 1,000 torrents) + S11 Adversarial Input Resilience
    stress_names = [item["name"] for item in gt] * 6  # 1,020 torrents
    fresh_matcher = nyaasi.AniListTitleMatcher(cache)
    t_conc = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        res_cold = list(ex.map(fresh_matcher.match_score, stress_names))
    cold_ms = round((time.time() - t_conc) * 1000, 1)
    t_warm = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        res_warm = list(ex.map(fresh_matcher.match_score, stress_names))
    warm_ms = round((time.time() - t_warm) * 1000, 1)

    # S11: Malformed dates, shell metacharacters, 500-char title, empty cache
    q_bad, min_bad, max_bad = nyaasi.parse_search_filters("subsplease -f 99-99-2026 -t notadate")
    q_rev, min_rev, max_rev = nyaasi.parse_search_filters("subsplease -t 2026-12-06 06:00 -f 2026-12-05 18:00")
    long_title = "[Group] " + ("VeryLongUnrelatedTitleWord " * 20) + "- 01 [1080p].mkv"
    sc_long = matcher.match_score(long_title)
    sc_meta = matcher.match_score("; | & $ () [] {} ' \" \\ <script>alert(1)</script>")
    empty_m = nyaasi.AniListTitleMatcher({})
    sc_empty = empty_m.match_score("[SubsPlease] Magical Explorer - 10 (1080p).mkv")

    adv_ok = (
        res_cold == res_warm
        and len(res_cold) == len(stress_names)
        and min_rev is not None and max_rev is not None and min_rev < max_rev
        and sc_long == 0.0 and sc_meta == 0.0 and (not empty_m) and sc_empty == 0.0
    )
    report["adversarial_and_concurrency"] = {
        "S10_threads": 8, "S10_torrents": len(stress_names),
        "S10_cold_ms": cold_ms, "S10_warm_ms": warm_ms,
        "S10_deterministic_equal": res_cold == res_warm,
        "S11_invalid_date_safe": (min_bad is None and max_bad is None),
        "S11_reversed_iso_subday_ok": (min_rev is not None and max_rev is not None and min_rev < max_rev),
        "S11_500char_and_metachar_safe": (sc_long == 0.0 and sc_meta == 0.0),
        "S11_empty_cache_safe": (not empty_m and sc_empty == 0.0),
        "passed": adv_ok,
    }

    # 4. S01-S06 Live Complex Searches through real Windows qBittorrent nova2.py
    live_ok = True
    if nova2_path and os.path.isfile(nova2_path) and engines_dir and os.path.isdir(engines_dir):
        live_queries = [
            ("S01_7day_no_al", "erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 30-11-2026"),
            ("S01_7day_with_al", "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 30-11-2026"),
            ("S02_batch_no_al", "erai-raws | subsplease | toonshub | varyg 1080p batch -f 06-12-2026 -t 01-11-2026"),
            ("S02_batch_with_al", "erai-raws | subsplease | toonshub | varyg 1080p -al batch -f 06-12-2026 -t 01-11-2026"),
            ("S03_subday_iso_reversed_al", "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -t 2026-12-06 06:00 -f 2026-12-05 18:00"),
            ("S04_today_no_al", "-f 06-12-2026"),
            ("S04_bare_al_default", "-al -f 06-12-2026"),
            ("S05_deep_30d_bisect_al", "subsplease 1080p -al -f 05-11-2026 -t 01-11-2026"),
            ("S06_judas_ember_asw_no_al", "judas | ember | asw 1080p -f 06-12-2026 -t 01-11-2026"),
            ("S06_judas_ember_asw_with_al", "judas | ember | asw 1080p -al -f 06-12-2026 -t 01-11-2026"),
            ("I14_dec6_7_with_al", "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 07-12-2026 -t 06-12-2026"),
            ("I14_dec5_6_with_al", "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 05-12-2026"),
            ("I14_dec5_6_no_al", "erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 05-12-2026"),
        ]
        by_key = {}
        for idx_q, (key, q) in enumerate(live_queries):
            if idx_q > 0:
                time.sleep(2.0)
            res = run_nova2_query(nova2_path, engines_dir, q)
            if "Too Many Requests" in (res.get("stderr") or ""):
                time.sleep(10.0)
                res = run_nova2_query(nova2_path, engines_dir, q)
            res["key"] = key
            report["live_stress_searches"].append({
                "key": key, "query": q, "returncode": res["returncode"],
                "elapsed_sec": res["elapsed_sec"], "count": res["count"],
                "stderr": res["stderr"],
            })
            by_key[key] = res
            if res["returncode"] != 0:
                live_ok = False

        # Full-corpus anomaly sniffer on every no_al vs with_al pair
        pairs = [
            ("S01_7day", "S01_7day_no_al", "S01_7day_with_al"),
            ("S02_batch", "S02_batch_no_al", "S02_batch_with_al"),
            ("S04_today", "S04_today_no_al", "S04_bare_al_default"),
            ("S06_judas_ember_asw", "S06_judas_ember_asw_no_al", "S06_judas_ember_asw_with_al"),
            ("I14_dec5_6", "I14_dec5_6_no_al", "I14_dec5_6_with_al"),
        ]
        for pname, k_off, k_on in pairs:
            s_off = {strip_display_prefix(n) for n in by_key[k_off]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")}
            s_on = {strip_display_prefix(n) for n in by_key[k_on]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")}
            advisory_rows = [n for n in by_key[k_on]["names"] if n.startswith("!!! [NYAASI ") or n.startswith("!!! [ACTION REQUIRED")]
            subset_ok = s_on.issubset(s_off) if s_off else True
            # Annotate every matched item with its exact trigger term
            matched_details = []
            for nm in sorted(s_on):
                sc, term = matcher.match_details(nm)
                matched_details.append({"name": nm, "score": round(sc, 1), "via": term})
            # Sniff skipped items for any near-misses (65%..89.9% fuzzy score)
            near_misses = []
            skipped_list = sorted(s_off - s_on)
            for nm in skipped_list:
                sc, term = matcher.match_details(nm)
                if sc >= 65.0:
                    near_misses.append({"name": nm, "score": round(sc, 1), "closest": term})
            # Deep Token-Overlap False-Negative Hunter (>=2 shared >=5-char non-generic tokens with any AniList title)
            _stop = {"season", "world", "story", "magic", "magic", "multi", "audio", "subs", "webrip", "bluray",
                     "another", "strongest", "knight", "kingdom", "chronicle", "academy", "school", "adventure",
                     "reincarnated", "fantasy", "monster", "dragon", "princess", "queen", "blade", "sword",
                     "shadow", "saint", "witch", "demon", "angel", "ghost", "hunter", "slayer", "chronicles",
                     "second", "third", "fourth", "final", "movie", "special", "uncensored", "english"}
            if not hasattr(matcher, "_token_index_built"):
                tok_idx = {}
                for ent in cache.get("anime", []):
                    for fld in ("romaji", "english"):
                        val = ent.get(fld) or ""
                        toks = {t for t in nyaasi._normalize_title_text(val).split() if len(t) >= 5 and t not in _stop}
                        for tk in toks:
                            tok_idx.setdefault(tk, []).append((ent.get("id"), ent.get("status"), val, toks))
                matcher._token_index = tok_idx
                matcher._token_index_built = True

            token_overlap_suspects = []
            for nm in skipped_list:
                head_norm, _, _, _ = nyaasi._extract_torrent_surfaces(nm)
                htoks = {t for t in head_norm.split() if len(t) >= 5 and t not in _stop}
                if len(htoks) < 2:
                    continue
                cand_hits = {}
                for tk in htoks:
                    for eid, est, eval_t, etoks in matcher._token_index.get(tk, ()):
                        shared = htoks & etoks
                        if len(shared) >= 2 and (eid, eval_t) not in cand_hits:
                            cand_hits[(eid, eval_t)] = (est, sorted(shared))
                if cand_hits:
                    best_k, (best_st, best_sh) = max(cand_hits.items(), key=lambda x: len(x[1][1]))
                    token_overlap_suspects.append({
                        "torrent": nm, "anilist_id": best_k[0], "status": best_st,
                        "anilist_title": best_k[1], "shared_tokens": best_sh,
                    })

            report["live_pair_audits"][pname] = {
                "no_al_count": len(s_off),
                "with_al_count": len(s_on),
                "skipped_count": len(skipped_list),
                "strict_subset": subset_ok,
                "advisory_rows": advisory_rows,
                "matched_items": matched_details,
                "near_misses_65_to_89": near_misses,
                "token_overlap_suspects": token_overlap_suspects[:30],
                "sample_skipped_first_40": skipped_list[:40],
            }
            if not subset_ok:
                live_ok = False

        # Check specific high-signal assertions on S01_7day
        s01_on = set(by_key["S01_7day_with_al"]["names"])
        ranma_leaks = [n for n in s01_on if "ranma" in n.lower()]
        jojo_leaks = [n for n in s01_on if "steel ball run" in n.lower()]
        magic_bili = [n for n in s01_on if "magic repo man s01e10 1080p bili" in n.lower()]
        report["live_stress_assertions"] = {
            "S01_ranma_leaks": ranma_leaks,
            "S01_jojo_steel_ball_run_leaks": jojo_leaks,
            "S01_magic_repo_man_bili_recovered": len(magic_bili) > 0,
            "S03_subday_count": by_key["S03_subday_iso_reversed_al"]["count"],
            "S04_bare_al_count": by_key["S04_bare_al_default"]["count"],
            "S05_deep_30d_bisect_count": by_key["S05_deep_30d_bisect_al"]["count"],
        }
        if ranma_leaks or jojo_leaks or not magic_bili:
            live_ok = False

    # 5. A01-A07 Fail-Fast qBittorrent UI Alarm System Tests (all 7 triggers verified)
    alarm_tests = {}
    orig_pp = getattr(nyaasi, "prettyPrinter", None)
    orig_ret = getattr(nyaasi, "retrieve_url", None)
    orig_load = nyaasi._load_anilist_titles_for_search
    eng = nyaasi.nyaasi()

    def _run_with_mocks(query_str, mock_ret=None, mock_load=None):
        emitted = []
        fetch_calls = []
        nyaasi.prettyPrinter = lambda item: emitted.append(dict(item))
        if mock_ret is not None:
            def _wrapped_ret(u_arg):
                fetch_calls.append(u_arg)
                return mock_ret(u_arg)
            nyaasi.retrieve_url = _wrapped_ret
        else:
            def _wrapped_ret(u_arg):
                fetch_calls.append(u_arg)
                return orig_ret(u_arg)
            nyaasi.retrieve_url = _wrapped_ret
        if mock_load is not None:
            nyaasi._load_anilist_titles_for_search = mock_load
        try:
            eng.search(query_str)
        finally:
            nyaasi.prettyPrinter = orig_pp
            nyaasi.retrieve_url = orig_ret
            nyaasi._load_anilist_titles_for_search = orig_load
        return emitted, fetch_calls

    # A01: Missing AniList auth/cache -> 0 network fetches + big alarm
    def _mock_missing_al():
        nyaasi._LAST_ANILIST_LOAD_STATUS.update({"state": "missing_auth_or_cache", "message": "No auth"})
        return {}
    em1, fc1 = _run_with_mocks("subsplease 1080p -al", mock_ret=lambda u: "", mock_load=_mock_missing_al)
    alarm_tests["A01_anilist_auth_or_cache_missing"] = {
        "passed": len(fc1) == 0 and any("ANILIST_AUTH_OR_CACHE_MISSING" in r["name"] for r in em1) and any("ACTION REQUIRED" in r["name"] for r in em1),
        "fetch_calls": len(fc1), "emitted_names": [r["name"] for r in em1],
    }

    # A02: AniList API outage with no cache -> 0 network fetches + big alarm
    def _mock_api_err():
        nyaasi._LAST_ANILIST_LOAD_STATUS.update({"state": "api_error", "message": "HTTP 429 Too Many Requests"})
        return {}
    em2, fc2 = _run_with_mocks("subsplease 1080p -al", mock_ret=lambda u: "", mock_load=_mock_api_err)
    alarm_tests["A02_anilist_api_outage_or_ratelimit"] = {
        "passed": len(fc2) == 0 and any("ANILIST_API_OUTAGE_OR_RATELIMIT" in r["name"] for r in em2),
        "fetch_calls": len(fc2), "emitted_names": [r["name"] for r in em2],
    }

    # A03: Nyaa.si HTTP 429 / outage -> halts fetching + big alarm
    def _mock_nyaa_429(u_arg):
        raise RuntimeError("HTTP Error 429: Too Many Requests")
    em3, fc3 = _run_with_mocks("subsplease 1080p", mock_ret=_mock_nyaa_429)
    alarm_tests["A03_nyaa_outage_or_ratelimit"] = {
        "passed": any("NYAA_OUTAGE_OR_RATELIMIT" in r["name"] for r in em3) and any("ACTION REQUIRED" in r["name"] for r in em3),
        "fetch_calls": len(fc3), "emitted_names": [r["name"] for r in em3],
    }

    # A04: Nyaa.si HTML schema redesign & Cloudflare challenge -> halts immediately + big alarm
    fake_redesign = "<html><body><div class='new-redesign'>" + ("x" * 2000) + "</div></body></html>"
    em4a, fc4a = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: fake_redesign)
    fake_cf = "<html><head><title>Just a moment...</title></head><body>Cloudflare cf-browser-verification</body></html>"
    em4b, fc4b = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: fake_cf)
    alarm_tests["A04_nyaa_html_schema_and_cloudflare"] = {
        "passed": any("NYAA_HTML_SCHEMA_CHANGED" in r["name"] for r in em4a) and any("NYAA_OUTAGE_OR_RATELIMIT" in r["name"] for r in em4b),
        "redesign_names": [r["name"] for r in em4a], "cf_names": [r["name"] for r in em4b],
    }

    # A05: Malformed date filter (-f 99-99-2026) -> 0 network fetches + big alarm
    em5, fc5 = _run_with_mocks("subsplease 1080p -f 99-99-2026", mock_ret=lambda u: "")
    alarm_tests["A05_invalid_date_filter"] = {
        "passed": len(fc5) == 0 and any("INVALID_DATE_FILTER" in r["name"] for r in em5) and any("99-99-2026" in r["name"] for r in em5),
        "fetch_calls": len(fc5), "emitted_names": [r["name"] for r in em5],
    }

    # A06: Un-added franchise season advisory (Cyberpunk Edgerunners Season 2)
    blk_s, blk_t = matcher.detect_season_blocked_franchise("[Judas] Cyberpunk Edgerunners (Season 2) [1080p][HEVC x265 10bit] (Batch)")
    alarm_tests["A06_unadded_new_season_advisory"] = {
        "passed": (blk_s == 2 and "cyberpunk" in blk_t),
        "detected_season": blk_s, "detected_franchise": blk_t,
    }

    # A07: Unexpected runtime exception top-level fail-safe -> emits alarm, never crashes uncaught
    orig_impl = eng._search_impl
    def _boom(w, cat="all"):
        raise ZeroDivisionError("synthetic_crash_test")
    eng._search_impl = _boom
    try:
        em7, _ = _run_with_mocks("subsplease 1080p")
    finally:
        eng._search_impl = orig_impl
    alarm_tests["A07_unexpected_runtime_exception"] = {
        "passed": any("UNEXPECTED_RUNTIME_EXCEPTION" in r["name"] for r in em7) and any("ZeroDivisionError" in r["name"] for r in em7),
        "emitted_names": [r["name"] for r in em7],
    }

    report["alarm_system_tests"] = alarm_tests
    all_alarms_ok = all(v["passed"] for v in alarm_tests.values())

    all_unit_ok = all(v["passed"] for v in u.values())
    # 6. Issue #15 Discrete Verification: Sequential [1]..[N] Result Numbering (N01-N03)
    n_tests = {}
    orig_show_idx = nyaasi.SHOW_RESULT_INDEX
    try:
        live_num_ok = True
        live_num_details = {}
        if nova2_path and os.path.isfile(nova2_path):
            for lkey in ("I14_dec6_7_with_al", "I14_dec5_6_with_al", "I14_dec5_6_no_al"):
                if lkey in by_key:
                    raw_names = [n for n in by_key[lkey]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")]
                    if lkey.endswith("_no_al") and getattr(nyaasi, "AUTO_SELECT_MATCHED", False):
                        badge = str(getattr(nyaasi, "AUTO_SELECT_BADGE", "🌟")).strip()
                        pin_top = bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False))
                        target_names = [n for n in raw_names if is_auto_selected_row(n, badge, pin_top)]
                    else:
                        target_names = raw_names
                    idxs = [extract_seq_index(n) for n in target_names]
                    expected_seq = list(range(1, len(target_names) + 1))
                    seq_ok = (len(target_names) > 0 and idxs == expected_seq)
                    live_num_details[lkey] = {
                        "count": len(raw_names),
                        "first": raw_names[0][:60] if raw_names else "",
                        "last": raw_names[-1][:60] if raw_names else "",
                        "monotonic_1_to_N": seq_ok,
                    }
                    if not seq_ok:
                        live_num_ok = False
        n_tests["N01_live_nova2_monotonic_1_to_N"] = {"passed": live_num_ok, "details": live_num_details}

        # N02: Default USER SETTING check
        n_tests["N02_user_setting_default_true"] = {
            "passed": hasattr(nyaasi, "SHOW_RESULT_INDEX") and bool(orig_show_idx) is True,
            "default": orig_show_idx,
        }

        # N03: Toggle SHOW_RESULT_INDEX=False emits unnumbered names while True emits [1], [2]
        sample_html = (
            '<table><tbody>'
            '<tr class="default"><td></td><td><a href="/view/1" title="[SubsPlease] Hotel Inhumans S2 - 10 (1080p).mkv">t1</a></td>'
            '<td><a href="magnet:?xt=urn:btih:111">m</a></td><td>1.2 GiB</td><td data-timestamp="1796578740">d</td><td>100</td><td>5</td></tr>'
            '<tr class="default"><td></td><td><a href="/view/2" title="[SubsPlease] Tempal - Item no Chikara - 11 (1080p).mkv">t2</a></td>'
            '<td><a href="magnet:?xt=urn:btih:222">m</a></td><td>1.2 GiB</td><td data-timestamp="1796578700">d</td><td>100</td><td>5</td></tr>'
            '</tbody></table>'
        )
        orig_auto_sel = nyaasi.AUTO_SELECT_MATCHED
        nyaasi.AUTO_SELECT_MATCHED = False
        try:
            nyaasi.SHOW_RESULT_INDEX = True
            em_on, _ = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: sample_html if "&p=1" in u else "<table><tbody></tbody></table>")
            nyaasi.SHOW_RESULT_INDEX = False
            em_off, _ = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: sample_html if "&p=1" in u else "<table><tbody></tbody></table>")
        finally:
            nyaasi.AUTO_SELECT_MATCHED = orig_auto_sel
        n_tests["N03_toggle_on_vs_off_unit"] = {
            "passed": (
                len(em_on) == 2 and extract_seq_index(em_on[0]["name"]) == 1 and extract_seq_index(em_on[1]["name"]) == 2
                and len(em_off) == 2 and extract_seq_index(em_off[0]["name"]) is None and extract_seq_index(em_off[1]["name"]) is None
            ),
            "on_names": [r["name"] for r in em_on],
            "off_names": [r["name"] for r in em_off],
        }
    finally:
        nyaasi.SHOW_RESULT_INDEX = orig_show_idx

    all_num_ok = all(v["passed"] for v in n_tests.values())
    report["numbering_feature_tests"] = {"passed": all_num_ok, "cases": n_tests}

    # 7. Issue #16 Discrete Verification: Post-Search Auto-Selection of AniList-Matched Torrents (AS01-AS04)
    as_tests = {}
    orig_auto = nyaasi.AUTO_SELECT_MATCHED
    orig_idx = nyaasi.SHOW_RESULT_INDEX
    badge = str(getattr(nyaasi, "AUTO_SELECT_BADGE", "[★]")).strip()
    try:
        as_tests["AS01_user_settings_exist_and_default_true"] = {
            "passed": hasattr(nyaasi, "AUTO_SELECT_MATCHED") and bool(orig_auto) is True and bool(badge),
            "AUTO_SELECT_MATCHED": orig_auto,
            "AUTO_SELECT_BADGE": badge,
        }

        live_as_ok = True
        as_live_info = {}
        if nova2_path and os.path.isfile(nova2_path) and "I14_dec5_6_no_al" in by_key and "I14_dec5_6_with_al" in by_key:
            raw_no_al = [n for n in by_key["I14_dec5_6_no_al"]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")]
            raw_with_al = [n for n in by_key["I14_dec5_6_with_al"]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")]
            pin_top = bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False))
            auto_sel_rows = [n for n in raw_no_al if is_auto_selected_row(n, badge, pin_top)]
            unbadged_rows = [n for n in raw_no_al if not is_auto_selected_row(n, badge, pin_top)]
            set_auto = {strip_display_prefix(n) for n in auto_sel_rows}
            set_al = {strip_display_prefix(n) for n in raw_with_al}
            idxs_auto = [extract_seq_index(n) for n in auto_sel_rows]
            parity_ok = (len(auto_sel_rows) == len(raw_with_al) and set_auto == set_al and idxs_auto == list(range(1, len(auto_sel_rows) + 1)) and len(unbadged_rows) > 0)
            as_live_info = {
                "total_unfiltered": len(raw_no_al),
                "auto_selected_count": len(auto_sel_rows),
                "with_al_count": len(raw_with_al),
                "unbadged_non_match_count": len(unbadged_rows),
                "exact_1_to_1_set_parity": set_auto == set_al,
                "monotonic_1_to_N": idxs_auto == list(range(1, len(auto_sel_rows) + 1)),
                "sample_auto_selected": auto_sel_rows[:3],
                "sample_unbadged": unbadged_rows[:2],
            }
            live_as_ok = parity_ok
        as_tests["AS02_live_nova2_post_search_auto_select_parity"] = {"passed": live_as_ok, "details": as_live_info}

        mix_html = (
            '<table><tbody>'
            '<tr class="default"><td></td><td><a href="/view/10" title="[SubsPlease] Hotel Inhumans S2 - 10 (1080p).mkv">t1</a></td>'
            '<td><a href="magnet:?xt=urn:btih:aaa">m</a></td><td>1.2 GiB</td><td data-timestamp="1796578740">d</td><td>100</td><td>5</td></tr>'
            '<tr class="default"><td></td><td><a href="/view/11" title="[SubsPlease] Detective Conan - 1222 (1080p).mkv">t2</a></td>'
            '<td><a href="magnet:?xt=urn:btih:bbb">m</a></td><td>1.2 GiB</td><td data-timestamp="1796578700">d</td><td>100</td><td>5</td></tr>'
            '</tbody></table>'
        )
        nyaasi.AUTO_SELECT_MATCHED = True
        nyaasi.SHOW_RESULT_INDEX = True
        em_as_on, _ = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: mix_html if "&p=1" in u else "<table><tbody></tbody></table>", mock_load=lambda: cache)
        nyaasi.AUTO_SELECT_MATCHED = True
        nyaasi.SHOW_RESULT_INDEX = False
        em_as_noidx, _ = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: mix_html if "&p=1" in u else "<table><tbody></tbody></table>", mock_load=lambda: cache)
        as_tests["AS03_unit_mixed_matched_and_unmatched_toggles"] = {
            "passed": (
                len(em_as_on) == 2
                and is_auto_selected_row(em_as_on[0]["name"], badge, bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False)))
                and extract_seq_index(em_as_on[0]["name"]) == 1
                and not is_auto_selected_row(em_as_on[1]["name"], badge, bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False)))
                and len(em_as_noidx) == 2
                and is_auto_selected_row(em_as_noidx[0]["name"], badge, bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False)))
                and em_as_noidx[0]["name"].endswith(badge + " [SubsPlease] Hotel Inhumans S2 - 10 (1080p).mkv")
                and not is_auto_selected_row(em_as_noidx[1]["name"], badge, bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False)))
            ),
            "auto_on_idx_on": [r["name"] for r in em_as_on],
            "auto_on_idx_off": [r["name"] for r in em_as_noidx],
        }

        nyaasi.AUTO_SELECT_MATCHED = True
        nyaasi.SHOW_RESULT_INDEX = True
        em_fb, _ = _run_with_mocks("subsplease 1080p", mock_ret=lambda u: mix_html if "&p=1" in u else "<table><tbody></tbody></table>", mock_load=lambda: {})
        as_tests["AS04_graceful_fallback_empty_cache_unfiltered"] = {
            "passed": (len(em_fb) == 2 and not any("NYAASI ALARM" in r["name"] for r in em_fb) and extract_seq_index(em_fb[0]["name"]) == 1),
            "emitted": [r["name"] for r in em_fb],
        }
    finally:
        nyaasi.AUTO_SELECT_MATCHED = orig_auto
        nyaasi.SHOW_RESULT_INDEX = orig_idx

    all_as_ok = all(v["passed"] for v in as_tests.values())
    report["auto_select_feature_tests"] = {"passed": all_as_ok, "cases": as_tests}

    # 8. Issue #19 (Windows Explorer Natural Sort Order) & Issue #20 (Bracketless Star + Bold Index)
    v38_tests = {}
    # NS01: Verify natural sort helper matches Windows Explorer order (ep 2 < ep 10, [Erai-raws] < [SubsPlease] < [ToonsHub] < Blue Box)
    sample_unsorted = [
        "Overgeared S01E11",
        "[ToonsHub] Blue Box S02E09",
        "[Erai-raws] Show - 10",
        "[Erai-raws] Show - 2",
        "[SubsPlease] Dark Summoner - 10",
        "Blue Box S02E09",
    ]
    sorted_nat = nyaasi._windows_natural_sort(sample_unsorted, key_fn=lambda x: x)
    v38_tests["NS01_natural_sort_order_unit"] = {
        "passed": (
            sorted_nat.index("[Erai-raws] Show - 2") < sorted_nat.index("[Erai-raws] Show - 10")
            and sorted_nat.index("[Erai-raws] Show - 10") < sorted_nat.index("[SubsPlease] Dark Summoner - 10")
            and sorted_nat.index("[SubsPlease] Dark Summoner - 10") < sorted_nat.index("[ToonsHub] Blue Box S02E09")
            and sorted_nat.index("[ToonsHub] Blue Box S02E09") < sorted_nat.index("Blue Box S02E09")
            and sorted_nat.index("Blue Box S02E09") < sorted_nat.index("Overgeared S01E11")
        ),
        "win32_strcmp_active": nyaasi._WIN_STRCMP_LOGICAL is not None,
        "sorted_sample": sorted_nat,
    }

    # NS02: Live Windows nova2.py auto-selected entries are in exact Windows Explorer Natural Sort Order!
    ns_live_ok = True
    ns_live_info = {}
    if nova2_path and os.path.isfile(nova2_path) and "I14_dec5_6_no_al" in by_key:
        raw_no_al = [n for n in by_key["I14_dec5_6_no_al"]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")]
        auto_rows = [n for n in raw_no_al if is_auto_selected_row(n, badge, bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False)))]
        stripped_auto = [strip_display_prefix(n) for n in auto_rows]
        expected_nat = nyaasi._windows_natural_sort(stripped_auto, key_fn=lambda x: x)
        ns_live_ok = (len(stripped_auto) > 0 and stripped_auto == expected_nat)
        ns_live_info = {
            "count": len(stripped_auto),
            "exact_natural_order": ns_live_ok,
            "first_3": auto_rows[:3],
            "last_2": auto_rows[-2:],
        }
    v38_tests["NS02_live_nova2_natural_sort_order"] = {"passed": ns_live_ok, "details": ns_live_info}

    # BV01: Bracketless star badge & bold Unicode digit formatting
    v38_tests["BV01_bracketless_star_and_bold_digits"] = {
        "passed": (
            "[" not in badge and "]" not in badge
            and bool(getattr(nyaasi, "BOLD_RESULT_INDEX", False)) is True
            and nyaasi._format_seq_number(1, 37, True) == "𝟎𝟏"
            and nyaasi._format_seq_number(37, 37, True) == "𝟑𝟕"
            and nyaasi._format_seq_number(1, 37, False) == "1"
        ),
        "badge": badge,
        "bold_1_of_37": nyaasi._format_seq_number(1, 37, True),
        "bold_37_of_37": nyaasi._format_seq_number(37, 37, True),
    }

    all_v38_ok = all(v["passed"] for v in v38_tests.values())
    report["v38_natural_sort_and_visual_tests"] = {"passed": all_v38_ok, "cases": v38_tests}

    # 9. Issue #21 (v3.9): Explicit Top-Pinning Under Windows CompareStringEx / Qt QCollator
    v39_tests = {}
    win_compare_ex = None
    if os.name == "nt":
        try:
            import ctypes as _ct
            _k32 = _ct.windll.kernel32
            _k32.CompareStringEx.argtypes = [
                _ct.c_wchar_p, _ct.c_uint32,
                _ct.c_wchar_p, _ct.c_int,
                _ct.c_wchar_p, _ct.c_int,
                _ct.c_void_p, _ct.c_void_p, _ct.c_ssize_t,
            ]
            _k32.CompareStringEx.restype = _ct.c_int
            def _win_cmp_ex(a, b):
                # NORM_IGNORECASE=0x1, SORT_DIGITSASNUMBERS=0x8 (exact Qt 6 QCollator Windows flags)
                r = _k32.CompareStringEx("en-US", 0x00000001 | 0x00000008, str(a), -1, str(b), -1, None, None, 0)
                return r - 2  # CSTR_LESS_THAN=1 -> -1, EQUAL=2 -> 0, GREATER=3 -> +1
            win_compare_ex = _win_cmp_ex
        except Exception:
            win_compare_ex = None

    from functools import cmp_to_key as _cmp_to_key
    def _qbt_name_sort(items):
        if win_compare_ex is not None:
            return sorted(items, key=_cmp_to_key(win_compare_ex))
        return sorted(items)

    alarm_row = "!!! [NYAASI ALARM - TEST] Critical Alert"
    sel_1 = nyaasi._format_auto_selected_name("[Erai-raws] Ao no Hako Season 2 - 09", nyaasi._format_seq_number(1, 37, True))
    sel_2 = nyaasi._format_auto_selected_name("[SubsPlease] Dark Summoner - 10", nyaasi._format_seq_number(2, 37, True))
    sel_37 = nyaasi._format_auto_selected_name("Overgeared S01E11", nyaasi._format_seq_number(37, 37, True))
    unm_1 = "[Erai-raws] Ao Ashi Season 2 - 10"
    unm_2 = "001 Numeric Title"
    unm_3 = "Uncles Obsession with Cute Things S01E10"
    mixed_sample = [unm_3, sel_37, unm_1, sel_2, unm_2, alarm_row, sel_1]
    sorted_qbt = _qbt_name_sort(mixed_sample)
    v39_tests["TOP01_win32_collation_pin_above_all_unmatched"] = {
        "passed": (
            bool(getattr(nyaasi, "PIN_SELECTED_TO_TOP", False)) is True
            and sorted_qbt[0] == alarm_row
            and sorted_qbt[1] == sel_1
            and sorted_qbt[2] == sel_2
            and sorted_qbt[3] == sel_37
            and set(sorted_qbt[4:]) == {unm_1, unm_2, unm_3}
        ),
        "win32_compare_string_ex_active": win_compare_ex is not None,
        "sorted_order": sorted_qbt,
    }

    top_live_ok = True
    top_live_info = {}
    if nova2_path and os.path.isfile(nova2_path) and "I14_dec5_6_no_al" in by_key:
        raw_no_al = [n for n in by_key["I14_dec5_6_no_al"]["names"] if not n.startswith("!!! [NYAASI ") and not n.startswith("!!! [ACTION REQUIRED")]
        qbt_sorted_live = _qbt_name_sort(raw_no_al)
        n_sel = sum(1 for n in qbt_sorted_live if is_auto_selected_row(n, badge, True))
        top_slice = qbt_sorted_live[:n_sel]
        bottom_slice = qbt_sorted_live[n_sel:]
        all_top_selected = (n_sel > 0 and all(is_auto_selected_row(n, badge, True) for n in top_slice))
        none_bottom_selected = all(not is_auto_selected_row(n, badge, True) for n in bottom_slice)
        top_idxs = [extract_seq_index(n) for n in top_slice]
        top_live_ok = bool(all_top_selected and none_bottom_selected and top_idxs == list(range(1, n_sel + 1)))
        top_live_info = {
            "total": len(qbt_sorted_live),
            "pinned_top_count": n_sel,
            "all_top_selected": all_top_selected,
            "none_bottom_selected": none_bottom_selected,
            "monotonic_1_to_N": top_idxs == list(range(1, n_sel + 1)),
            "top_3": top_slice[:3],
            "boundary_last_selected": top_slice[-1] if top_slice else "",
            "boundary_first_unmatched": bottom_slice[0] if bottom_slice else "",
        }
    v39_tests["TOP02_live_nova2_pin_top_and_natural_order"] = {"passed": top_live_ok, "details": top_live_info}

    all_v39_ok = all(v["passed"] for v in v39_tests.values())
    report["v39_pin_top_tests"] = {"passed": all_v39_ok, "cases": v39_tests}

    report["all_passed"] = bool(report["deterministic_replay"]["passed"] and all_unit_ok and adv_ok and live_ok and all_alarms_ok and all_num_ok and all_as_ok and all_v38_ok and all_v39_ok)

    with open(out_report, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(json.dumps({
        "plugin_version": report["plugin_version"],
        "deterministic_170": report["deterministic_replay"]["passed"],
        "unit_tests_passed": all_unit_ok,
        "concurrency_and_adversarial": report["adversarial_and_concurrency"],
        "live_stress_searches": report["live_stress_searches"],
        "live_stress_assertions": report.get("live_stress_assertions"),
        "all_passed": report["all_passed"],
    }, indent=2))

    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
