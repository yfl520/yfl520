#!/usr/bin/env python3
"""Generate quiet monochrome ink-wash SVG assets for yfl520's GitHub Profile."""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import pathlib
import urllib.error
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "yfl520")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = pathlib.Path(__file__).resolve().parent.parent / "assets"

FEATURED_REPOS = [
    {
        "key": "hackios",
        "repo": "hackios-raphael",
        "fallback_lang": "C",
        "fallback_stars": 6,
        "desc_line1": "Redmi K20 Pro 的 iOS 16.5 / XNU 移植源码、",
        "desc_line2": "驱动、引导与双系统安装工具。",
    },
    {
        "key": "sxloc",
        "repo": "sxloc",
        "fallback_lang": "Dart",
        "fallback_stars": 11,
        "desc_line1": "随行定位：全中文 iOS 定位工具，支持",
        "desc_line2": "Windows 桌面端与 Android 蓝牙端。",
    },
    {
        "key": "reims",
        "repo": "reims-theme-wallpaper-studio",
        "fallback_lang": "JS",
        "fallback_stars": 0,
        "desc_line1": "Windows 平台 macOS 虚拟机 Reims-Go 的",
        "desc_line2": "动态壁纸与交互视觉主题插件。",
    },
    {
        "key": "kanong",
        "repo": "kanong",
        "fallback_lang": "Dart",
        "fallback_stars": 0,
        "desc_line1": "卡农桌面归档：Windows 阅读器、删帖留存、",
        "desc_line2": "AI 简报与可回放活动地图。",
    },
]

# Verified standard 1900..2050 lunar info table (exact, widely verified against HKO)
LUNAR_1900_2050 = [
    0x04BD8, 0x04AE0, 0x0A570, 0x054D5, 0x0D260, 0x0D950, 0x16554, 0x056A0, 0x09AD0, 0x055D2,
    0x04AE0, 0x0A5B6, 0x0A4D0, 0x0D250, 0x1D255, 0x0B540, 0x0D6A0, 0x0ADA2, 0x095B0, 0x14977,
    0x04970, 0x0A4B0, 0x0B4B5, 0x06A50, 0x06D40, 0x1AB54, 0x02B60, 0x09570, 0x052F2, 0x04970,
    0x06566, 0x0D4A0, 0x0EA50, 0x06E95, 0x05AD0, 0x02B60, 0x186E3, 0x092E0, 0x1C8D7, 0x0C950,
    0x0D4A0, 0x1D8A6, 0x0B550, 0x056A0, 0x1A5B4, 0x025D0, 0x092D0, 0x0D2B2, 0x0A950, 0x0B557,
    0x06CA0, 0x0B550, 0x15355, 0x04DA0, 0x0A5B0, 0x14573, 0x052B0, 0x0A9A8, 0x0E950, 0x06AA0,
    0x0AEA6, 0x0AB50, 0x04B60, 0x0AAE4, 0x0A570, 0x05260, 0x0F263, 0x0D950, 0x05B57, 0x056A0,
    0x096D0, 0x04DD5, 0x04AD0, 0x0A4D0, 0x0D4D4, 0x0D250, 0x0D558, 0x0B540, 0x0B6A0, 0x195A6,
    0x095B0, 0x049B0, 0x0A974, 0x0A4B0, 0x0B27A, 0x06A50, 0x06D40, 0x0AF46, 0x0AB60, 0x09570,
    0x04AF5, 0x04970, 0x064B0, 0x074A3, 0x0EA50, 0x06B58, 0x055C0, 0x0AB60, 0x096D5, 0x092E0,
    0x0C960, 0x0D954, 0x0D4A0, 0x0DA50, 0x07552, 0x056A0, 0x0ABB7, 0x025D0, 0x092D0, 0x0CAB5,
    0x0A950, 0x0B4A0, 0x0BAA4, 0x0AD50, 0x055D9, 0x04BA0, 0x0A5B0, 0x15176, 0x052B0, 0x0A930,
    0x07954, 0x06AA0, 0x0AD50, 0x05B52, 0x04B60, 0x0A6E6, 0x0A4E0, 0x0D260, 0x0EA65, 0x0D530,
    0x05AA0, 0x076A3, 0x096D0, 0x04AFB, 0x04AD0, 0x0A4D0, 0x1D0B6, 0x0D250, 0x0D520, 0x0DD45,
    0x0B5A0, 0x056D0, 0x055B2, 0x049B0, 0x0A577, 0x0A4B0, 0x0AA50, 0x1B255, 0x06D20, 0x0ADA0,
    0x14B63,
]

