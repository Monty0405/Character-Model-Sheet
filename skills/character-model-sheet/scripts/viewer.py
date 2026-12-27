"""Pack static HTML with inline JSON and sibling image paths."""
import json
import os
from pathlib import Path
from urllib.parse import quote

from cms import DATA, read, inside, require, status, write

TEMPLATE = Path(__file__).resolve().parents[1]/"assets/viewer"


def snapshot(base, folder, d):
    items = []
    for a in d["assets"]:
        image = inside(folder, a["path"])
        require(image.is_file(), "Missing " + a["path"])
        relative = os.path.relpath(image, base).replace(os.sep, "/")
        items.append(dict(a, url=quote(relative, safe="/")))
    return dict(status(d), items=items, reviews=d["reviews"])


def render(data):
    def asset(name):
        return (TEMPLATE/name).read_text(encoding="utf8")
    page = asset("index.html").replace("/*STYLE*/", asset("style.css"))
    page = page.replace("/*APP*/", asset("app.js") + "\n" + asset("review.js"))
    return page.replace("/*DATA*/", json.dumps(data, ensure_ascii=True).replace("<", "\\u003c"))


def build(root, d, others):
    data = [snapshot(root, root, d)]
    for entry in others:
        folder = Path(entry).resolve()
        state = read(inside(folder, DATA + "/project.json"))
        require(state["character_id"] not in [x["character"] for x in data], "Duplicate character")
        data.append(snapshot(root, folder, state))
    write(root/"index.html", render(data[:1]))
    if others:
        write(root/"overview.html", render(data))
    return dict(viewer=str(root/"index.html"), characters=len(data))
