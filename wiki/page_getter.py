import asyncio
import calendar
import os
import re
import time, datetime
from datetime import datetime, timezone
from urllib.parse import quote

import mwclient

site = mwclient.Site("daysbygone.wiki.gg", path="/", clients_useragent="WikiBackupBot/1.0 contact(_tyrael.)")
site.login("Tyrael@page-versioning", os.getenv("WIKI_VERSIONING"))
WIKI_URL = "https://daysbygone.wiki.gg/wiki/"

def time_to_datetime(t: time.struct_time) -> datetime:
    return datetime.fromtimestamp(calendar.timegm(t), tz=timezone.utc)

def page_url(page):
    return WIKI_URL + quote(page.name.replace(" ", "_"), safe="/:")

def diff_url(link, diff_id):
    return f"{link}?diff=prev&oldid={diff_id}"

def build_commit_dict(page: dict):
    return {
        "title": page["title"],
        "page_link": page["page_link"],
        "diff_link": diff_url(page["page_link"], page["revid"]),
        "author": page["user"],
        "timestamp": page["timestamp"],  # already an ISO string
    }

def fetch_all_pages(namespace=0):
    pages = {}
    params = dict(
        generator="allpages", gapnamespace=namespace, gaplimit=50,
        prop="revisions|categories",
        rvprop="ids|content|user|timestamp|comment", rvslots="main",
        cllimit="max",
    )
    cont = {}

    while True:
        res = site.api("query", **params, **cont)

        for p in res.get("query", {}).get("pages", {}).values():
            entry = pages.setdefault(p["title"],
            {
                "title": p["title"],
                "text": None,
                "user": "Unknown",
                "revid": None,
                "timestamp": None,
                "comment": "",
                "categories": [],
            })

            revs = p.get("revisions")
            if revs:
                rev = revs[0]
                entry["text"] = rev["slots"]["main"]["*"]
                entry["user"] = rev.get("user", "Unknown")
                entry["revid"] = rev["revid"]
                entry["timestamp"] = rev["timestamp"]
                entry["comment"] = rev.get("comment", "")

            for c in p.get("categories", []):
                name = c["title"].split(":", 1)[1]
                if name not in entry["categories"]:
                    entry["categories"].append(name)

        if "continue" not in res:
            break

        cont = res["continue"]

    return {t: e for t, e in pages.items() if e["text"] is not None}

def filename(title: str) -> str:
    # "/" is left alone on purpose: it becomes a subfolder (Foo/Bar -> Foo/Bar.txt)
    safe = re.sub(r'[<>:"\\|?*]', "_", title.replace(" ", "_"))
    return f"{safe}.txt"

def build_dict(pages: dict):
    result = {}

    for title, page in pages.items():
        category = page["categories"][0] + "/" if page["categories"] else ""
        if page["text"].lstrip().upper().startswith("#REDIRECT"):
            category = "Redirects/"

        path = filename(category + title)
        result[path] = {**page, "page_link": WIKI_URL + quote(title.replace(" ", "_"), safe="/:")}

        # print(f"Finished building dict for {title}")

    return result

def build_deletion_logs_dict(title: str):
    ev = next(site.logevents(type="delete", title=title,
                             max_items=1, api_chunk_size=1), None)
    if ev is None:
        return None

    return {
        "action": ev["action"],
        "title": title,
        "author": ev.get("user", "Unknown"),
        "timestamp": time_to_datetime(ev["timestamp"]).isoformat(),
        "reason": ev.get("comment", "")
    }

async def print_pages():
    for page in site.allpages():  # iterates every page in the main namespace
        text = page.text()
        # rev = next(page.revisions(limit=1, prop="user|timestamp|comment"))

        print(build_commit_dict(page))
        await asyncio.sleep(1)

# print(build_deletion_logs("Test"))