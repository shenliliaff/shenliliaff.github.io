#!/usr/bin/env python3
"""fengsKB 自媒体运营中台：本地监控服务（零第三方依赖，仅标准库 + requests）。

启动：
    .venv/Scripts/python.exe ops/dashboard/server.py --port 8765

数据来源：
    B站公开接口（x/web-interface/view、x/relation/stat）真实采集；
    抖音 / 小红书 / 公众号无开放读取接口，展示为「待接入」，不伪造数据。
    演示模式（默认开启，直到添加第一条真实视频）使用明确标注的合成数据。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import random
import re
import sqlite3
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests

BASE = Path(__file__).resolve().parent
STATIC = BASE / "static"
DATA = BASE / "data"
DB_PATH = DATA / "metrics.db"

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)
BILI_HEADERS = {
    "User-Agent": UA,
    "Referer": "https://www.bilibili.com/",
    "Accept": "application/json, text/plain, */*",
}

PLATFORM_META = {
    "bilibili": {"name": "B站", "color": "#fb7299", "short": "B"},
    "douyin": {"name": "抖音", "color": "#25f4ee", "short": "抖"},
    "xiaohongshu": {"name": "小红书", "color": "#ff2442", "short": "红"},
    "wechat": {"name": "公众号", "color": "#07c160", "short": "微"},
}

LOCK = threading.RLock()
WAKE_EVENTS: list[threading.Event] = []
COLLECTOR_STATE = {"running": False, "last_run": None, "last_error": None, "next_run": None}
SESSION: requests.Session | None = None
SESSION_TS = 0.0
RUNTIME_COOKIE = ""  # 仅内存保存，不写库、不回传前端

WBI_MIXIN = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 36, 63,
    27, 19, 52, 39, 54, 14, 45, 34, 9, 41, 7, 24, 56, 1, 60, 5,
    35, 26, 33, 44, 17, 11, 61, 40, 22, 57, 28, 55, 25, 30, 48, 21,
    13, 6, 37, 43, 49, 29, 16, 12, 38, 42, 59, 51, 62, 4, 20, 0,
]


def now() -> int:
    return int(time.time())


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    with LOCK, db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY, value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                external_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                url TEXT NOT NULL,
                cover TEXT DEFAULT '',
                author TEXT DEFAULT '',
                published_at INTEGER DEFAULT 0,
                duration_sec INTEGER DEFAULT 0,
                topic TEXT DEFAULT '其他',
                added_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id INTEGER NOT NULL,
                ts INTEGER NOT NULL,
                view INTEGER DEFAULT 0,
                like INTEGER DEFAULT 0,
                coin INTEGER DEFAULT 0,
                favorite INTEGER DEFAULT 0,
                share INTEGER DEFAULT 0,
                reply INTEGER DEFAULT 0,
                danmaku INTEGER DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_snapshots_video_ts ON snapshots(video_id, ts);
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                platform TEXT NOT NULL,
                uid TEXT NOT NULL,
                name TEXT DEFAULT '',
                followers INTEGER DEFAULT 0,
                ts INTEGER NOT NULL,
                face TEXT DEFAULT '',
                sign TEXT DEFAULT '',
                following INTEGER DEFAULT 0,
                level INTEGER DEFAULT 0,
                UNIQUE(platform, uid)
            );
            CREATE TABLE IF NOT EXISTS account_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                ts INTEGER NOT NULL,
                followers INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts INTEGER NOT NULL,
                platform TEXT NOT NULL,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                detail TEXT DEFAULT '',
                delta INTEGER DEFAULT 0
            );
            """
        )
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(accounts)")}
        for col, ddl in (("face", "TEXT DEFAULT ''"), ("sign", "TEXT DEFAULT ''"),
                         ("following", "INTEGER DEFAULT 0"), ("level", "INTEGER DEFAULT 0")):
            if col not in cols:
                conn.execute(f"ALTER TABLE accounts ADD COLUMN {col} {ddl}")
        conn.execute("INSERT OR IGNORE INTO settings VALUES ('demo', '1')")
        conn.execute("INSERT OR IGNORE INTO settings VALUES ('interval_sec', '60')")


