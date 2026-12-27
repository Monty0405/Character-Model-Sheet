# Character Model Sheet

[繁體中文](README.zh-TW.md) · [Roadmap](docs/roadmap.md) · [MIT](LICENSE)

A Codex skill for turning an approved character design into a reference set for 3D modeling. Start with a front illustration or turnaround. Trace each garment, hair layer and attachment back to a design decision, then review the results in an offline viewer.

**v0.4.0 development snapshot** · [Setup and example](docs/quickstart.md) · [Skill instructions](skills/character-model-sheet/SKILL.md)

Available now: project ledger, asset versions, offline rotation, comparisons, annotations and JSON review import. Drawing requires a host image tool. Modeling exports and legacy migration remain planned.

## A typical project

1. Supply an approved design and any part-specific references. Clarify hidden construction with short choices and a few draft views.
2. Review a first pass covering the whole character. Mark a shoulder, compare two versions or flag a missing angle.
3. Select revisions and export a modeling package with images, stable IDs and unresolved questions. The full development package retains previous attempts.

For example, a cuff visible outside a sleeve could belong to a separate glove. Confirm ownership before drawing an exploded view. A modeling agent can then find both the approved decision and the matching image.

## Specification

- [Scope](docs/requirements.md) · [Workflow](docs/workflow.md) · [Generation and budgets](docs/generation-policy.md)
- [Architecture](docs/architecture.md) · [Data model](docs/data-model.md) · [Quality control](docs/quality-control.md)
- [Offline viewer](docs/viewer-specification.md) · [AI handoff](docs/ai-handoff.md) · [Acceptance tests](docs/testing.md)

See [Contributing](CONTRIBUTING.md) for review guidelines. Keep private character projects outside the repository.
