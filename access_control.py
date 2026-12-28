import json
import os

OWNER_ID = int(os.getenv("OWNER_ID", "6655006101"))
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "itachi_0222").lstrip("@").lower()
DATA_FILE = "access_control.json"


def _load():
    if not os.path.exists(DATA_FILE):
        return {"admins": [], "banned": []}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception:
        return {"admins": [], "banned": []}
    return {
        "admins": sorted({int(x) for x in raw.get("admins", [])}),
        "banned": sorted({int(x) for x in raw.get("banned", [])}),
    }


def _save(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def is_owner(user_id: int, username: str | None = None) -> bool:
    uid = int(user_id)
    if OWNER_ID != 0 and uid == OWNER_ID:
        return True
    if username and OWNER_USERNAME and username.lstrip("@").lower() == OWNER_USERNAME:
        return True
    return False


def is_admin(user_id: int, username: str | None = None) -> bool:
    uid = int(user_id)
    if is_owner(uid, username):
        return True
    data = _load()
    return uid in data["admins"]


def is_banned(user_id: int) -> bool:
    data = _load()
    return int(user_id) in data["banned"]


def can_use_bot(user_id: int, username: str | None = None) -> bool:
    uid = int(user_id)
    if is_owner(uid, username):
        return True
    if is_banned(uid):
        return False
    return uid in _load()["admins"]


def add_admin(actor_id: int, target_id: int, actor_username: str | None = None) -> str:
    if not is_owner(actor_id, actor_username):
        return "Sirf Owner admin add kar sakta hai."
    tid = int(target_id)
    data = _load()
    if tid in data["banned"]:
        data["banned"].remove(tid)
    if tid not in data["admins"]:
        data["admins"].append(tid)
    _save(data)
    return f"Admin added: {tid}"


def ban_user(actor_id: int, target_id: int | None = None, actor_username: str | None = None) -> str:
    uid = int(actor_id)
    data = _load()
    if not is_admin(uid, actor_username):
        return "Permission denied."

    msg = ""
    if target_id is not None:
        tid = int(target_id)
        if OWNER_ID != 0 and tid == OWNER_ID:
            msg = "Owner ko ban nahi kar sakte.\n"
        else:
            if tid in data["admins"]:
                data["admins"].remove(tid)
            if tid not in data["banned"]:
                data["banned"].append(tid)
            _save(data)
            msg = f"User banned: {tid}\n"

    if not data["banned"]:
        return msg + "Banned users list: Khali hai."
    lines = "\n".join(f"- {x}" for x in data["banned"])
    return f"{msg}Banned users:\n{lines}"
