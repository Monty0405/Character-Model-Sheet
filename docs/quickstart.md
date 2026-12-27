# Quickstart · 快速開始

Use Python 3.10+ and a modern desktop browser. Copy the whole `skills/character-model-sheet` directory to your project's `.agents/skills/` and open a new Codex session. Ask `$character-model-sheet` to review an approved design or create a new reference set. Use one private directory per character. This development build does not reconstruct legacy ledgers.

將整個 `skills/character-model-sheet` 複製到專案的 `.agents/skills/` 下方。重新開啟 Codex，以 `$character-model-sheet` 指定建立、補充、審查或修正。每個角色獨立保存。既有角色請沿用帳本。沒有帳本的舊專案先做唯讀盤點。

## First offline review · 離線審查

Run from the skill folder. Replace paths with a private directory and your own approved image. Put this metadata in `meta.json` beside the image. Use a different stable ID for each reference. The angle is measured toward character left. Omit it for details.

從 Skill 目錄執行。把路徑換成倉庫外的私人目錄，準備定案圖片及以下 meta.json。不同視角使用不同 ID、相同 group。局部細節省略 angle，以 detail 由小到大排序。

```json
{"title":"正面","category":"body","group":"turn","angle":0,"detail":0,
 "description":"Full body, neutral pose","notes":["Check cuff overlap"],
 "physics":[],"sources":["Original"],"related":[]}
```

```sh
python scripts/cms.py ../../private/demo init Demo --mode review
python scripts/cms.py ../../private/demo register Demo_FB_000 ../../private/front.png ../../private/meta.json --source
python scripts/cms.py ../../private/demo validate
python scripts/cms.py ../../private/demo build
```

Open index.html. Use arrows or drag to rotate. Wheel to zoom, drag to pan, Fit to reset. Choose point or rect and click or drag on the image. Enter the note before marking. Select a decision and export JSON for the current character. Keep a copy before rebuilding. Local browser storage is best effort.

開啟 index.html，方向鍵或水平拖曳切換角度，滾輪放大後拖曳平移。先寫備註，再選 point 點選或 rect 框選。選擇審查動作，按 Export JSON。每次匯出目前角色，重建前請保留回饋檔。將下載的 JSON 路徑代入下方。

```sh
python scripts/cms.py ../../private/demo import-review ../../private/Demo_review_feedback.json
python scripts/cms.py ../../private/demo build
```

Use `build OTHER_PROJECT ...` to also create overview.html in the first project. Move sibling projects together. Input categories: reference, body, head, face, hair, clothing, accessories, shoes, expressions, poses, materials, physics. Keep 90_Data/project.json with its images. It is authoritative. Other JSON indexes are derived snapshots.

多角色可在 build 後附加其他角色目錄，第一個目錄會產生 overview.html。搬移時保留相對路徑。請保留 90_Data/project.json 主檔與圖片，其餘 JSON 是衍生索引。

## Production · 正式製作

For a new character use `init Demo --mode create --preset Detailed` instead of review. See [operations](../skills/character-model-sheet/references/operations.md). Start a plan from this minimal shape and list all intended IDs before confirmation.

新角色可用 create 模式及 Detailed 預算。依照[操作順序](../skills/character-model-sheet/references/operations.md)先列出所有項目，結構確認後才 begin。每次生圖前保留額度，產出後登記。以下只示範資料格式。

```json
{"requirements":["Demo_HD_000"],"decisions":[{"state":"confirmed","part":"head","value":"Neutral pose"}],"jobs":{}}
```

## Tests

From the repository root run `python -m unittest discover -s tests -v`. Node 20+ runs the synthetic UI harness. Optionally set CMS_BROWSER to a Chromium executable for a real headless smoke test. No real artwork or generator calls are needed.
