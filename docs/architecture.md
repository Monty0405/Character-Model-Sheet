# Architecture

Planned package root: skills/character-model-sheet/. SKILL.md routes modes to focused references. agents/openai.yaml stores Codex metadata. scripts/ contains Python utilities. schemas/ defines versioned contracts. assets/viewer/ holds the shared offline template.

Codex interprets images, asks questions, generates and evaluates art. Python owns inventory, reservations, validation, review import and export. The browser reads a snapshot and exports feedback. Markdown and HTML derive from the same structured records.

Keep the filesystem layer portable with Python standard library tools and UTF-8 relative paths. Write under a selected project root. Reject absolute paths, traversal and escaping symlinks. Stage writes before replacing generated indexes. Lock budget transactions per character. Recover interrupted reservations before another generation.

No telemetry or automatic upload. Keep private inputs outside the source repository. Introduce optional dependencies only with documented fallback behavior.

## 繁中

Codex 負責判讀與生成，Python 負責檔案、額度和驗證。共用離線模板讀取資料快照，匯出回饋。資料採 UTF-8 相對路徑，鎖定每位角色的額度交易，避免中斷或平行操作重複扣款。
