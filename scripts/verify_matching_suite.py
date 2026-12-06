#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Programmatic LBBDSA verification suite for nyaasi.py v3.2 on Windows qBittorrent."""

import io
import json
import os
import subprocess
import sys
import time


def run_nova2_query(nova2_path, engines_dir, query):
    """Run a real search through qBittorrent's native nova2.py engine."""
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
        timeout=120,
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
                    "name": parts[1].strip(),
                    "raw": line.strip(),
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
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    engines_dir = os.environ.get("QBT_ENGINES_DIR", "")
    nova2_path = os.environ.get("QBT_NOVA2_PATH", "")
    out_report = os.environ.get("LBBDSA_REPORT_PATH", os.path.join(repo_root, "lbbdsa_programmatic_report.json"))

    if engines_dir and os.path.isdir(engines_dir):
        sys.path.insert(0, engines_dir)
    else:
        sys.path.insert(0, repo_root)

    import nyaasi

    report = {
        "plugin_version": getattr(nyaasi, "_ANILIST_USER_AGENT", "unknown"),
        "python_version": sys.version,
        "platform": sys.platform,
        "engines_dir": engines_dir,
        "nova2_path": nova2_path,
        "deterministic_replay": {},
        "edge_case_unit_tests": {},
        "live_nova2_searches": [],
        "all_passed": False,
    }

    # 1. Deterministic 170-torrent replay (2026-12-05 + 2026-12-06)
    with open(os.path.join(repo_root, "test_data", "nyaasi_anilist_cache.json"), encoding="utf-8") as f:
        cache = json.load(f)
    with open(os.path.join(repo_root, "test_data", "logged_torrents_2026_12_05_06.json"), encoding="utf-8") as f:
        gt = json.load(f)

    t0 = time.time()
    matcher = nyaasi.AniListTitleMatcher(cache)
    build_ms = round((time.time() - t0) * 1000, 1)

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
                "day": item["day"],
                "name": item["name"],
                "expected": item["expected"],
                "actual": actual,
                "score": sc,
                "term": term,
            })
    replay_ms = round((time.time() - t1) * 1000, 1)

    report["deterministic_replay"] = {
        "total": len(gt),
        "matches": match_cnt,
        "skips": skip_cnt,
        "failures": failures,
        "passed": len(failures) == 0,
        "matcher_build_ms": build_ms,
        "replay_ms": replay_ms,
    }

    # 2. All 3 Edge-Case Defense Unit Tests
    unit_results = {}

    # Edge Case 1A: Colon-prefix extraction (Magic Repo Man BILI H.265)
    sc_mrm, term_mrm = matcher.match_details("[ToonsHub] Magic Repo Man S01E10 1080p BILI WEB-DL AAC2.0 H.265 (Multi-Subs)")
    unit_results["edge1_colon_prefix_magic_repo_man"] = {
        "passed": sc_mrm == 100.0,
        "score": sc_mrm,
        "term": term_mrm,
    }

    # Edge Case 1B: User-defined ANILIST_CUSTOM_ALIASES
    m_alias = nyaasi.AniListTitleMatcher(cache, custom_aliases=("BrandNewShorthandX",))
    sc_al, term_al = m_alias.match_details("[SubsPlease] BrandNewShorthandX - 01 (1080p) [ABCDEF12].mkv")
    unit_results["edge1_custom_alias_override"] = {
        "passed": sc_al == 100.0,
        "score": sc_al,
        "term": term_al,
    }

    # Edge Case 2A: Multi-season franchise guard (JoJo Steel Ball Run blocked against COMPLETED S1)
    sc_jj1, _ = matcher.match_details("[Erai-raws] JoJo no Kimyou na Bouken: Steel Ball Run - 12 [1080p NF WEB-DL AVC AAC][MultiSub][26992A95]")
    sc_jj2, _ = matcher.match_details("[ToonsHub] JoJos Bizarre Adventure S06E12 1080p NF WEB-DL MULTi AAC2.0 H.264 (JoJo no Kimyou na Bouken: Steel Ball Run, Multi-Audio, Multi-Subs)")
    unit_results["edge2_multi_season_franchise_guard_jojo"] = {
        "passed": sc_jj1 < 90.0 and sc_jj2 < 90.0,
        "erai_score": sc_jj1,
        "toonshub_score": sc_jj2,
    }

    # Edge Case 2B: Multi-season CURRENT shows STILL match (Apothecary Diaries S03 + Classroom of the Elite S04)
    sc_ap, _ = matcher.match_details("[ToonsHub] The Apothecary Diaries S03E10 1080p CR WEB-DL AAC2.0 H.264 (Kusuriya no Hitorigoto, Multi-Subs)")
    sc_cote, _ = matcher.match_details("[ToonsHub] Classroom of the Elite S04E04 1080p CR WEB-DL MULTi DDP2.0 H.264 (Youkoso Jitsuryoku Shijou Shugi no Kyoushitsu e, Multi-Audio, Multi-Subs)")
    unit_results["edge2_current_multi_season_preserved"] = {
        "passed": sc_ap == 100.0 and sc_cote == 100.0,
        "apothecary_score": sc_ap,
        "cote_score": sc_cote,
    }

    # Edge Case 3A: Dirty community synonym sanitizer ("2" in CØDE:BREAKER OVA cannot match Ranma 1/2)
    sc_ranma, _ = matcher.match_details("[Erai-raws] Ranma 1/2 (2024) 3rd Season - 10 [1080p NF WEB-DL AVC AAC][MultiSub][EA776D26]")
    sc_sao_exact, _ = matcher.match_details("[SubsPlease] SAO - 01 (1080p) [ABCDEF12].mkv")
    sc_sao_substr, _ = matcher.match_details("[SubsPlease] Tales of Sao Paulo - 01 (1080p) [ABCDEF12].mkv")
    unit_results["edge3_dirty_synonym_and_short_acronym_guard"] = {
        "passed": (sc_ranma == 0.0) and ("2" not in matcher._latin_short) and (sc_sao_exact == 100.0) and (sc_sao_substr == 0.0),
        "ranma_score": sc_ranma,
        "sao_exact_score": sc_sao_exact,
        "sao_substr_score": sc_sao_substr,
    }

    # Edge Case 3B: User-defined ANILIST_BLOCKLIST
    m_block = nyaasi.AniListTitleMatcher(cache, blocklist=("Magical Explorer",))
    sc_blk, _ = m_block.match_details("[SubsPlease] Magical Explorer - 10 (1080p) [ABCDEF12].mkv")
    unit_results["edge3_blocklist_override"] = {
        "passed": sc_blk == 0.0,
        "blocked_score": sc_blk,
    }

    # Romaji equivalence check (wo vs o)
    m_rom = nyaasi.AniListTitleMatcher(["Hyouken no Majutsushi ga Sekai wo Suberu II"])
    sc_rom, term_rom = m_rom.match_details("[Erai-raws] Hyouken no Majutsushi ga Sekai o Suberu II - 09 [1080p CR WEB-DL AVC AAC][MultiSub][678DDCE5]")
    unit_results["romaji_equivalence_wo_vs_o"] = {
        "passed": sc_rom == 100.0,
        "score": sc_rom,
        "term": term_rom,
    }

    report["edge_case_unit_tests"] = unit_results

    # 3. Live complex Nyaa.si searches through real Windows qBittorrent nova2.py
    live_ok = True
    if nova2_path and os.path.isfile(nova2_path) and engines_dir and os.path.isdir(engines_dir):
        queries = [
            ("live_no_al_06_05", "erai-raws | subsplease | toonshub | varyg 1080p -batch -f 06-12-2026 -t 05-12-2026"),
            ("live_with_al_06_05", "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 06-12-2026 -t 05-12-2026"),
            ("live_with_al_05_04", "erai-raws | subsplease | toonshub | varyg 1080p -al -batch -f 05-12-2026 -t 04-12-2026"),
        ]
        by_key = {}
        for key, q in queries:
            res = run_nova2_query(nova2_path, engines_dir, q)
            res["key"] = key
            report["live_nova2_searches"].append(res)
            by_key[key] = res
            if res["returncode"] != 0:
                live_ok = False

        # Verify -al exclusivity and zero Ranma/JoJo FP in live results
        no_al_set = set(by_key["live_no_al_06_05"]["names"])
        al_set = set(by_key["live_with_al_06_05"]["names"])
        ranma_leaks = [n for n in al_set if "ranma" in n.lower()]
        jojo_leaks = [n for n in by_key["live_with_al_05_04"]["names"] if "steel ball run" in n.lower()]
        magic_bili_present = any("Magic Repo Man S01E10 1080p BILI" in n for n in al_set)
        subset_ok = al_set.issubset(no_al_set) if no_al_set else True

        report["live_assertions"] = {
            "no_al_count": len(no_al_set),
            "with_al_count": len(al_set),
            "al_is_strict_subset_of_no_al": subset_ok,
            "ranma_leaks": ranma_leaks,
            "jojo_steel_ball_run_leaks": jojo_leaks,
            "magic_repo_man_bili_recovered": magic_bili_present,
        }
        if ranma_leaks or jojo_leaks or not subset_ok:
            live_ok = False
        if no_al_set and not al_set:
            live_ok = False
        if any("Magic Repo Man S01E10 1080p BILI" in n for n in no_al_set) and not magic_bili_present:
            live_ok = False

    all_unit_ok = all(v["passed"] for v in unit_results.values())
    report["all_passed"] = bool(report["deterministic_replay"]["passed"] and all_unit_ok and live_ok)

    with open(out_report, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(json.dumps({
        "deterministic_replay_passed": report["deterministic_replay"]["passed"],
        "deterministic_replay_counts": f"{match_cnt} MATCH / {skip_cnt} SKIP (0 failures)" if not failures else f"{len(failures)} failures",
        "unit_tests_passed": all_unit_ok,
        "live_assertions": report.get("live_assertions"),
        "all_passed": report["all_passed"],
    }, indent=2))

    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
