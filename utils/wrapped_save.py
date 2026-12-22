import asyncio
import json
import pathlib
import time
from datetime import datetime
from typing import Callable, Iterable

import discord

WRAPPED_PATH = pathlib.Path("wrapped.json")
KURU_TYPES = tuple(str(i) for i in range(1, 9))
JSON_INDENT = 4
wrapped_lock = asyncio.Lock()

def load_wrapped_data() -> dict:
    try:
        text = WRAPPED_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}

    if not text.strip():
        return {}

    return json.loads(text)["2026"]

def save_wrapped_data(wrapped_data: dict) -> None:
    tmp = WRAPPED_PATH.with_suffix(".tmp")

    with tmp.open("w", encoding="utf-8") as f:
        json.dump(wrapped_data, f, indent=JSON_INDENT, ensure_ascii=False)

    tmp.replace(WRAPPED_PATH)  # atomic swap

def _new_user() -> dict:
    return {
        "username": None,
        "total_cmd_uses": 0,
        "total_kurus": 0,
        "first_cmd_use": None,
        "last_cmd_use": None,
        "first_kuru": None,
        "last_kuru": None,
        "commands": {},
        "kurus": {
            "kuru_counts": {t: 0 for t in KURU_TYPES},
            "by_type": {
                t: {"count": 0, "first_kuru": None, "last_kuru": None, "timestamps": []}
                for t in KURU_TYPES
            },
        },
    }

def _get_user(wrapped_data: dict, user_id: str, username: str, now: float) -> dict:
    year = str(datetime.fromtimestamp(now).year)
    users = wrapped_data.setdefault(year, {})

    user = users.get(user_id)
    if user is None:
        user = users[user_id] = _new_user()

    if username:  # always keep the latest username
        user["username"] = username

    return user

def _commit(mutator: Callable[[dict], None]) -> None:
    wrapped_data = load_wrapped_data()
    mutator(wrapped_data)
    save_wrapped_data(wrapped_data)

async def _update(mutator: Callable[[dict], None]) -> None:
    async with wrapped_lock:
        await asyncio.to_thread(_commit, mutator)

async def update_wrapped_data(command_type: str, user: discord.User) -> None:
    user_id = str(user.id)
    username = str(user.name)
    now = time.time()

    def mutate(wrapped_data: dict) -> None:
        user = _get_user(wrapped_data, user_id, username, now)

        cmd = user["commands"].get(command_type)
        if cmd is None:
            cmd = user["commands"][command_type] = {
                "total_cmd_uses": 0,
                "first_cmd_use": now,
                "last_cmd_use": now,
                "use_counts": [],
            }

        cmd["total_cmd_uses"] += 1
        cmd["last_cmd_use"] = now
        cmd["use_counts"].append(now)

        user["total_cmd_uses"] += 1
        user["first_cmd_use"] = user["first_cmd_use"] or now
        user["last_cmd_use"] = now

    await _update(mutate)
    print(f"Updated wrapped: command {command_type} | {username} ({user_id})")


async def update_kuru_data(kuru_types: Iterable[int], user: discord.User) -> None:
    kuru_types = [str(t) for t in kuru_types]

    invalid = [t for t in kuru_types if t not in KURU_TYPES]
    if invalid:
        raise ValueError(f"Invalid kuru type(s) {invalid}, expected 1-{len(KURU_TYPES)}")

    if not kuru_types:
        return

    user_id = str(user.id)
    username = str(user.name)
    now = time.time()

    def mutate(wrapped_data: dict) -> None:
        user = _get_user(wrapped_data, user_id, username, now)

        for t in kuru_types:
            by_type = user["kurus"]["by_type"][t]
            by_type["count"] += 1
            by_type["first_kuru"] = by_type["first_kuru"] or now
            by_type["last_kuru"] = now
            by_type["timestamps"].append(now)

            user["kurus"]["kuru_counts"][t] += 1
            user["total_kurus"] += 1

        user["first_kuru"] = user["first_kuru"] or now
        user["last_kuru"] = now

    await _update(mutate)
    print(f"Updated wrapped: kurus {kuru_types} | {username} ({user_id})")