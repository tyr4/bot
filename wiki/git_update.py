import json
import os, requests
import hashlib
import pathlib
import time

from wiki import page_getter as wiki
from pathlib import PurePosixPath


REPO = "tyr4/wiki-backup"
BRANCH = "main"
AUTHOR = {
            "name": "Wiki Backup Bot",
            "email": "wiki-backup-bot@invalid.example"
         }

HEADERS = {
    "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    "Accept": "application/vnd.github+json",
}

REQUEST_COOLDOWN = 0.75
added_dicts = []
modified_dicts = []
deleted_dicts = []
commit_number = {"number": 0}

def load_commit_number():
    data = {}

    with open('commit_number.json', 'r') as json_file:
        data = json.load(json_file)

    return data

def save_commit_number(data):
    path = pathlib.Path("commit_number.json")
    tmp = path.with_suffix(".tmp")

    with tmp.open("w") as f:
        f.seek(0)
        json.dump(data, f, indent=4)

    tmp.replace(path)

def gh(method, path, **kwargs):
    r = requests.request(method, f"https://api.github.com/repos/{REPO}{path}",
                         headers=HEADERS, timeout=60, **kwargs)
    r.raise_for_status()
    return r.json()

def blob_sha(text: str) -> str:
    data = text.encode("utf-8")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()

def parse_commit_dict(commit):
    message = ""

    action = commit.get("action", "")
    page_url = commit.get("page_link", "")
    diff_url = commit.get("diff_link", "")
    reason = commit.get("reason", "")

    if action:
        message += f"Action: {action}\n"

    message += f"Page: {commit["title"]}\n"

    if page_url:
        message += f"Page link: {page_url}\n"

    if diff_url:
        message += f"Diff link: {diff_url}\n"

    message += (f"Author: {commit["author"]}\n"
               f"Timestamp: {commit["timestamp"]}\n")

    if reason:
        message += f"Reason: {reason}\n"

    return message

def commit_message_added(page):
    result = wiki.build_commit_dict(page)
    added_dicts.append(result)

    return "Action: Added\n" + parse_commit_dict(result) + "\n"

def commit_message_modified(page):
    result = wiki.build_commit_dict(page)
    modified_dicts.append(result)

    return "Action: Modified\n" + parse_commit_dict(result) + "\n"

def commit_message_deleted(path):
    title = PurePosixPath(path).stem.replace("_", " ")
    try:
        logs = wiki.build_deletion_logs_dict(title)
    except Exception:
        logs = None
    if not logs:
        logs = {"action": "deleted", "title": title,
                "author": "Unknown", "timestamp": "Unknown"}

    deleted_dicts.append(logs)

    return parse_commit_dict(logs) + "\n"

def build_all_commit_messages(files, added: list[str], modified: list[str], deleted: list[str]):
    message = f"({commit_number["number"]}) "

    # first build the first line
    added_part = f"Added: ({len(added)}): {', '.join(added)}\n" if len(added) > 0 else ""
    modified_part = f"Modified: ({len(modified)}): {', '.join(modified)}\n" if len(modified) > 0 else ""
    deleted_part = f"Deleted: ({len(deleted)}): {', '.join(deleted)}\n" if len(deleted) > 0 else ""

    message += added_part + modified_part + deleted_part

    # build the expanded info for each changed page
    if added:
        for page in added:
            message += commit_message_added(files[page])

    if modified:
        message += '\n'
        for page in modified:
            message += commit_message_modified(files[page])

    if deleted:
        message += '\n'
        for page in deleted:
            log = commit_message_deleted(page)
            if not log:
                continue

            message += log
            time.sleep(REQUEST_COOLDOWN)


    return message

def build_return_dict(files, added: list[str], modified: list[str], deleted: list[str]):
    # structure: key file, value author
    result = {}

    for page in added:
        result[page] = files[page]

def commit_files():
    global commit_number

    added_dicts.clear()
    modified_dicts.clear()
    deleted_dicts.clear()

    pages = wiki.fetch_all_pages()
    files = wiki.build_dict(pages)

    parent_sha = gh("GET", f"/git/ref/heads/{BRANCH}")["object"]["sha"]
    parent = gh("GET", f"/git/commits/{parent_sha}")
    base_tree = parent["tree"]["sha"]

    old = gh("GET", f"/git/trees/{base_tree}", params={"recursive": 1})
    old_blobs = {entry["path"]: entry["sha"] for entry in old["tree"] if entry["type"] == "blob"}

    added = [path for path in files if path not in old_blobs]
    modified = [path for path, f in files.items()
                if path in old_blobs and blob_sha(f["text"]) != old_blobs[path]]
    deleted = sorted(set(old_blobs) - files.keys() - {"README.md"})

    print("========= WIKI CHANGES =========")
    print(added, modified, deleted)
    if not (added or modified or deleted):
        return None

    commit_number = load_commit_number()
    commit_number["number"] += 1
    save_commit_number(commit_number)

    entries = [{"path": path, "mode": "100644", "type": "blob", "content": files[path]["text"]}
               for path in added + modified]
    entries += [{"path": path, "mode": "100644", "type": "blob", "sha": None}
                for path in deleted]

    commit_message = build_all_commit_messages(files, added, modified, deleted)
    new_tree = gh("POST", "/git/trees", json={"base_tree": base_tree, "tree": entries})
    commit = gh("POST", "/git/commits", json={
        "message": commit_message, "tree": new_tree["sha"], "parents": [parent_sha],
        "author": AUTHOR, "committer": AUTHOR,
    })

    gh("PATCH", f"/git/refs/heads/{BRANCH}", json={"sha": commit["sha"]})
    print("Commited changes")

    return {"added": added_dicts, "modified": modified_dicts, "deleted": deleted_dicts}

# print(commit_files())