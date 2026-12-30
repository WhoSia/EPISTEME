# EPISTEME agent rules

## Operating workflow

Read `workflow/WORKFLOW_FROM_ZERO.md` (roles, session contract, evidence gates)
and `workflow/RESTART_GIGASCIENCE_AUDIT.md` (18-item register) before
substantive work. `workflow/PAPER_INCUBATION_PIPELINE.md` holds the prototype
kill gates. These are procedure documents; GOVERNANCE.md and this file bind.

## Owner corrections that bind alongside the workflow
- Argue first, cite as ground: EPISTEME is not a meta-analysis. State our own claim and put pressure on it; papers are attacked and borrowed from, not authority (owner, 2026-09-19).
- Names carry no ceremony: no "Protocol Freeze"-style wording in a stage name (owner, 2026-09-19). Use the P-number and a plain descriptive name.
- A failed or incomplete run is never re-run on its old commit SHA; make a new commit and a new run (owner, 2026-09-19).
- Keep only active code in `src`; retire superseded files to Drive with a backlink (owner, 2026-10-08).
- Read sources as if you do not know them: a transformer over-reads and mistakes skimming for knowing (owner, 2026-09-18). Read fully, keep the reading record, label PARTIAL when partial.

## Code defaults (owner direction, 2026-12-25)
- Lazy-senior reuse first: prefer existing repo code, the standard library and an already-installed dependency before writing a new helper, wrapper or abstraction. Delete unused helpers instead of keeping them "for later". No speculative frameworks or config layers.
- Keep it safe: boundary validation, error handling, security boundaries and small tests stay mandatory; "lazy" never means skipping checks.
- Native speed only where measured: rewrite a path in Rust (or another native language) only when profiling shows it is the hot path, and record the measured before/after numbers in the receipt. No full rewrite by language taste.
- Entrypoints for the measured kernels and receipt console: `crates/episteme-kernels/` (Rust std-only; `cargo test --offline --manifest-path crates/episteme-kernels/Cargo.toml`; `EPISTEME_KERNELS=0` forces the pure-Python path, `EPISTEME_KERNELS_LIB` overrides discovery) and `console/` (TypeScript strict receipt validator/report; `node console/dist/src/cli.js`); benchmark receipts are `analysis/episteme_kernels_profile_1c39a0e_20261231.csv` and `analysis/episteme_kernels_speedup_20261231.csv`.

## Scope and upkeep (owner, 2026-12-25)

- Author and committer are both `WhoSia <71053804+WhoSia@users.noreply.github.com>`, with no co-author or attribution trailer. No commits from GitHub Actions or bots.
- After each commit run `git log -1 --format='%an <%ae> | %cn <%ce>%n%B'` and check identity and trailers. Fetch before pushing, push fast-forward only, and never rewrite history without the owner's approval.
- `README.md` holds the current state only. Replace the status text instead of stacking dated entries on top; history lives in Git, Drive and Notion.
- Extend an existing experiment or document before adding one. Actively work at most three lines at once; park one with a one-line reason before opening another.
- Before a run meant to confirm something, commit the question, the method and the result that would refute it. Report failed and negative runs next to successful ones.
- Handing work to another model: in the lab's Notion page, newest at the bottom, write sender, receiver, time, base commit and numbered requests. Re-read the page and fetch before saying what the other side did or did not do.

## Knowledge inbox

Shared by every AI working here (GPT and Claude). Chat memory does not carry over between sessions or providers; these pages do.

- Before substantive research: read the open list (「미처리 목록」) at the top of the Notion page "Research Telegram — Cross-Lab Knowledge Dispatch & Inbox". For each entry addressed to EPISTEME, read its source, record ACK, APPLIED (with an evidence link), DEFERRED or REJECTED (with a reason) under the telegram, and remove its line from the list. Also read this project's rows in the Paper Study Notes view 「연결 대기」 (view-mode query), judge each, record a one-line judgment in its 「연결 메모」 (if it changes the next step, apply it and add this project to 「관련 연구」), then remove this project's name from 「연결 대기」.
- Before reading a paper: search "Research OS — Paper Study Library" for an existing note and extend it instead of starting a new one.
- When finishing: if a result, counterexample, correction or method would change another project's next step, append a telegram (`RT-YYYYMMDD-NNN`, following the rules on that page) and add its line to the open list. Otherwise send no telegram: if a study note or result touches another project without changing its next step, set 「연결 대기」 to that project on the study note with a one-line 「연결 메모」. Never leave a cross-project link only in a chat report.
- Without Notion access, write "Inbox unchecked" in the report.

## Cross-agent harness pointers (`WhoSia/dispatch-hub`, `pickle_only: false`)
- Task routing: `WhoSia/dispatch-hub@f739865` `rules/HARNESS_INDEX.json` (sha256 `933bbff2723582794c01beba145f1135632d699b41fd15e7db4f6cf3351f6c9b`) and its `AGENTS.md`; read only the rule slice the index names for the task type. Harness Pack v3/v4 rule files declare `pickle_only: false` and `agent_compatibility`.
- Zero-token knowledge loop before substantive research: `node tools/knowledge_query.mjs --lab EPISTEME` and `--ledger` (Node >= 20, stdlib only, 800-token cap).
- These are cross-agent pointers only and do not override this repository's contract (`GOVERNANCE.md`, `AGENTS.md`, `CLAUDE.md`, `workflow/WORKFLOW_FROM_ZERO.md`, `STRATEGY_P77_CURRENT.md`).

## Anti-Drift & Lean Context (H33)
- Pin at start (immutable across compactions): write 3–5 lines once — `GOAL` (exact user outcome), `KEEP/BAN` (hard constraints & exact IDs/terms), `VERIFY` (done criteria) — never paraphrase from summary memory; re-read the pinned block after any compaction/long gap.
- Log short, pointer-first: ≤1 line per step (`fact + ID/path/commit/hash + delta`); no prose recaps, pasted outputs, or stacked history (details live in Git/Drive/receipt).
- Read lean, preserve essence: load JSON/TOC/targeted diffs before full files; never trim hard constraints, exact numbers, or user prohibitions to save tokens.
