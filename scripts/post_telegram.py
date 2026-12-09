#!/usr/bin/env python3
"""Post due items from queue/posts.json to a Telegram channel.

Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (e.g. @alfred_system_uz)
Only items with status == "pending" and "when" <= now are sent.
Use --dry-run to print what would be sent.
"""
import json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timezone

QUEUE = os.path.join(os.path.dirname(__file__), "..", "queue", "posts.json")
DRY = "--dry-run" in sys.argv


def api(token, method, params):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}", data=data)
    with urllib.request.urlopen(req, timeout=120) as r:
        body = json.load(r)
    if not body.get("ok"):
        raise RuntimeError(body)
    return body


def send(token, chat, item):
    text = item.get("text", "")
    if item["type"] == "video":
        caption = text if len(text) <= 1024 else ""
        api(token, "sendVideo", {"chat_id": chat, "video": item["video_url"],
                                 "caption": caption, "supports_streaming": "true"})
        if len(text) > 1024:
            api(token, "sendMessage", {"chat_id": chat, "text": text})
    elif item["type"] == "album":
        media = [{"type": "photo", "media": u} for u in item["photo_urls"]]
        media[0]["caption"] = text[:1024]
        api(token, "sendMediaGroup", {"chat_id": chat, "media": json.dumps(media)})
    elif item["type"] == "photo":
        api(token, "sendPhoto", {"chat_id": chat, "photo": item["photo_url"], "caption": text[:1024]})
    else:
        api(token, "sendMessage", {"chat_id": chat, "text": text,
                                   "disable_web_page_preview": "true"})
    if item.get("pin"):
        pass  # pinning needs message_id; do it manually once


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not DRY and (not token or not chat):
        sys.exit("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set")
    with open(QUEUE, encoding="utf-8") as f:
        items = json.load(f)
    now = datetime.now(timezone.utc)
    changed = False
    for it in items:
        if it.get("status") != "pending":
            continue
        when = datetime.fromisoformat(it["when"])
        if when.tzinfo is None:
            raise ValueError(f"{it['id']}: 'when' needs a timezone, e.g. +05:00")
        if when > now:
            continue
        if DRY:
            print("DUE:", it["id"], it["type"], it["when"])
            continue
        try:
            send(token, chat, it)
            it["status"] = "sent"
            it["sent_at"] = now.isoformat()
            print("sent", it["id"])
        except Exception as e:  # keep pending, retry next run
            it["last_error"] = str(e)[:300]
            print("FAILED", it["id"], e, file=sys.stderr)
        changed = True
    if changed:
        with open(QUEUE, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
            f.write("\n")


main()
