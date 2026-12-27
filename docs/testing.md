# Acceptance plan

These scenarios define future tests. Use synthetic data only.

| Given | Action | Expected result |
|---|---|---|
| 109 historical outputs | Two simultaneous requests for one image | At most one reservation succeeds |
| 110 outputs | Archive one, restart and request another | Block until explicit extension |
| A at 110, B at 15 | Request B output | B can proceed independently |
| Unknown legacy count | Import old folders | Originals unchanged, generation paused |
| Round one complete | Resume without feedback or direction | Review remains open, no generation |
| Five failed attempts | Restart same job | No sixth attempt |
| Protected S reference | Change design | Impact list, no automatic replacement |
| Review mode | Run complete audit | Zero provider calls for generation |
| Eight views plus top | Press right eight times | Return to front without top |
| Zoomed rectangle | Export and import twice | One correctly placed annotation |
| Old revision or unsafe path | Import feedback | Reject without modifying project |
| Moved offline export | Open both entry points | Links resolve without network |
| Modeling export | Inspect files | No rejected images or private paths |

## 繁中

驗收涵蓋跨對話額度、角色隔離、第一輪暫停、重試限制、S 級保護、旋轉順序、回饋重匯與離線交付。此表是待實作案例。
