# CLAUDE.md — Claude entry for EPISTEME

Read `GOVERNANCE.md`, `AGENTS.md`, `STRATEGY_P77_CURRENT.md`, then
`workflow/WORKFLOW_FROM_ZERO.md` before substantive work. This file does not
replace them; the latest user direction wins.

## 1. Where this lab stands
- P77 identity review is ACTIVE; the standalone S-BIAD602 causal case is PAUSED;
  P78 and PAPER are HOLD; independent novelty is NOT CERTIFIED.
- Latest scientific work is W74 (2026-12-31). The GigaScience artifact audit is
  the restart target: read `workflow/RESTART_GIGASCIENCE_AUDIT.md` (15 open
  evidence categories: F7/A5/B3 after W70 closed B10/B11 and W74 closed A10;
  W71 reconciled the GEO workbook cells and fingerprinted Appendix C; W72
  replicated that fingerprint from the committed W55 receipt with 0.0 delta;
  W73 checked the B04-B06 PNNL landings without bytes; W74 reproduced Table 4
  8/8 from the Zenodo v1 files under the authors' not-unique multi-term rule).
- Authority: Notion P77 ledger = meaning; Google Drive = original bytes;
  GitHub = human-authored research record.

## 2. What a session does
- Read `workflow/WORKFLOW_FROM_ZERO.md`. Take ONE role (Scout, Verifier,
  Adversary, Editor) and ONE work item from the 15-item register or
  `workflow/INCUBATION_LEDGER.md`.
- Each session produces at least one real artifact (report, receipt, fixed
  failing/HOLD test, or manuscript section). "No new commits" is not a stopping
  reason; if nothing is executable, record why and name one user action.
- End with the six-line report in WORKFLOW_FROM_ZERO.md section 8.2.

## 3. Evidence gates
- New or changed numbers need: input hash, run command, test counts
  (pass/fail/skip), receipt path, and a negative control.
- Use only the labels in WORKFLOW_FROM_ZERO.md section 4. Never write fraud,
  manipulation or false results; write "discrepancy not explained by rounding,
  conditional on ...".
- Never call a same-session or same-model review independent.
- Do not overwrite past W reports; a correction is a new report.

## 4. Knowledge inbox and literature
- Follow the Knowledge inbox block in `AGENTS.md` before substantive work and
  when finishing (only if another project's next step would change).
- Missing literature goes only to the Google Doc `00_MISSING_LITERATURE`:
  re-read, append at the end with continuous numbering, pass
  `writeControl.requiredRevisionId`, read back. No Docs connector -> write
  "Ledger pending" in the report. No parallel `MISSING_LITERATURE.md`.
- Study notes: search the Research OS Paper Study Library first and extend an
  existing note; PARTIAL unless the whole source was read.

## 5. Git and exchange
- Author and committer: `WhoSia <71053804+WhoSia@users.noreply.github.com>`.
  No co-author or AI attribution trailer, even if a tool asks for one.
- GOVERNANCE.md G-001: GitHub Actions stays read-only; no bot commits.
- Small commits, English subjects ("W69: ..."); never force-push or rewrite
  history.
- Owner authorization for agent commits to `main` is not recorded yet. Until
  the user states it, keep work on a local branch (`agent/<topic>-<YYYYMMDD>`)
  and put `git format-patch` output in the exchange folder.
- Exchange files: Drive `My Drive/EPISTEME/AGENT_EXCHANGE/`, immutable add-only,
  name `EPISTEME_[topic]_[YYYYMMDD-HHMMSS-UTC]_[claude|gpt|pickle].md`.
  Never use suffix claude or gpt for a file you did not author in that role.
- Submission, author names and contact with the original paper's authors are
  the user's acts; an agent prepares drafts and checklists only.