HEAVENLY_STEMS = "甲乙丙丁戊己庚辛壬癸"
EARTHLY_BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
LUNAR_MONTHS = ["正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "冬", "腊"]
LUNAR_DAYS = [
    "初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
    "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
    "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十",
]

SOLAR_TERM_NAMES = [
    "小寒", "大寒", "立春", "雨水", "惊蛰", "春分",
    "清明", "谷雨", "立夏", "小满", "芒种", "夏至",
    "小暑", "大暑", "立秋", "处暑", "白露", "秋分",
    "寒露", "霜降", "立冬", "小雪", "大雪", "冬至",
]

# Standard 21st century (2000-2099) C-values for solar terms
SOLAR_TERM_C_21C = [
    5.4055, 20.12, 3.87, 18.73, 5.63, 20.646,
    4.81, 20.1, 5.52, 21.04, 5.678, 21.37,
    7.108, 22.83, 7.5, 23.13, 7.646, 23.042,
    8.318, 23.438, 7.438, 22.36, 7.18, 21.94,
]


def _leap_month(year: int) -> int:
    return LUNAR_1900_2050[year - 1900] & 0xF


def _leap_days(year: int) -> int:
    if _leap_month(year):
        return 30 if (LUNAR_1900_2050[year - 1900] & 0x10000) else 29
    return 0


def _month_days(year: int, month: int) -> int:
    return 30 if (LUNAR_1900_2050[year - 1900] & (0x10000 >> month)) else 29


def _year_days(year: int) -> int:
    total = 348
    info = LUNAR_1900_2050[year - 1900]
    bit = 0x8000
    while bit > 0x8:
        if info & bit:
            total += 1
        bit >>= 1
    return total + _leap_days(year)


def solar_to_lunar(date: dt.date) -> tuple[int, int, int, bool]:
    base = dt.date(1900, 1, 31)
    offset = (date - base).days
    year = 1900
    while year < 2050:
        days = _year_days(year)
        if offset < days:
            break
        offset -= days
        year += 1

    leap = _leap_month(year)
    is_leap = False
    month = 1
    while month <= 12:
        if leap > 0 and month == leap + 1 and not is_leap:
            month -= 1
            is_leap = True
            days = _leap_days(year)
        else:
            days = _month_days(year, month)
        if offset < days:
            break
        offset -= days
        if is_leap and month == leap:
            is_leap = False
        month += 1
    return year, month, offset + 1, is_leap


def lunar_date_str(date: dt.date) -> str:
    y, m, d, is_leap = solar_to_lunar(date)
    stem = HEAVENLY_STEMS[(y - 4) % 10]
    branch = EARTHLY_BRANCHES[(y - 4) % 12]
    prefix = "闰" if is_leap else ""
    return f"{stem}{branch}{prefix}{LUNAR_MONTHS[m - 1]}月{LUNAR_DAYS[d - 1]}"


def solar_term_date(year: int, idx: int) -> dt.date:
    y = year % 100
    c = SOLAR_TERM_C_21C[idx]
    l_val = (y - 1) // 4 if idx < 2 else y // 4
    day = int(math.floor(y * 0.2422 + c) - l_val)
    month = idx // 2 + 1
    return dt.date(year, month, day)


def solar_term_phrase(date: dt.date) -> str:
    terms = []
    for yr in (date.year - 1, date.year, date.year + 1):
        for idx, name in enumerate(SOLAR_TERM_NAMES):
            terms.append((solar_term_date(yr, idx), name))
    terms.sort(key=lambda x: x[0])

    for i, (tdate, name) in enumerate(terms):
        if tdate == date:
            return f"今日{name}"
        if tdate > date:
            diff_next = (tdate - date).days
            prev_date, prev_name = terms[i - 1]
            diff_prev = (date - prev_date).days
            if diff_next <= 3:
                return f"{name}将至"
            if diff_prev <= 3:
                return f"{prev_name}初过"
            return f"时在{prev_name}"
    return "岁时安好"


def github_get(url: str) -> dict | list | None:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "yfl520-profile-builder",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None


def github_graphql(query: str, variables: dict) -> dict | None:
    if not TOKEN:
        return None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "yfl520-profile-builder",
    }
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None