def get_setting(key: str, default: str = "") -> str:
    with LOCK, db() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with LOCK, db() as conn:
        conn.execute(
            "INSERT INTO settings(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )


def add_event(conn: sqlite3.Connection, platform: str, kind: str, title: str, detail: str = "", delta: int = 0) -> None:
    conn.execute(
        "INSERT INTO events(ts, platform, kind, title, detail, delta) VALUES (?,?,?,?,?,?)",
        (now(), platform, kind, title, detail, delta),
    )
    conn.execute("DELETE FROM events WHERE id NOT IN (SELECT id FROM events ORDER BY id DESC LIMIT 120)")


def wake_subscribers() -> None:
    for ev in list(WAKE_EVENTS):
        ev.set()


# --------------------------------------------------------------------------- #
# B站真实数据采集
# --------------------------------------------------------------------------- #

def bili_session(force: bool = False) -> requests.Session:
    global SESSION, SESSION_TS
    with LOCK:
        if SESSION is not None and not force and time.time() - SESSION_TS < 1800:
            return SESSION
        s = requests.Session()
        s.headers.update(BILI_HEADERS)
        cookie = (os.environ.get("BILI_COOKIE", "").strip() or RUNTIME_COOKIE).strip()
        if cookie:
            s.headers["Cookie"] = cookie
        try:
            s.get("https://www.bilibili.com/", timeout=10)
        except requests.RequestException:
            pass
        SESSION = s
        SESSION_TS = time.time()
        return s


def bili_get(path: str, params: dict, retry: bool = True) -> dict | None:
    s = bili_session()
    try:
        r = s.get(path, params=params, timeout=12)
        if r.status_code in (412, 429) and retry:
            bili_session(force=True)
            return bili_get(path, params, retry=False)
        data = r.json()
        if data.get("code") == 0:
            return data.get("data")
        if data.get("code") == -799 and retry:
            time.sleep(1.5)
            return bili_get(path, params, retry=False)
    except (requests.RequestException, ValueError):
        if retry:
            bili_session(force=True)
            return bili_get(path, params, retry=False)
    return None


def fetch_bili_view(external_id: str) -> dict | None:
    params = {"bvid": external_id} if external_id.startswith("BV") else {"aid": external_id.lstrip("avAV")}
    data = bili_get("https://api.bilibili.com/x/web-interface/view", params)
    if not data or "stat" not in data:
        return None
    stat = data["stat"]
    owner = data.get("owner", {})
    return {
        "title": data.get("title", ""),
        "url": f"https://www.bilibili.com/video/{data.get('bvid', external_id)}",
        "cover": data.get("pic", ""),
        "author": owner.get("name", ""),
        "published_at": int(data.get("pubdate", 0)),
        "duration_sec": int(data.get("duration", 0)),
        "view": int(stat.get("view", 0)),
        "like": int(stat.get("like", 0)),
        "coin": int(stat.get("coin", 0)),
        "favorite": int(stat.get("favorite", 0)),
        "share": int(stat.get("share", 0)),
        "reply": int(stat.get("reply", 0)),
        "danmaku": int(stat.get("danmaku", 0)),
    }


def fetch_bili_followers(uid: str) -> int | None:
    data = bili_get("https://api.bilibili.com/x/relation/stat", {"vmid": uid})
    return int(data["follower"]) if data and "follower" in data else None


def fetch_bili_card(uid: str) -> dict | None:
    data = bili_get("https://api.bilibili.com/x/web-interface/card", {"mid": uid, "photo": False})
    card = (data or {}).get("card")
    if not card:
        return None
    return {
        "name": card.get("name", ""),
        "face": card.get("face", ""),
        "sign": card.get("sign", ""),
        "followers": int(card.get("fans", 0)),
        "following": int(card.get("attention", 0)),
        "level": int((card.get("level_info") or {}).get("current_level", 0)),
    }


def fetch_bili_space_bvids(uid: str, pages: int = 2, ps: int = 30) -> list[str]:
    """按 WBI 签名拉取账号投稿 BV 号；需登录态 Cookie，否则可能被风控 412。"""
    import urllib.parse

    s = bili_session()
    try:
        nav = s.get("https://api.bilibili.com/x/web-interface/nav", timeout=12).json().get("data") or {}
    except (requests.RequestException, ValueError) as exc:
        raise RuntimeError(f"未能获取 WBI 签名密钥：{exc}") from exc
    wbi = nav.get("wbi_img", {})
    img = wbi.get("img_url", "").rsplit("/", 1)[-1].split(".")[0]
    sub = wbi.get("sub_url", "").rsplit("/", 1)[-1].split(".")[0]
    if not img or not sub:
        raise RuntimeError("未能获取 WBI 签名密钥")
    key = "".join((img + sub)[i] for i in WBI_MIXIN)[:32]
    bvids: list[str] = []
    for pn in range(1, pages + 1):
        params = {
            "mid": uid, "pn": pn, "ps": ps, "order": "pubdate",
            "platform": "web", "web_location": 1550101, "wts": now(),
        }
        query = urllib.parse.urlencode(sorted(params.items()))
        params["w_rid"] = hashlib.md5((query + key).encode()).hexdigest()
        try:
            r = s.get("https://api.bilibili.com/x/space/wbi/arc/search", params=params,
                      headers={"Referer": f"https://space.bilibili.com/{uid}/video"}, timeout=12)
            data = r.json()
        except (requests.RequestException, ValueError) as exc:
            raise RuntimeError(f"投稿接口请求失败：{exc}") from exc
        if data.get("code") != 0:
            raise RuntimeError(f"投稿接口被拦截（code={data.get('code')} {data.get('message')}），请配置 BILI_COOKIE 或手动粘贴 BV 号")
        vlist = ((data.get("data") or {}).get("list") or {}).get("vlist") or []
        bvids.extend(item["bvid"] for item in vlist if item.get("bvid"))
        if len(vlist) < ps:
            break
    return bvids


def classify_topic(title: str) -> str:
    rules = [
        ("模型发布", ("模型", "GPT", "Gemini", "Claude", "开源", "参数", "发布")),
        ("产业财经", ("估值", "融资", "IPO", "股价", "收购", "投资", "市值", "财报")),
        ("安全合规", ("诈骗", "冒充", "安全", "漏洞", "攻击", "监管", "封禁", "风险")),
        ("工具应用", ("工具", "Agent", "智能体", "编程", "剪辑", "办公", "应用")),
        ("社会观察", ("工作", "饭碗", "就业", "教育", "孩子", "医院", "人类")),
    ]
    for topic, words in rules:
        if any(w.lower() in title.lower() for w in words):
            return topic
    return "其他"


def parse_video_ref(ref: str) -> tuple[str, str] | None:
    ref = ref.strip()
    m = re.search(r"BV[0-9A-Za-z]{10}", ref)
    if m:
        return "bilibili", m.group(0)
    m = re.search(r"(?:av|AV)(\d+)", ref)
    if m:
        return "bilibili", m.group(1)
    return None


def add_video(ref: str) -> dict:
    parsed = parse_video_ref(ref)
    if not parsed:
        raise ValueError("无法识别视频链接，请提供 B站 BV 号或视频 URL（如 BV1xx411c7mD）")
    platform, ext_id = parsed
    info = fetch_bili_view(ext_id)
    if not info:
        raise RuntimeError("B站接口未返回该视频数据，请检查 BV 号或稍后重试")
    ts = now()
    with LOCK, db() as conn:
        row = conn.execute("SELECT id FROM videos WHERE external_id=?", (ext_id,)).fetchone()
        if row:
            vid = row["id"]
            conn.execute(
                "UPDATE videos SET title=?, url=?, cover=?, author=?, published_at=?, duration_sec=? WHERE id=?",
                (info["title"], info["url"], info["cover"], info["author"], info["published_at"], info["duration_sec"], vid),
            )
        else:
            cur = conn.execute(
                "INSERT INTO videos(platform, external_id, title, url, cover, author, published_at, duration_sec, topic, added_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)",
                (platform, ext_id, info["title"], info["url"], info["cover"], info["author"],
                 info["published_at"], info["duration_sec"], classify_topic(info["title"]), ts),
            )
            vid = cur.lastrowid
        conn.execute(
            "INSERT INTO snapshots(video_id, ts, view, like, coin, favorite, share, reply, danmaku) "
            "VALUES (?,?,?,?,?,?,?,?,?)",
            (vid, ts, info["view"], info["like"], info["coin"], info["favorite"],
             info["share"], info["reply"], info["danmaku"]),
        )
        add_event(conn, platform, "track", f"开始追踪：{info['title'][:36]}",
                  f"当前播放 {info['view']:,} · 点赞 {info['like']:,}", info["view"])
    set_setting("demo", "0")
    wake_subscribers()
    return {"id": vid, "external_id": ext_id, **info}


def add_videos_batch(refs: list[str]) -> dict:
    """批量导入 BV 号 / 链接，逐条采集；单条失败不影响其他条目。"""
    seen = set()
    items = []
    for raw in refs:
        for line in re.split(r"[\n,;\s]+", str(raw)):
            parsed = parse_video_ref(line)
            if parsed and parsed[1] not in seen:
                seen.add(parsed[1])
                items.append(line.strip())
    if not items:
        raise ValueError("没有识别到有效的 B站 BV 号或视频链接")
    added, errors = [], []
    for ref in items[:50]:
        try:
            added.append(add_video(ref))
        except (ValueError, RuntimeError) as exc:
            errors.append({"ref": ref, "error": str(exc)})
    return {"added": added, "errors": errors}


IMPORT_ALIASES = {
    "view": ("view", "播放", "播放量", "views"),
    "like": ("like", "点赞", "点赞数", "likes"),
    "coin": ("coin", "投币", "投币数", "coins"),
    "favorite": ("favorite", "收藏", "收藏数", "favorites"),
    "share": ("share", "分享", "转发", "分享数", "shares"),
    "reply": ("reply", "评论", "评论数", "replies"),
    "danmaku": ("danmaku", "弹幕", "弹幕数"),
}


def import_platform_rows(platform: str, rows: list[dict]) -> dict:
    """导入创作者后台导出的视频数据（抖音 / 小红书 / 公众号 / B站），统一入库分析。"""
    if platform not in PLATFORM_META:
        raise ValueError(f"不支持的平台：{platform}")
    ts = now()
    added, errors = [], []
    for idx, raw in enumerate(rows):
        try:
            get = lambda key: next((raw[k] for k in IMPORT_ALIASES[key] if k in raw), 0)
            title = str(raw.get("title") or raw.get("标题") or "").strip()
            if not title:
                raise ValueError("缺少标题")
            ext = str(raw.get("external_id") or raw.get("id") or raw.get("aweme_id") or raw.get("视频ID") or "").strip()
            if not ext:
                ext = "h" + hashlib.md5(title.encode("utf-8")).hexdigest()[:12]
            ext = ext if ext.startswith(platform + ":") else f"{platform}:{ext}"
            metrics = {k: max(0, int(float(get(k) or 0))) for k in METRIC_KEYS}
            author = str(raw.get("author") or raw.get("作者") or PLATFORM_META[platform]["name"])
            with LOCK, db() as conn:
                row = conn.execute("SELECT id FROM videos WHERE external_id=?", (ext,)).fetchone()
                if row:
                    vid = row["id"]
                    conn.execute("UPDATE videos SET title=?, author=? WHERE id=?", (title, author, vid))
                else:
                    cur = conn.execute(
                        "INSERT INTO videos(platform, external_id, title, url, cover, author, published_at, duration_sec, topic, added_at) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?)",
                        (platform, ext, title, "", "", author, ts, 0, classify_topic(title), ts),
                    )
                    vid = cur.lastrowid
                conn.execute(
                    "INSERT INTO snapshots(video_id, ts, view, like, coin, favorite, share, reply, danmaku) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (vid, ts, metrics["view"], metrics["like"], metrics["coin"], metrics["favorite"],
                     metrics["share"], metrics["reply"], metrics["danmaku"]),
                )
                add_event(conn, platform, "track", f"导入视频：{title[:36]}",
                          f"播放 {metrics['view']:,} · 点赞 {metrics['like']:,}", metrics["view"])
            added.append({"id": vid, "title": title, "metrics": metrics})
        except (ValueError, TypeError) as exc:
            errors.append({"row": idx + 1, "error": str(exc)})
    if added:
        set_setting("demo", "0")
        wake_subscribers()
    return {"added": added, "errors": errors}


