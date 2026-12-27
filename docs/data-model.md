# Data contracts

Import by copying into a separate standardized project. Preserve source paths in private provenance only. Use fixed top-level folders and component-specific subfolders.

```text
00_Reference  01_Fullbody  02_Head  03_Facial_Details
04_Hair  05_Clothing  06_Accessories  07_Footwear
08_Expressions  09_Poses  10_Materials  11_Physics
12_Documentation  90_Data  98_Superseded  99_Rejected
```

Example filename: K_CL_003_外套背面_v02.png. Keep K_CL_003 stable across revisions. The pair (asset_id, version) is unique. Never reuse a version.

All JSON documents in 90_Data carry schema_version and character_id.

| File | Required payload |
|---|---|
| character.json | Display name, language, preset, workflow state, round |
| design_decisions.json | Decision ID, part, state, source IDs, value, dependencies |
| asset_manifest.json | ID, version, relative path, origin, category, component, group, angle, detail order, title, description, modeling notes, physics, sources, related IDs, grade, status |
| generation_ledger.json | Base cap, approvals, immutable events with event ID, attempt ID, round, output ID and reservation state |
| review_feedback.json | Review ID, asset ID and version, action, note, normalized annotations |
| quality_report.json | Required checks, results, unresolved issues, coverage by part |
| revision_history.json | Old and new versions, reason, decision IDs, time |

Reconcile imported records by provenance and output ID. A matching file hash suggests duplicate files but cannot prove two generation events were identical. Never infer missing history from a folder count. Ask for the historical total before spending if it cannot be verified.

## 繁中

匯入時建立標準化副本。識別碼固定、版本遞增。已取代與錯誤圖片分開封存。歷史額度無法確認時先詢問，避免用現存檔案數代替生成紀錄。