def fetch_contribution_grid() -> list[list[int]]:
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays {
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    res = github_graphql(query, {"login": USERNAME})
    try:
        weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        grid = []
        for w in weeks:
            days = [level_map.get(d["contributionLevel"], 0) for d in w["contributionDays"]]
            while len(days) < 7:
                days.append(0)
            grid.append(days[:7])
        if grid:
            return grid
    except (KeyError, TypeError):
        pass

    # Deterministic quiet fallback if running offline without token
    grid = []
    for c in range(52):
        col = []
        for r in range(7):
            s = math.sin(c * 14.3 + r * 61.7) * 43758.5453
            v = s - math.floor(s)
            col.append(3 if v > 0.88 else 2 if v > 0.72 else 1 if v > 0.56 else 0)
        grid.append(col)
    return grid


def fetch_github_summary() -> dict:
    user = github_get(f"https://api.github.com/users/{USERNAME}") or {}
    repos = github_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner") or []

    public_repos = user.get("public_repos", 12)
    created_year = str(user.get("created_at", "2020-08-29"))[:4]

    repo_map: dict[str, dict] = {}
    total_stars = 0
    IGNORED_LANGS = {"Roff", "HTML", "CSS", "SCSS", "Makefile", "CMake", "Batchfile", "Dockerfile", "ShaderLab", "M4"}
    lang_scores: dict[str, float] = {}

    if isinstance(repos, list):
        for r in repos:
            name = r.get("name", "")
            repo_map[name] = r
            total_stars += int(r.get("stargazers_count", 0))
            if not r.get("fork") and name != USERNAME:
                langs = github_get(r.get("languages_url", "")) or {}
                if isinstance(langs, dict):
                    filtered = {k: int(v) for k, v in langs.items() if k not in IGNORED_LANGS and int(v) > 0}
                    repo_total = sum(filtered.values())
                    if repo_total > 0:
                        for lang, count in filtered.items():
                            # Normalize per repository so large kernel trees don't drown out app repos
                            lang_scores[lang] = lang_scores.get(lang, 0.0) + (count / repo_total)

    if lang_scores:
        sorted_langs = sorted(lang_scores.items(), key=lambda x: x[1], reverse=True)
        top = sorted_langs[:5]
        top_sum = sum(v for _, v in top)
        langs_pct = []
        acc = 0
        for i, (lname, val) in enumerate(top):
            pct = round(val / top_sum * 100) if i < len(top) - 1 else max(1, 100 - acc)
            acc += pct
            langs_pct.append((lname, pct))
    else:
        langs_pct = [("Dart", 34), ("C", 27), ("JavaScript", 18), ("Go", 12), ("Python", 9)]

    return {
        "public_repos": public_repos,
        "total_stars": total_stars or 17,
        "since": created_year or "2020",
        "repo_map": repo_map,
        "langs": langs_pct,
    }


def palette(dark: bool) -> dict[str, str]:
    if dark:
        return {
            "bg": "#11141a",
            "card": "#141820",
            "sky_top": "#0e1117",
            "sky_low": "#161b24",
            "mtn1": "#222834",
            "mtn2": "#181d26",
            "mtn3": "#10141b",
            "moon": "#e5dfd2",
            "moon_op": "0.62",
            "mist": "#c8ced8",
            "mist_op": "0.09",
            "ink": "#e5e1d8",
            "muted": "#8b9099",
            "subtle": "#5c6370",
            "border": "#262c36",
            "rule": "#2d333f",
            "seal": "#a6342c",
            "bars": ["#d0cbc0", "#8c929e", "#5b6270", "#3c4350", "#292f3a"],
            "dots": ["#1a1f28", "#2a313d", "#434c5c", "#6c7789", "#a5aebc"],
            "snake_body": "#c9c4b8",
        }
    return {
        "bg": "#f7f4ed",
        "card": "#fbf9f5",
        "sky_top": "#f4f0e8",
        "sky_low": "#eae4d7",
        "mtn1": "#c6c0b4",
        "mtn2": "#9c968a",
        "mtn3": "#6c675e",
        "moon": "#d8d0c0",
        "moon_op": "0.48",
        "mist": "#ffffff",
        "mist_op": "0.48",
        "ink": "#22201d",
        "muted": "#6b665d",
        "subtle": "#969084",
        "border": "#e0dbd0",
        "rule": "#d8d2c5",
        "seal": "#9e2f27",
        "bars": ["#2b2926", "#5c5850", "#8c877c", "#b8b2a5", "#d8d2c6"],
        "dots": ["#eae4d8", "#d5cfc2", "#b3aca0", "#7e786e", "#45413a"],
        "snake_body": "#3a3630",
    }


def build_banner_svg(dark: bool) -> str:
    p = palette(dark)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 220" width="900" height="220" role="img" aria-label="事事休 · 欲语泪先流">
  <defs>
    <style>
      .serif {{ font-family: "Songti SC", "Noto Serif SC", "STSong", "SimSun", Georgia, serif; }}
      @keyframes quietMist {{
        0% {{ transform: translateX(-10px); opacity: 0.45; }}
        50% {{ transform: translateX(12px); opacity: 0.68; }}
        100% {{ transform: translateX(-10px); opacity: 0.45; }}
      }}
      .mist {{ animation: quietMist 18s ease-in-out infinite; }}
    </style>
    <linearGradient id="sky" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['sky_top']}"/>
      <stop offset="100%" stop-color="{p['sky_low']}"/>
    </linearGradient>
    <linearGradient id="m1" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['mtn1']}" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{p['sky_low']}" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="m2" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['mtn2']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{p['sky_low']}" stop-opacity="0.08"/>
    </linearGradient>
    <linearGradient id="m3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p['mtn3']}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{p['sky_low']}" stop-opacity="0.10"/>
    </linearGradient>
    <linearGradient id="mistGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{p['mist']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{p['mist']}" stop-opacity="{p['mist_op']}"/>
      <stop offset="100%" stop-color="{p['mist']}" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <rect width="900" height="220" rx="8" fill="url(#sky)" stroke="{p['border']}" stroke-width="1"/>
  <rect x="12" y="12" width="876" height="196" rx="4" fill="none" stroke="{p['rule']}" stroke-width="0.9"/>

  <circle cx="176" cy="68" r="19" fill="{p['moon']}" opacity="{p['moon_op']}"/>

  <path d="M0 165 Q135 108 270 148 T560 138 T900 128 L900 220 L0 220 Z" fill="url(#m1)"/>
  <g class="mist">
    <ellipse cx="450" cy="166" rx="340" ry="16" fill="url(#mistGrad)"/>
  </g>
  <path d="M0 186 Q190 144 370 176 T730 164 T900 184 L900 220 L0 220 Z" fill="url(#m2)"/>
  <path d="M0 206 Q210 184 440 204 T900 198 L900 220 L0 220 Z" fill="url(#m3)"/>

  <text x="450" y="103" text-anchor="middle" fill="{p['ink']}" font-size="40" font-weight="600" letter-spacing="14" class="serif">事 事 休</text>

  <g transform="translate(550, 73)">
    <rect x="0" y="0" width="24" height="24" rx="2" fill="{p['seal']}" opacity="0.92"/>
    <text x="12" y="17.5" text-anchor="middle" fill="#f7f3eb" font-size="13.5" font-weight="600" class="serif">休</text>
  </g>

  <text x="450" y="140" text-anchor="middle" fill="{p['muted']}" font-size="14" letter-spacing="6" class="serif">欲语泪先流</text>