def delete_video(video_id: int) -> None:
    with LOCK, db() as conn:
        conn.execute("DELETE FROM snapshots WHERE video_id=?", (video_id,))
        conn.execute("DELETE FROM videos WHERE id=?", (video_id,))


def add_account(uid: str, platform: str = "bilibili") -> dict:
    uid = uid.strip()
    if not uid.isdigit():
        raise ValueError("请输入 B站 UID（纯数字）")
    profile = fetch_bili_card(uid) if platform == "bilibili" else None
    if platform == "bilibili" and profile is None:
        f = fetch_bili_followers(uid)
        if f is None:
            raise RuntimeError("B站接口未返回该 UID 的账号数据")
        profile = {"name": f"UID {uid}", "face": "", "sign": "", "followers": f, "following": 0, "level": 0}
    profile = profile or {"name": f"UID {uid}", "face": "", "sign": "", "followers": 0, "following": 0, "level": 0}
    followers = profile["followers"]
    ts = now()
    with LOCK, db() as conn:
        conn.execute(
            "INSERT INTO accounts(platform, uid, name, followers, ts, face, sign, following, level) "
            "VALUES (?,?,?,?,?,?,?,?,?) "
            "ON CONFLICT(platform, uid) DO UPDATE SET name=excluded.name, followers=excluded.followers, "
            "ts=excluded.ts, face=excluded.face, sign=excluded.sign, following=excluded.following, level=excluded.level",
            (platform, uid, profile["name"], followers, ts, profile["face"], profile["sign"],
             profile["following"], profile["level"]),
        )
        row = conn.execute("SELECT id FROM accounts WHERE platform=? AND uid=?", (platform, uid)).fetchone()
        conn.execute("INSERT INTO account_history(account_id, ts, followers) VALUES (?,?,?)", (row["id"], ts, followers))
        add_event(conn, platform, "account", f"新增账号监控：{profile['name']}",
                  f"UID {uid} · 当前粉丝 {followers:,}", followers)
    set_setting("demo", "0")
    wake_subscribers()
    return {"platform": platform, "uid": uid, **profile}


