"""Validate an entire review before committing any user decisions."""
import math
from cms import active, require, valid_id


def validate_entry(entry, assets):
    require(isinstance(entry, dict) and valid_id(entry.get("review_id")), "Bad review ID")
    item = assets.get(entry["id"])
    require(item and type(entry["version"]) is int and item["version"] == entry["version"],
            "Stale or unknown asset")
    require(entry["action"] in ("pass", "baseline", "revise", "reject", "note"), "Unknown action")
    require(isinstance(entry["note"], str) and isinstance(entry["marks"], list), "Malformed feedback")
    for mark in entry["marks"]:
        require(isinstance(mark, dict) and mark.get("type") in ("point", "rect"), "Unknown mark")
        require(isinstance(mark.get("note", ""), str), "Invalid note")
        fields = ["x", "y"] + (["w", "h"] if mark["type"] == "rect" else [])
        for key in fields:
            n = mark[key]
            require(type(n) in (float, int) and math.isfinite(n) and 0 <= n <= 1, "Invalid coordinates")
        if mark["type"] == "rect":
            require(mark["w"] > 0 and mark["h"] > 0 and mark["x"]+mark["w"] <= 1.00000001
                    and mark["y"]+mark["h"] <= 1.00000001, "Invalid rectangle")
    if item["grade"] == "S":
        require(entry["action"] != "reject", "Resolve protected baseline with the user first")
    return item


def apply(d, payload):
    require(payload["schema_version"] == 1 and payload["character_id"] == d["character_id"]
            and isinstance(payload["entries"], list), "Wrong character or schema")
    seen = {e["review_id"]: e for e in d["reviews"]}
    assets = active(d)
    changes = []
    keys = set()
    for entry in payload["entries"]:
        rid = entry["review_id"]
        if rid in seen:
            require(seen[rid] == entry, "Conflicting review ID")
            continue
        item = validate_entry(entry, assets)
        require(item["id"] not in keys, "Multiple actions on same asset")
        keys.add(item["id"])
        seen[rid] = entry
        changes.append((item, entry))
    for item, entry in changes:
        action = entry["action"]
        if action == "reject":
            item.update(current=False, grade="D")
        elif action == "baseline":
            item.update(grade="S", flag=False)
        elif action == "revise":
            item["flag"] = True
        elif action == "pass":
            item["flag"] = False
            if item["grade"] == "C":
                item["grade"] = "B"
        d["reviews"].append(entry)
