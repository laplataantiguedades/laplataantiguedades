#!/usr/bin/env python3
"""Fetch only public-facing latest Facebook album and Instagram post metadata."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


GRAPH_VERSION = os.getenv("META_GRAPH_VERSION", "v27.0")
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "social" / "latest.json"


def required(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required GitHub Actions secret: {name}")
    return value


def graph_get(host, path, params):
    query = urlencode(params)
    request = Request(
        f"https://{host}/{GRAPH_VERSION}/{path.lstrip('/')}?{query}",
        headers={"User-Agent": "LPA-social-highlights/1.0"},
    )
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise SystemExit(
            f"Meta API returned HTTP {error.code}; check the account authorization and permissions."
        ) from None
    except (URLError, TimeoutError, json.JSONDecodeError):
        raise SystemExit(
            "Could not read the latest social posts from Meta; the previous public data was kept."
        ) from None
    if isinstance(payload, dict) and payload.get("error"):
        raise SystemExit(
            "Meta rejected a social API request; check the account authorization and permissions."
        )
    return payload


def facebook_album():
    page_id = required("META_FB_PAGE_ID")
    token = required("META_FB_PAGE_ACCESS_TOKEN")
    result = graph_get(
        "graph.facebook.com",
        f"{page_id}/albums",
        {
            "fields": "id,name,description,link,created_time,updated_time,count,cover_photo{picture}",
            "limit": "100",
            "access_token": token,
        },
    )
    ignored = {"profile pictures", "cover photos", "timeline photos"}
    albums = [
        album for album in result.get("data", [])
        if (album.get("name") or "").strip().casefold() not in ignored
        and album.get("link")
    ]
    if not albums:
        return None
    albums.sort(
        key=lambda item: item.get("updated_time") or item.get("created_time") or "",
        reverse=True,
    )
    album = albums[0]
    cover = album.get("cover_photo") or {}
    return {
        "title": (album.get("name") or "Último álbum de ferias")[:180],
        "url": album.get("link"),
        "imageUrl": cover.get("picture") if isinstance(cover, dict) else None,
        "publishedAt": album.get("created_time") or album.get("updated_time"),
        "photoCount": album.get("count"),
    }


def instagram_post():
    user_id = required("META_IG_USER_ID")
    token = required("META_IG_ACCESS_TOKEN")
    result = graph_get(
        "graph.instagram.com",
        f"{user_id}/media",
        {
            "fields": "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp",
            "limit": "10",
            "access_token": token,
        },
    )
    posts = [
        post for post in result.get("data", [])
        if post.get("permalink") and post.get("media_type") != "STORY"
    ]
    if not posts:
        return None
    posts.sort(key=lambda item: item.get("timestamp") or "", reverse=True)
    post = posts[0]
    caption = " ".join((post.get("caption") or "").split())
    if len(caption) > 150:
        caption = caption[:147].rstrip() + "…"
    media_type = post.get("media_type")
    image = post.get("thumbnail_url") if media_type == "VIDEO" else post.get("media_url")
    return {
        "title": caption or "Novedades del galpón",
        "url": post.get("permalink"),
        "imageUrl": image or post.get("thumbnail_url"),
        "publishedAt": post.get("timestamp"),
    }


def main():
    # Fetch both channels before writing so a temporary API error never erases
    # the most recently published cards.
    public_data = {
        "facebook": facebook_album(),
        "instagram": instagram_post(),
    }
    if OUTPUT.exists():
        try:
            previous = json.loads(OUTPUT.read_text(encoding="utf-8"))
            if previous.get("facebook") == public_data["facebook"] and previous.get("instagram") == public_data["instagram"]:
                print("No new public social posts; leaving the published data unchanged.")
                return
        except (OSError, json.JSONDecodeError):
            pass
    data = {
        "updatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        **public_data,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temporary = OUTPUT.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(OUTPUT)
    print("Updated latest public Facebook album and Instagram post metadata.")


if __name__ == "__main__":
    main()