def delete_account(account_id: int) -> None:
    with LOCK, db() as conn:
        conn.execute("DELETE FROM account_history WHERE account_id=?", (account_id,))
        conn.execute("DELETE FROM accounts WHERE id=?", (account_id,))


def collect_once() -> dict:
    COLLECTOR_STATE["running"] = True
    COLLECTOR_STATE["last_error"] = None
    result = {"videos": 0, "accounts": 0, "errors": 0}
    try:
        with LOCK, db() as conn:
            videos = conn.execute("SELECT * FROM videos WHERE platform='bilibili'").fetchall()
            accounts = conn.execute("SELECT * FROM accounts WHERE platform='bilibili'").fetchall()
            last_snaps = {}
            for v in videos:
                r = conn.execute(
                    "SELECT * FROM snapshots WHERE video_id=? ORDER BY ts DESC, id DESC LIMIT 1", (v["id"],)
                ).fetchone()
                if r:
                    last_snaps[v["id"]] = r

        for v in videos:
            info = fetch_bili_view(v["external_id"])
            if not info:
                result["errors"] += 1
                continue
            ts = now()
            prev = last_snaps.get(v["id"])
            with LOCK, db() as conn:
                conn.execute(
                    "INSERT INTO snapshots(video_id, ts, view, like, coin, favorite, share, reply, danmaku) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (v["id"], ts, info["view"], info["like"], info["coin"], info["favorite"],
                     info["share"], info["reply"], info["danmaku"]),
                )
                if prev:
                    delta = info["view"] - prev["view"]
                    if delta >= 500:
                        add_event(conn, "bilibili", "surge", f"流量拉升：{v['title'][:32]}",
                                  f"单次采集 +{delta:,} 播放", delta)
                    for milestone in (1000, 10000, 100000, 1000000):
                        if prev["view"] < milestone <= info["view"]:
                            add_event(conn, "bilibili", "milestone", f"突破 {milestone:,} 播放",
                                      v["title"][:40], milestone)
            result["videos"] += 1

        for a in accounts:
            profile = fetch_bili_card(a["uid"]) or (
                {"followers": f} if (f := fetch_bili_followers(a["uid"])) is not None else None
            )
            if not profile:
                result["errors"] += 1
                continue
            followers = profile["followers"]
            ts = now()
            with LOCK, db() as conn:
                conn.execute(
                    "UPDATE accounts SET followers=?, ts=?, name=?, face=?, sign=?, following=?, level=? WHERE id=?",
                    (followers, ts, profile.get("name", a["name"]), profile.get("face", ""),
                     profile.get("sign", ""), profile.get("following", 0), profile.get("level", 0), a["id"]),
                )
                conn.execute("INSERT INTO account_history(account_id, ts, followers) VALUES (?,?,?)",
                             (a["id"], ts, followers))
                delta = followers - a["followers"]
                if delta != 0:
                    add_event(conn, a["platform"], "follower", f"粉丝{'增长' if delta > 0 else '变动'} {delta:+,}",
                              f"UID {a['uid']} · 当前 {followers:,}", delta)
            result["accounts"] += 1
    except Exception as exc:  # noqa: BLE001 - 采集线程不应崩溃
        COLLECTOR_STATE["last_error"] = str(exc)[:200]
        result["errors"] += 1
    finally:
        COLLECTOR_STATE["running"] = False
        COLLECTOR_STATE["last_run"] = now()
        interval = int(get_setting("interval_sec", "60"))
        COLLECTOR_STATE["next_run"] = COLLECTOR_STATE["last_run"] + interval
        wake_subscribers()
    return result


