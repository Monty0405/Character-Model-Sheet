"""Character Model Sheet project manager. No network or image provider."""
import argparse
from collections import Counter
from contextlib import contextmanager
import json

import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import uuid

PRESETS = {"Lite": (25, 35, 45), "Standard": (50, 65, 85), "Detailed": (70, 80, 110)}
DIRS = dict(zip("reference body head face hair clothing accessories shoes expressions poses materials physics docs".split(),
                "00_Reference 01_Fullbody 02_Head 03_Facial_Details 04_Hair 05_Clothing 06_Accessories 07_Footwear 08_Expressions 09_Poses 10_Materials 11_Physics 12_Documentation".split()))
DATA = "90_Data"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_id(s):
    return isinstance(s, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,70}", s)


def inside(root, path):
    p = root / path
    require(not Path(path).is_absolute() and ".." not in Path(path).parts
            and p.resolve().is_relative_to(root), "Unsafe project path")
    return p


def read(file):
    return json.loads(Path(file).read_text(encoding="utf-8-sig"))


def write(file, text):
    file.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=file.parent, delete=False) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(f.name, file)
    finally:
        Path(f.name).unlink(missing_ok=True)


@contextmanager
def lock(root):
    file = inside(root, DATA + "/project.lock")
    file.parent.mkdir(parents=True, exist_ok=True)
    with file.open("a+b") as f:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        yield  # closing releases the lock, including after process exit