</svg>
"""


def build_typing_svg(dark: bool) -> str:
    """Pure local animated typewriter SVG (SMIL clip-rect + caret, zero external API)."""
    p = palette(dark)
    # 3 lines, 18s total cycle (6s each: 2.0s type, 3.2s pause, 0.8s erase)
    # Left-aligned from x=44 inside a calm 720x44 pill bar for exact caret tracking
    lines = [
        ("物是人非事事休，欲语泪先流。", 228),
        ("XNU 移植 · 跨系统虚拟化 · Flutter 桌面与移动工具", 392),
        ("少些喧嚣，多写点自己顺手的东西。", 260),
    ]
    x0 = 44
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 44" width="720" height="44" role="img" aria-label="题记">
  <defs>
    <style>
      .serif {{ font-family: "Songti SC", "Noto Serif SC", "STSong", "SimSun", Georgia, serif; }}
      @keyframes blink {{
        0%, 49% {{ opacity: 0.9; }}
        50%, 100% {{ opacity: 0.08; }}
      }}
      .caret {{ animation: blink 1.05s infinite; }}
    </style>
    <clipPath id="clip1">
      <rect x="{x0}" y="0" width="0" height="44">
        <animate attributeName="width" dur="18s" repeatCount="indefinite"
          keyTimes="0;0.11;0.29;0.33;1"
          values="0;{lines[0][1]};{lines[0][1]};0;0"/>
      </rect>
    </clipPath>
    <clipPath id="clip2">
      <rect x="{x0}" y="0" width="0" height="44">
        <animate attributeName="width" dur="18s" repeatCount="indefinite"
          keyTimes="0;0.333;0.45;0.62;0.663;1"
          values="0;0;{lines[1][1]};{lines[1][1]};0;0"/>
      </rect>
    </clipPath>
    <clipPath id="clip3">
      <rect x="{x0}" y="0" width="0" height="44">
        <animate attributeName="width" dur="18s" repeatCount="indefinite"
          keyTimes="0;0.666;0.78;0.95;0.995;1"
          values="0;0;{lines[2][1]};{lines[2][1]};0;0"/>
      </rect>
    </clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="719" height="43" rx="6" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1"/>
  <circle cx="24" cy="22" r="3" fill="{p['seal']}" opacity="0.9"/>

  <text x="{x0}" y="27" fill="{p['ink']}" font-size="14" letter-spacing="1" class="serif" clip-path="url(#clip1)">{html.escape(lines[0][0])}</text>
  <text x="{x0}" y="27" fill="{p['ink']}" font-size="14" letter-spacing="1" class="serif" clip-path="url(#clip2)">{html.escape(lines[1][0])}</text>
  <text x="{x0}" y="27" fill="{p['ink']}" font-size="14" letter-spacing="1" class="serif" clip-path="url(#clip3)">{html.escape(lines[2][0])}</text>

  <rect x="{x0}" y="14" width="1.6" height="16" fill="{p['seal']}" class="caret">
    <animate attributeName="x" dur="18s" repeatCount="indefinite"
      keyTimes="0;0.11;0.29;0.33;0.333;0.45;0.62;0.663;0.666;0.78;0.95;0.995;1"
      values="{x0};{x0 + lines[0][1]};{x0 + lines[0][1]};{x0};{x0};{x0 + lines[1][1]};{x0 + lines[1][1]};{x0};{x0};{x0 + lines[2][1]};{x0 + lines[2][1]};{x0};{x0}"/>
  </rect>
</svg>
"""