def collector_loop() -> None:
    while True:
        interval = max(10, int(get_setting("interval_sec", "60")))
        COLLECTOR_STATE["next_run"] = now() + interval
        time.sleep(interval)
        collect_once()


# --------------------------------------------------------------------------- #
# 指标计算
# --------------------------------------------------------------------------- #

METRIC_KEYS = ("view", "like", "coin", "favorite", "share", "reply", "danmaku")


def video_analysis(row: sqlite3.Row, snap: sqlite3.Row, prev: sqlite3.Row | None, series: list[sqlite3.Row]) -> dict:
    m = {k: int(snap[k]) for k in METRIC_KEYS}
    view = max(m["view"], 1)
    interact = m["like"] + m["coin"] + m["favorite"] + m["share"] + m["reply"]
    rate = interact / view * 100
    delta = max(0, m["view"] - int(prev["view"])) if prev else 0
    dt = max(1, snap["ts"] - prev["ts"]) if prev else 60
    vpm = delta / dt * 60
    recent = int(prev["view"]) if prev else 0
    score = round(m["view"] ** 0.6 * (1 + rate / 5) + vpm * 2, 1)
    return {
        "id": row["id"],
        "platform": row["platform"],
        "external_id": row["external_id"],
        "title": row["title"],
        "url": row["url"],
        "cover": row["cover"],
        "author": row["author"],
        "published_at": row["published_at"],
        "duration_sec": row["duration_sec"],
        "topic": row["topic"],
        "added_at": row["added_at"],
        "metrics": m,
        "updated_at": snap["ts"],
        "engagement_rate": round(rate, 2),
        "like_rate": round(m["like"] / view * 100, 2),
        "favorite_rate": round(m["favorite"] / view * 100, 2),
        "delta_view": delta,
        "views_per_min": round(vpm, 1),
        "score": score,
        "spark": [int(s["view"]) for s in series[-18:]],
        "spark_ts": [int(s["ts"]) for s in series[-18:]],
    }