def save(root, d):
    # One authoritative snapshot makes reservations and asset updates atomic.
    def put(name, payload):
        write(inside(root, DATA + "/" + name + ".json"),
              json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    put("project", d)
    for name, keys in {
        "character": "phase round mode limits preset",
        "design_decisions": "decisions jobs requirements",
        "generation_ledger": "events pending extensions",
        "review_feedback": "reviews",
        "revision_history": "changes",
        "asset_manifest": "assets",
        "quality_report": "requirements"
    }.items():
        payload = {k: d[k] for k in keys.split()}
        if name == "quality_report":
            payload.update(status(d))
        put(name, dict(schema_version=1, character_id=d["character_id"], **payload))


def active(d):
    return {a["id"]: a for a in d["assets"] if a["current"]}


def status(d):
    used = sum(e["type"] == "output" for e in d["events"])
    extra = sum(e["count"] for e in d["extensions"])
    available = 110 + extra - used - len(d["pending"])
    ok = {k for k, a in active(d).items() if a["grade"] in "SAB" and not a.get("flag")}
    missing = sorted(set(d["requirements"]) - ok)
    return dict(character=d["character_id"], phase=d["phase"], round=d["round"],
                lifetime_used=used, remaining=available, pending=d["pending"],
                allowed_now=min(available, d["limits"][2] + extra - used - len(d["pending"])),
                target=d["limits"][:2], accepted=sum(a["id"] in ok and a["origin"] == "generated"
                and a["current"] for a in d["assets"]), missing=missing,
                grades=dict(Counter(a["grade"] for a in d["assets"])),
                coverage=1 - len(missing)/len(d["requirements"]) if d["requirements"] else None)


def metadata(m):
    require(isinstance(m, dict) and all(isinstance(m.get(k), str) and m[k].strip()
            for k in ("title", "category", "description", "group")), "Incomplete metadata")
    require(m["category"] in DIRS and type(m.get("detail", 0)) is int, "Invalid category/detail")
    require(m.get("angle") is None or (type(m["angle"]) is int and 0 <= m["angle"] < 360),
            "Use angle only for horizontal views")
    for k in ("notes", "physics", "sources", "related"):
        require(isinstance(m.get(k, []), list) and all(isinstance(x, str) for x in m.get(k, [])), k)
    return {k: m[k] for k in ("category", "title", "description", "group", "angle", "detail",
                              "notes", "physics", "sources", "related") if k in m}


def add(root, d, key, args, origin):
    require(valid_id(key), "Invalid ID")
    if origin == "source":
        require(not any(a["id"] == key for a in d["assets"]) and key not in d["pending"].values(),
                "Source ID must be unique")
    raw = read(args.meta)
    m = metadata(raw)
    file = Path(args.image)
    ext = file.suffix.lower()
    require(ext in (".png", ".webp", ".jpg", ".jpeg") and file.is_file(), "Expected raster image")
    with file.open("rb") as f:
        sig = f.read(12)
    require(sig.startswith({".png": b"\x89PNG\r\n\x1a\n", ".webp": b"RIFF",
            ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff"}[ext])
            and (ext != ".webp" or sig[8:] == b"WEBP"), "Invalid image header")
    old = active(d).get(key)
    require(not old or (origin == "generated" and old["origin"] != "source" and old["grade"] != "S"),
            "Protected ID")
    version = 1 + sum(a["id"] == key for a in d["assets"])
    label = re.sub(r"[^\w-]", "_", str(raw.get("label", m["title"])))[:42]
    grade = args.grade
    current = grade in "AB" or (not old and grade == "C")
    folder = "99_Rejected" if grade == "D" else DIRS[m["category"]]
    path = f"{folder}/{key}_{label}_v{version:02}{ext}"
    target = inside(root, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with file.open("rb") as src, target.open("xb") as dst:
        shutil.copyfileobj(src, dst)
    if old and current:
        old["current"] = False
        old["archive"] = "98_Superseded"
        d["changes"].append(dict(id=key, previous=old["version"], version=version, reason=args.reason))
    item = dict(m, id=key, version=version, path=path, origin=origin, grade=grade,
                current=current, reason=args.reason)
    d["assets"].append(item)
    return item


def archive(root, d):
    # Copy before committing paths so a failed write cannot lose the only copy.
    moved = []
    for a in d["assets"]:
        dest = "99_Rejected" if a["grade"] == "D" else a.get("archive")
        if dest and not a["path"].startswith(dest + "/"):
            source = inside(root, a["path"])
            path = dest + "/" + source.name
            target = inside(root, path)
            if not target.exists():
                with source.open("rb") as src, target.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
            require(source.read_bytes() == target.read_bytes(), "Archive collision")
            a["path"] = path
            moved.append(source)
    save(root, d)
    for file in moved:
        file.unlink()


def run(root, args):
    cmd = args.command
    state = inside(root, DATA + "/project.json")
    if cmd == "init":
        require(valid_id(args.id) and not state.exists(), "Invalid ID or project already exists")
        require(not any(p for p in root.rglob("*") if p.name != "project.lock" and p.is_file()),
                "Use an empty root. Reconcile legacy history before generation.")
        limits = args.custom or PRESETS[args.preset]
        require(0 <= limits[0] <= limits[1] <= limits[2] <= 110, "Invalid preset")
        for folder in [*DIRS.values(), "98_Superseded", "99_Rejected"]:
            inside(root, folder).mkdir(exist_ok=True)
        d = dict(schema_version=1, character_id=args.id, phase="planning", round=1,
                 mode=args.mode, preset="Custom" if args.custom else args.preset, limits=limits,
                 assets=[], events=[], extensions=[], reviews=[], changes=[], pending={},
                 requirements=[], decisions=[], jobs={})
        save(root, d)
        return status(d)
    d = read(state)
    require(d["schema_version"] == 1, "Incompatible schema")
    result = None
    if cmd == "status":
        return status(d)
    if cmd == "validate":
        seen = set()
        for a in d["assets"]:
            metadata(a)
            pair = a["id"], a["version"]
            require(pair not in seen and inside(root, a["path"]).is_file(), "Duplicate or missing asset")
            seen.add(pair)
        require(len(active(d)) == sum(a["current"] for a in d["assets"]), "Multiple active versions")
        require(status(d)["remaining"] >= 0, "Budget mismatch")
        return status(d)
    if cmd == "plan":
        p = read(args.file)
        ids = p["requirements"]
        require(isinstance(ids, list) and ids and all(map(valid_id, ids)) and len(set(ids)) == len(ids),
                "Expected unique requirement IDs")
        require(isinstance(p["decisions"], list) and all(isinstance(x, dict) for x in p["decisions"])
                and isinstance(p.get("jobs", {}), dict), "Invalid plan")
        require(not d["pending"] and d["phase"] in ("planning", "review"), "Plan locked")
        d.update(requirements=ids, decisions=p["decisions"], jobs=p.get("jobs", {}))
    elif cmd == "register":
        result = add(root, d, args.id, args, "source")
    elif cmd == "begin":
        require(not any(x.get("state") == "unresolved" for x in d["decisions"]), "Unresolved decisions")
        require(d["phase"] == "planning" and d["requirements"] and active(d)
                and d["mode"] != "review", "Need source, plan and production mode")
        d["phase"] = "drafts" if args.drafts else "production"
    elif cmd == "approve-drafts":
        require(d["phase"] == "drafts" and not d["pending"] and status(d)["accepted"], "Need drafts")
        d["phase"] = "production"
    elif cmd == "reserve":
        key = args.id
        require(d["phase"] in ("drafts", "production") and d["mode"] != "review", "Generation paused")
        require(key in d["requirements"] and (d["round"] == 1 or key in d["selected"]), "Unselected ID")
        prior = active(d).get(key)
        require(not prior or (prior["grade"] != "S" and prior["origin"] != "source"), "Protected ID")
        require(key not in d["pending"].values(), "Already reserved")
        require(sum(e["type"] == "reserve" and e["id"] == key for e in d["events"]) < 5, "Attempt limit")
        require(status(d)["allowed_now"] > (1 if d["round"] == 1 else 0), "Budget or round holdback")
        token = uuid.uuid4().hex
        d["pending"][token] = key
        d["events"].append(dict(type="reserve", token=token, id=key, round=d["round"]))
        result = dict(token=token, id=key)
    elif cmd in ("record", "cancel"):
        key = d["pending"].pop(args.token)
        event = dict(id=key, token=args.token, round=d["round"], type="cancel")
        if cmd == "record":
            item = add(root, d, key, args, "generated")
            event.update(type="output", version=item["version"])
        d["events"].append(event)
    elif cmd == "finish-round":
        require(d["phase"] == "production" and not d["pending"], "Finish pending calls first")
        d["phase"] = "review"
    elif cmd == "resume":
        require(not any(x.get("state") == "unresolved" for x in d["decisions"]), "Unresolved decisions")
        require(d["phase"] == "review" and set(args.items) <= set(d["requirements"]), "Invalid selection")
        d.update(phase="production", round=d["round"] + 1, mode=args.mode, selected=args.items)
    elif cmd == "extend":
        require(args.count > 0 and args.reason.strip(), "Need positive count and reason")
        d["extensions"].append(dict(count=args.count, reason=args.reason))
    elif cmd == "build":
        from viewer import build
        return build(root, d, args.others)
    elif cmd == "import-review":
        require(not d["pending"], "Reconcile pending images first")
        from feedback import apply
        apply(d, read(args.file))
    archive(root, d)
    return result or status(d)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init plan register begin approve-drafts reserve record cancel finish-round "
                 "resume extend validate status build import-review").split():
        p = commands.add_parser(name)
        if name in ("init", "register", "reserve"):
            p.add_argument("id")
        if name == "init":
            p.add_argument("--mode", choices=["create", "review"], default="create")
            p.add_argument("--preset", choices=PRESETS, default="Standard")
            p.add_argument("--custom", nargs=3, type=int, metavar=("LOW", "HIGH", "LIMIT"))
        if name in ("plan", "import-review"):
            p.add_argument("file")
        if name in ("record", "cancel"):
            p.add_argument("token")
        if name in ("register", "record"):
            p.add_argument("image")
            p.add_argument("meta")
            p.add_argument("--grade", choices=list("ABCD"), default="A", required=name == "record")
            p.add_argument("--reason", default="")
        if name == "register":
            p.add_argument("--source", action="store_true", required=True)
        if name in ("begin", "approve-drafts", "cancel", "resume", "extend"):
            p.add_argument("--confirmed", action="store_true", required=True)
        if name == "begin":
            p.add_argument("--drafts", action="store_true")
        if name == "resume":
            p.add_argument("--items", nargs="+", required=True)
            p.add_argument("--mode", required=True, choices=["revise", "expand"])
        if name == "extend":
            p.add_argument("count", type=int)
            p.add_argument("reason")
        if name == "build":
            p.add_argument("others", nargs="*")
    args = parser.parse_args(argv)
    root = args.project.resolve()
    require(args.command == "init" or (root / DATA / "project.json").is_file(), "Missing project")
    with lock(root):
        return run(root, args)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=True))
    except (ValueError, KeyError, OSError, TypeError) as error:
        sys.exit("cms: " + str(error))