def build_project_card_svg(dark: bool, item: dict, repo_info: dict | None) -> str:
    p = palette(dark)
    lang = (repo_info or {}).get("language") or item["fallback_lang"]
    if lang == "JavaScript":
        lang = "JS"
    stars = int((repo_info or {}).get("stargazers_count", item["fallback_stars"]))
    meta = f"{lang} · ★ {stars}" if stars > 0 else lang
    repo_name = html.escape(item["repo"])
    d1 = html.escape(item["desc_line1"])
    d2 = html.escape(item["desc_line2"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 436 108" width="436" height="108" role="img" aria-label="{repo_name}">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .serif {{ font-family: "Songti SC", "Noto Serif SC", "STSong", "SimSun", Georgia, serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="435" height="107" rx="7" fill="{p['card']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="18" y="32" fill="{p['ink']}" font-size="14.5" font-weight="600" class="mono">{repo_name}</text>
  <text x="418" y="31" text-anchor="end" fill="{p['muted']}" font-size="12" class="mono">{html.escape(meta)}</text>
  <line x1="18" y1="45" x2="418" y2="45" stroke="{p['border']}" stroke-width="0.8"/>
  <text x="18" y="68" fill="{p['muted']}" font-size="12.5" class="serif">{d1}</text>
  <text x="18" y="89" fill="{p['muted']}" font-size="12.5" class="serif">{d2}</text>
</svg>
"""


def build_stats_svg(dark: bool, summary: dict) -> str:
    p = palette(dark)
    langs = summary["langs"]
    bars_col = p["bars"]

    # Build horizontal monochrome language bar (x=20..880, width=860)
    bar_x = 20.0
    total_w = 860.0
    gap = 2.0
    usable = total_w - gap * max(0, len(langs) - 1)
    bar_rects = []
    legend_items = []
    lx = 20

    for i, (lname, pct) in enumerate(langs):
        seg_w = max(8.0, usable * (pct / 100.0))
        if i == len(langs) - 1:
            seg_w = max(8.0, (20.0 + total_w) - bar_x)
        col = bars_col[i % len(bars_col)]
        bar_rects.append(
            f'<rect x="{bar_x:.1f}" y="52" width="{seg_w:.1f}" height="6" rx="2" fill="{col}"/>'
        )
        bar_x += seg_w + gap

        short_name = "JS" if lname == "JavaScript" else ("TS" if lname == "TypeScript" else lname)
        label = f"{short_name} {pct}%"
        legend_items.append(
            f'<circle cx="{lx + 4}" cy="80" r="3.5" fill="{col}"/>'
            f'<text x="{lx + 13}" y="84" fill="{p["muted"]}" font-size="12" class="mono">{html.escape(label)}</text>'
        )
        lx += max(88, len(label) * 8 + 34)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 104" width="900" height="104" role="img" aria-label="卷册概要">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .serif {{ font-family: "Songti SC", "Noto Serif SC", "STSong", "SimSun", Georgia, serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="899" height="103" rx="7" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1"/>

  <text x="20" y="33" fill="{p['ink']}" font-size="13.5" font-weight="600" letter-spacing="3" class="serif">卷册概要</text>
  <text x="104" y="33" fill="{p['subtle']}" font-size="11.5" class="mono">· Live Stats</text>

  <text x="880" y="33" text-anchor="end" fill="{p['muted']}" font-size="12.5" class="mono">Repos <tspan fill="{p['ink']}" font-weight="600">{summary['public_repos']}</tspan>   ·   Stars <tspan fill="{p['ink']}" font-weight="600">{summary['total_stars']}</tspan>   ·   Since <tspan fill="{p['ink']}" font-weight="600">{summary['since']}</tspan></text>

  {"".join(bar_rects)}
  {"".join(legend_items)}
</svg>
"""


def build_snake_svg(dark: bool, grid: list[list[int]]) -> str:
    """Pure SVG SMIL-animated monochrome ink snake over real GitHub contribution grid."""
    p = palette(dark)
    cols = len(grid)
    rows = 7
    cell = 12
    gap = 3
    step_px = cell + gap
    grid_w = cols * step_px - gap
    grid_h = rows * step_px - gap
    pad_x = (900 - grid_w) / 2.0
    pad_y = 18.0
    svg_h = int(grid_h + pad_y * 2)

    dots = p["dots"]
    empty = dots[0]
    dur = 28.0
    lead_offset = 0.65

    # Build 7-row serpentine waypoints (horizontal sweep: smooth & tiny SVG)
    waypoints: list[tuple[int, int]] = []
    for r in range(rows):
        if r % 2 == 0:
            waypoints.append((0, r))
            waypoints.append((cols - 1, r))
        else:
            waypoints.append((cols - 1, r))
            waypoints.append((0, r))

    # Cumulative step distances for exact keyTimes
    cum = [0]
    for i in range(1, len(waypoints)):
        dc = abs(waypoints[i][0] - waypoints[i - 1][0])
        dr = abs(waypoints[i][1] - waypoints[i - 1][1])
        cum.append(cum[-1] + dc + dr)
    total_steps = cum[-1]

    kt_list = [f"{d / total_steps:.5f}" for d in cum]
    xs_list = [f"{pad_x + c * step_px:.1f}" for c, _ in waypoints]
    ys_list = [f"{pad_y + r * step_px:.1f}" for _, r in waypoints]
    key_times = ";".join(kt_list)
    x_vals = ";".join(xs_list)
    y_vals = ";".join(ys_list)

    # Render grid cells; active cells fade cleanly when snake passes over them
    cell_elems = []
    for c in range(cols):
        for r in range(rows):
            lv = grid[c][r]
            x = pad_x + c * step_px
            y = pad_y + r * step_px
            fill = dots[lv]
            if lv == 0:
                cell_elems.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{empty}"/>'
                )
            else:
                step_at = r * cols + (c if r % 2 == 0 else (cols - 1 - c))
                t = max(0.002, min(0.975, step_at / total_steps))
                t2 = min(0.985, t + 0.006)
                cell_elems.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}">'
                    f'<animate attributeName="fill" dur="{dur}s" begin="-{lead_offset:.2f}s" repeatCount="indefinite" '
                    f'keyTimes="0;{t:.5f};{t2:.5f};0.99;1" values="{fill};{fill};{empty};{empty};{fill}"/>'
                    f'</rect>'
                )

    # Render snake (tail to head so head stays on top)
    snake_elems = []
    seg_count = 6
    step_time = dur / total_steps
    for seg in range(seg_count - 1, -1, -1):
        shrink = seg * 0.7
        sz = max(5.0, cell - shrink)
        off = shrink / 2.0
        seg_x_vals = ";".join(f"{pad_x + c * step_px + off:.1f}" for c, _ in waypoints)
        seg_y_vals = ";".join(f"{pad_y + r * step_px + off:.1f}" for _, r in waypoints)
        begin_s = -lead_offset + seg * step_time * 1.15
        col = p["seal"] if seg == 0 else p["snake_body"]
        op = 0.95 if seg == 0 else max(0.28, 0.82 - seg * 0.11)
        snake_elems.append(
            f'<rect width="{sz:.1f}" height="{sz:.1f}" rx="2.5" fill="{col}" opacity="{op:.2f}">'
            f'<animate attributeName="x" dur="{dur}s" begin="{begin_s:.3f}s" repeatCount="indefinite" keyTimes="{key_times}" values="{seg_x_vals}"/>'
            f'<animate attributeName="y" dur="{dur}s" begin="{begin_s:.3f}s" repeatCount="indefinite" keyTimes="{key_times}" values="{seg_y_vals}"/>'
            f'</rect>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {svg_h}" width="900" height="{svg_h}" role="img" aria-label="岁时墨迹">
  <rect x="0.5" y="0.5" width="899" height="{svg_h - 1}" rx="7" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1"/>
  {"".join(cell_elems)}
  {"".join(snake_elems)}
</svg>
"""


def build_colophon_svg(dark: bool, today: dt.date) -> str:
    p = palette(dark)
    lunar = lunar_date_str(today)
    term = solar_term_phrase(today)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 44" width="900" height="44" role="img" aria-label="{lunar} · {term} · 事事休 识">
  <defs>
    <style>
      .serif {{ font-family: "Songti SC", "Noto Serif SC", "STSong", "SimSun", Georgia, serif; }}
    </style>
  </defs>
  <line x1="0" y1="1" x2="900" y2="1" stroke="{p['border']}" stroke-width="1"/>
  <text x="4" y="29" fill="{p['muted']}" font-size="13" letter-spacing="2.5" class="serif">{html.escape(lunar)} <tspan fill="{p['seal']}">·</tspan> {html.escape(term)}</text>

  <text x="866" y="29" text-anchor="end" fill="{p['muted']}" font-size="13" letter-spacing="2" class="serif">事事休 识</text>
  <g transform="translate(876, 14)">
    <rect x="0" y="0" width="18" height="18" rx="2" fill="{p['seal']}" opacity="0.92"/>
    <text x="9" y="13.2" text-anchor="middle" fill="#f7f3eb" font-size="10.5" font-weight="600" class="serif">休</text>
  </g>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Beijing time (UTC+8) for accurate Chinese lunar date & solar term
    tz_cn = dt.timezone(dt.timedelta(hours=8))
    today = dt.datetime.now(tz_cn).date()

    summary = fetch_github_summary()
    grid = fetch_contribution_grid()
    repo_map = summary["repo_map"]

    for mode, dark in (("dark", True), ("light", False)):
        (ASSETS_DIR / f"banner-{mode}.svg").write_text(build_banner_svg(dark), encoding="utf-8")
        (ASSETS_DIR / f"typing-{mode}.svg").write_text(build_typing_svg(dark), encoding="utf-8")
        (ASSETS_DIR / f"stats-{mode}.svg").write_text(build_stats_svg(dark, summary), encoding="utf-8")
        (ASSETS_DIR / f"snake-{mode}.svg").write_text(build_snake_svg(dark, grid), encoding="utf-8")
        (ASSETS_DIR / f"colophon-{mode}.svg").write_text(build_colophon_svg(dark, today), encoding="utf-8")
        for item in FEATURED_REPOS:
            svg = build_project_card_svg(dark, item, repo_map.get(item["repo"]))
            (ASSETS_DIR / f"card-{item['key']}-{mode}.svg").write_text(svg, encoding="utf-8")

    print(f"Generated assets for {USERNAME} on {today} ({lunar_date_str(today)} · {solar_term_phrase(today)})")
    print(f"Stats: repos={summary['public_repos']}, stars={summary['total_stars']}, langs={summary['langs']}")


if __name__ == "__main__":
    main()