def real_state() -> dict:
    ts = now()
    with LOCK, db() as conn:
        videos = conn.execute("SELECT * FROM videos").fetchall()
        rows = []
        total_views = 0
        total_interact = 0
        platform_views = {p: 0 for p in PLATFORM_META}
        all_series: dict[int, dict] = {}

        for v in videos:
            snaps = conn.execute(
                "SELECT * FROM snapshots WHERE video_id=? ORDER BY ts, id", (v["id"],)
            ).fetchall()
            if not snaps:
                continue
            prev = snaps[-2] if len(snaps) > 1 else None
            a = video_analysis(v, snaps[-1], prev, snaps)
            rows.append(a)
            total_views += a["metrics"]["view"]
            m = a["metrics"]
            total_interact += m["like"] + m["coin"] + m["favorite"] + m["share"] + m["reply"]
            platform_views[a["platform"]] = platform_views.get(a["platform"], 0) + m["view"]
            all_series[v["id"]] = {int(s["ts"]): int(s["view"]) for s in snaps}

        accounts = [dict(r) for r in conn.execute("SELECT * FROM accounts ORDER BY id").fetchall()]
        acc_hist = conn.execute(
            "SELECT h.ts, h.followers FROM account_history h ORDER BY h.ts"
        ).fetchall()
        events = [dict(r) for r in conn.execute("SELECT * FROM events ORDER BY id DESC LIMIT 40").fetchall()]

    rows.sort(key=lambda x: x["score"], reverse=True)
    followers = sum(int(a["followers"]) for a in accounts)

    # 汇总时间序列（每 10 分钟对齐，最近 24 个点）
    bucket = 600
    end = ts // bucket * bucket
    series = []
    for i in range(23, -1, -1):
        b = end - i * bucket
        val = 0
        for lookup in all_series.values():
            past = [v for k, v in lookup.items() if k <= b]
            if past:
                val += max(past)
        series.append({"ts": b, "views": val})

    views_delta = sum(a["delta_view"] for a in rows)
    vpm = sum(a["views_per_min"] for a in rows)

    # 粉丝趋势（按 10 分钟桶汇总各账号最新粉丝数）
    acc_buckets: dict[int, int] = {}
    for h in acc_hist:
        acc_buckets[int(h["ts"]) // bucket * bucket] = int(h["followers"])
    account_series = [
        {"ts": end - i * bucket, "followers": acc_buckets.get(end - i * bucket,
         max((v for k, v in acc_buckets.items() if k <= end - i * bucket), default=0))}
        for i in range(23, -1, -1)
    ]
    followers_delta = (account_series[-1]["followers"] - account_series[0]["followers"]) if account_series else 0
    topics = {}
    for a in rows:
        t = topics.setdefault(a["topic"], {"topic": a["topic"], "videos": 0, "views": 0, "interactions": 0})
        t["videos"] += 1
        t["views"] += a["metrics"]["view"]
        m = a["metrics"]
        t["interactions"] += m["like"] + m["coin"] + m["favorite"] + m["share"] + m["reply"]
    topic_list = []
    for t in topics.values():
        t["engagement_rate"] = round(t["interactions"] / max(t["views"], 1) * 100, 2)
        topic_list.append(t)
    topic_list.sort(key=lambda x: x["views"], reverse=True)

    platforms = []
    for pid, meta in PLATFORM_META.items():
        has_videos = any(v["platform"] == pid for v in rows)
        connected = (pid == "bilibili" and (len(rows) > 0 or len(accounts) > 0)) or has_videos
        if pid == "bilibili":
            detail = "公开接口实时采集 · 已连通" if connected else "公开接口可用 · 添加 BV 号或 UID 后连通"
        elif connected:
            detail = "创作者中心数据已导入 · 统一分析已连通"
        else:
            detail = "公开接口受风控限制 · 支持创作者中心 CSV 导入 / 后续接入登录态采集"
        platforms.append({
            "id": pid, "name": meta["name"], "color": meta["color"], "short": meta["short"],
            "status": "live" if connected else ("ready" if pid == "bilibili" else "pending"),
            "connected": connected, "detail": detail, "views": platform_views.get(pid, 0),
        })

    return {
        "now": ts,
        "demo": False,
        "interval_sec": int(get_setting("interval_sec", "60")),
        "collector": dict(COLLECTOR_STATE),
        "platforms": platforms,
        "kpis": {
            "total_views": total_views,
            "views_delta": views_delta,
            "views_per_min": round(vpm, 1),
            "engagement": total_interact,
            "engagement_rate": round(total_interact / max(total_views, 1) * 100, 2),
            "followers": followers,
            "followers_delta": followers_delta,
            "videos": len(rows),
            "accounts": len(accounts),
        },
        "series": series,
        "account_series": account_series,
        "videos": rows,
        "events": events,
        "alerts": [e for e in events if e["kind"] in ("surge", "milestone", "follower")][:8],
        "topics": topic_list,
        "accounts": accounts,
    }


def demo_state() -> dict:
    """明确标注的合成演示数据，仅用于 UI 预览；不写入真实数据库。"""
    ts = now()
    rng = random.Random(20261228)
    titles = [
        ("AI Agent 自己花完了我的预算", "bilibili", "工具应用"),
        ("开源模型便宜三倍，到底谁在买单", "bilibili", "模型发布"),
        ("AI 冒充单位领导，这通电话别接", "douyin", "安全合规"),
        ("71 亿估值背后：卖铲子的人先赚钱", "xiaohongshu", "产业财经"),
        ("每题最长 24 小时，AI 已经考过人类", "bilibili", "社会观察"),
        ("剪映上架新模型，一条视频省一半钱", "douyin", "工具应用"),
        ("一秒钟的报价：视频生成进入按秒计费", "xiaohongshu", "模型发布"),
        ("AI 相亲软件里，我聊了十四个小时", "xiaohongshu", "社会观察"),
        ("手机里这个权限，建议今天关掉", "douyin", "安全合规"),
        ("半年的 AI 动态，我总结出三条规律", "wechat", "其他"),
        ("新模型发布当天，三家公司同时降价", "wechat", "模型发布"),
        ("算力账单涨了，为什么反而没人退场", "bilibili", "产业财经"),
    ]
    videos = []
    for i, (title, platform, topic) in enumerate(titles):
        base = rng.randint(12000, 260000)
        m = {
            "view": base,
            "like": int(base * rng.uniform(0.035, 0.085)),
            "coin": int(base * rng.uniform(0.01, 0.03)),
            "favorite": int(base * rng.uniform(0.02, 0.06)),
            "share": int(base * rng.uniform(0.004, 0.015)),
            "reply": int(base * rng.uniform(0.003, 0.012)),
            "danmaku": int(base * rng.uniform(0.002, 0.02)),
        }
        interact = m["like"] + m["coin"] + m["favorite"] + m["share"] + m["reply"]
        spark = []
        cur = int(base * 0.2)
        for _ in range(18):
            cur += int(base * rng.uniform(0.015, 0.065))
            spark.append(cur)
        spark[-1] = base
        vpm = round(base * rng.uniform(0.0004, 0.003), 1)
        videos.append({
            "id": i + 1, "platform": platform, "external_id": f"DEMO-{i+1:02d}",
            "title": title, "url": "", "cover": "", "author": "fengsKB",
            "published_at": ts - rng.randint(1, 30) * 86400, "duration_sec": rng.randint(38, 52),
            "topic": topic, "added_at": ts - 30 * 86400, "metrics": m,
            "updated_at": ts, "engagement_rate": round(interact / base * 100, 2),
            "like_rate": round(m["like"] / base * 100, 2),
            "favorite_rate": round(m["favorite"] / base * 100, 2),
            "delta_view": max(0, base - spark[-2]), "views_per_min": vpm,
            "score": round(base ** 0.6 * (1 + interact / base * 20) + vpm * 2, 1),
            "spark": spark, "spark_ts": [ts - (18 - j) * 600 for j in range(18)],
        })
    videos.sort(key=lambda x: x["score"], reverse=True)
    total_views = sum(v["metrics"]["view"] for v in videos)
    total_interact = sum(
        v["metrics"]["like"] + v["metrics"]["coin"] + v["metrics"]["favorite"] +
        v["metrics"]["share"] + v["metrics"]["reply"] for v in videos
    )
    bucket = 600
    end = ts // bucket * bucket
    series = []
    acc = 0
    for i in range(23, -1, -1):
        acc += int(total_views * rng.uniform(0.035, 0.055))
        series.append({"ts": end - i * bucket, "views": min(acc, total_views)})
    series[-1]["views"] = total_views
    platform_views = {p: sum(v["metrics"]["view"] for v in videos if v["platform"] == p) for p in PLATFORM_META}
    platforms = []
    for pid, meta in PLATFORM_META.items():
        platforms.append({
            "id": pid, "name": meta["name"], "color": meta["color"], "short": meta["short"],
            "status": "demo", "connected": False,
            "detail": (
                "公开接口已就绪 · 粘贴 BV 号或 UID 即切换为真实实时采集"
                if pid == "bilibili" else "演示数据 · 无开放读取接口，待接入"
            ),
            "views": platform_views.get(pid, 0),
        })
    topics = {}
    for v in videos:
        t = topics.setdefault(v["topic"], {"topic": v["topic"], "videos": 0, "views": 0, "interactions": 0})
        t["videos"] += 1
        t["views"] += v["metrics"]["view"]
        m = v["metrics"]
        t["interactions"] += m["like"] + m["coin"] + m["favorite"] + m["share"] + m["reply"]
    topic_list = [{**t, "engagement_rate": round(t["interactions"] / max(t["views"], 1) * 100, 2)}
                  for t in topics.values()]
    topic_list.sort(key=lambda x: x["views"], reverse=True)
    events = [
        {"ts": ts - 120, "platform": "bilibili", "kind": "surge", "title": "流量拉升：AI Agent 自己花完了我的预算", "detail": "5 分钟 +1,280 播放", "delta": 1280},
        {"ts": ts - 680, "platform": "bilibili", "kind": "milestone", "title": "突破 100,000 播放", "detail": "开源模型便宜三倍，到底谁在买单", "delta": 100000},
        {"ts": ts - 1500, "platform": "douyin", "kind": "follower", "title": "粉丝增长 +36", "detail": "UID 演示账号", "delta": 36},
        {"ts": ts - 2600, "platform": "xiaohongshu", "kind": "milestone", "title": "收藏率超过 6%", "detail": "71 亿估值背后：卖铲子的人先赚钱", "delta": 0},
        {"ts": ts - 4200, "platform": "wechat", "kind": "track", "title": "新图文进入监控", "detail": "半年的 AI 动态，我总结出三条规律", "delta": 0},
    ]
    return {
        "now": ts, "demo": True, "interval_sec": int(get_setting("interval_sec", "60")),
        "collector": {"running": False, "last_run": None, "last_error": None, "next_run": None},
        "platforms": platforms,
        "kpis": {
            "total_views": total_views, "views_delta": sum(v["delta_view"] for v in videos),
            "views_per_min": round(sum(v["views_per_min"] for v in videos), 1),
            "engagement": total_interact,
            "engagement_rate": round(total_interact / max(total_views, 1) * 100, 2),
            "followers": 12840, "followers_delta": 0, "videos": len(videos), "accounts": 4,
        },
        "series": series,
        "account_series": [{"ts": end - i * bucket, "followers": 12840} for i in range(23, -1, -1)],
        "videos": videos, "events": events,
        "alerts": [e for e in events if e["kind"] in ("surge", "milestone", "follower")],
        "topics": topic_list,
        "accounts": [{"id": i + 1, "platform": p, "uid": f"DEMO-{i}", "name": f"{PLATFORM_META[p]['name']}演示账号",
                      "followers": [12840, 6420, 3890, 2150][i], "ts": ts} for i, p in enumerate(PLATFORM_META)],
    }


def current_state() -> dict:
    demo = get_setting("demo", "1") == "1"
    with LOCK, db() as conn:
        has_real = conn.execute("SELECT COUNT(*) AS c FROM videos").fetchone()["c"] > 0
    return demo_state() if demo and not has_real else real_state()


# --------------------------------------------------------------------------- #
# HTTP 服务
# --------------------------------------------------------------------------- #

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args) -> None:
        if "GET /api/stream" not in (self.path or ""):
            super().log_message(fmt, *args)

    def send_json(self, obj: dict, status: int = 200) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {}

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/api/state" or path == "/api/stream":
            if path == "/api/stream":
                self.stream_sse()
                return
            self.send_json(current_state())
            return
        if path == "/api/health":
            self.send_json({"ok": True, "ts": now()})
            return
        if path.startswith("/api/"):
            self.send_json({"error": "not found"}, 404)
            return
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (STATIC / rel).resolve()
        if not str(target).startswith(str(STATIC.resolve())) or not target.is_file():
            self.send_error(404)
            return
        mime = {"html": "text/html; charset=utf-8", "css": "text/css; charset=utf-8",
                "js": "application/javascript; charset=utf-8", "svg": "image/svg+xml"}.get(target.suffix.lstrip("."), "application/octet-stream")
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def stream_sse(self) -> None:
        ev = threading.Event()
        with LOCK:
            WAKE_EVENTS.append(ev)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        try:
            while True:
                payload = json.dumps(current_state(), ensure_ascii=False)
                self.wfile.write(f"event: update\ndata: {payload}\n\n".encode("utf-8"))
                self.wfile.flush()
                ev.wait(3.0)
                ev.clear()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            with LOCK:
                if ev in WAKE_EVENTS:
                    WAKE_EVENTS.remove(ev)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        body = self.read_json()
        try:
            if path == "/api/videos":
                refs = body.get("refs")
                if refs is None:
                    refs = [str(body.get("ref", ""))]
                elif isinstance(refs, str):
                    refs = [refs]
                result = add_videos_batch(refs if isinstance(refs, list) else [str(refs)])
                self.send_json({"ok": True, "video": result["added"][0] if result["added"] else None,
                                "added": result["added"], "errors": result["errors"]})
            elif path == "/api/accounts":
                account = add_account(str(body.get("uid", "")), str(body.get("platform", "bilibili")))
                batch = add_videos_batch(body.get("refs", [])) if body.get("refs") else {"added": [], "errors": []}
                self.send_json({"ok": True, "account": account, "added": batch["added"], "errors": batch["errors"]})
            elif path == "/api/import":
                platform = str(body.get("platform", "douyin"))
                if body.get("csv"):
                    rows = list(csv.DictReader(io.StringIO(str(body["csv"]).lstrip("\ufeff"))))
                elif isinstance(body.get("rows"), list):
                    rows = body["rows"]
                else:
                    raise ValueError("请提供 CSV 文本或 rows 数组")
                if not rows:
                    raise ValueError("没有可导入的数据行")
                result = import_platform_rows(platform, rows[:200])
                self.send_json({"ok": True, "platform": platform, **result})
            elif path == "/api/collect":
                self.send_json({"ok": True, "result": collect_once()})
            elif path == "/api/import-space":
                global RUNTIME_COOKIE
                uid = str(body.get("uid", "")).strip()
                if not uid:
                    with LOCK, db() as conn:
                        row = conn.execute("SELECT uid FROM accounts WHERE platform='bilibili' LIMIT 1").fetchone()
                    uid = row["uid"] if row else ""
                if not uid:
                    raise ValueError("请先添加 B站 UID")
                bvids = fetch_bili_space_bvids(uid)
                batch = add_videos_batch(bvids) if bvids else {"added": [], "errors": []}
                self.send_json({"ok": True, "uid": uid, "found": len(bvids),
                                "added": batch["added"], "errors": batch["errors"]})
            elif path == "/api/settings":
                global RUNTIME_COOKIE
                if "bili_cookie" in body:
                    RUNTIME_COOKIE = str(body["bili_cookie"]).strip()
                    bili_session(force=True)
                if "demo" in body:
                    set_setting("demo", "1" if body["demo"] else "0")
                if "interval_sec" in body:
                    set_setting("interval_sec", str(max(10, min(3600, int(body["interval_sec"])))))
                wake_subscribers()
                self.send_json({"ok": True, "state": current_state()})
            else:
                self.send_json({"error": "not found"}, 404)
        except (ValueError, RuntimeError) as exc:
            self.send_json({"ok": False, "error": str(exc)}, 400)

    def do_DELETE(self) -> None:
        qs = parse_qs(urlparse(self.path).query)
        path = urlparse(self.path).path
        if path == "/api/videos" and qs.get("id"):
            delete_video(int(qs["id"][0]))
            wake_subscribers()
            self.send_json({"ok": True})
        elif path == "/api/accounts" and qs.get("id"):
            delete_account(int(qs["id"][0]))
            wake_subscribers()
            self.send_json({"ok": True})
        else:
            self.send_json({"error": "not found"}, 404)


def main() -> None:
    parser = argparse.ArgumentParser(description="fengsKB 自媒体运营中台")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    init_db()
    threading.Thread(target=collector_loop, daemon=True, name="collector").start()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"fengsKB 运营中台已启动：http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
