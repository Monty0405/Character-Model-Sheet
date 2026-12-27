# Working with the CLI

Use python scripts/cms.py PROJECT COMMAND [arguments] from this skill. See --help for arguments. Use a separate project outside the skill tree. Read status before every session. Editing the JSON by hand bypasses safeguards.

1. init ID --mode create --preset Standard for new work. plan PLAN.json records requirements and decisions. register ID IMAGE META.json --source adds user material at no generation cost. Ask the user to designate S via review.
2. After structural confirmation, begin --confirmed. For front-only input use begin --confirmed --drafts, make draft reservations, and approve-drafts --confirmed after user review.
3. reserve ID prints a token. Pass that token to record TOKEN IMAGE META.json --grade A (or B/C/D). A returned but unusable image is D. Use cancel TOKEN --confirmed only after verifying no output exists. Leave ambiguous calls reserved.
4. finish-round, then build. Share index.html. Wait for human feedback. import-review FILE.json validates the exported changes. Use resume --confirmed --mode revise --items ID ... only for user-selected work. Use expand for additional coverage.
5. status reports lifetime counts. extend COUNT REASON --confirmed requires explicit user authorization. Never approve on behalf of the user. Use build with multiple project arguments after the command for an overview.

Plan JSON has requirements (an array of stable item IDs), decisions (an array of objects), and optional jobs (an object keyed by ID). Use the same item ID across retries and revisions.
Metadata JSON requires title, category, group and description. Include angle for horizontal views, detail for hierarchy order, and notes, physics, sources and related as arrays of strings. Use descriptive Chinese filenames via label. Keep input text plain.
