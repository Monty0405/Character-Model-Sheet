# Character Model Sheet｜角色美術設定集

[English](README.md) · [開發路線](docs/roadmap.md) · [MIT 授權](LICENSE)

這個 Codex Skill 的目標是把已定案的角色原畫或多視圖整理成可交給 3D 建模人員與 AI 的設定集。每張圖都能追溯設計依據，使用者可以在離線瀏覽器中比較角度、標記問題、指定正式基準。

**v0.4.0 開發版** · [安裝及操作範例](docs/quickstart.md) · [Skill 指令](skills/character-model-sheet/SKILL.md)

支援額度、版本、離線旋轉、圖片比較、人工標記及 JSON 匯入。生圖依賴執行環境的工具。自動匯出建模包與舊資料夾遷移仍在規劃中。

## 預計使用流程

1. 提供原圖及局部參考，先回答隱藏結構的問題，再用少量草圖確認輪廓。
2. 第一輪先涵蓋全身與主要部件，完成後停下來讓你檢查。可圈選問題、比較版本或指定基準圖。
3. 選擇修正範圍，取得完整開發版與精簡建模交付版。前者保留歷史紀錄，後者列出可用參考與未解事項。

例如袖口外露的布料可能屬於另一隻手套。先確認歸屬，拆解圖與建模文件才能採用一致的分件方式。

## 規格索引

- [功能邊界](docs/requirements.md) · [工作流程](docs/workflow.md) · [生圖與額度](docs/generation-policy.md)
- [架構](docs/architecture.md) · [資料模型](docs/data-model.md) · [品質管理](docs/quality-control.md)
- [離線瀏覽器](docs/viewer-specification.md) · [AI 交接](docs/ai-handoff.md) · [驗收測試](docs/testing.md)

參與開發前請閱讀[貢獻指南](CONTRIBUTING.md)。私人角色專案請保存在倉庫外。
