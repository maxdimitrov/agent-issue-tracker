# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.14.1] - 2026-12-04

### Fixed

- **Jira task lists with links or inline code now store as real checkboxes.**
  The Atlassian MCP's markdown converter makes a checkbox list only when every
  item is plain text; any link or code span left bullets with literal `[x]`.
  The Jira backend now writes bodies that contain a task list as HTML, via the
  new stdlib-only `scripts/md_to_jira_html.py`. Skills still write markdown,
  and reads and comments are unchanged. This corrects 1.11.1's claim that an
  affected issue "gets real checkboxes on its next edit", which held only for
  plain-text items (#191).

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process". This release changes only the Jira
backend's body-write path (`create_issue` / `edit_body`) and adds
`scripts/md_to_jira_html.py`. No tag is pushed for 1.14.1: 1.13.0's PARTIAL
smokes 3, 9 and 10 still block tagging (the last tag is v1.12.0), so 1.14.1
ships as a version bump on `main`, as 1.13.0 and 1.14.0 did.

- **1, 3, 4, 8-10 — CARRIED FORWARD from 1.14.0**, with its PARTIAL and
  PENDING items still open. None of them touches the Jira write path.
- **2. Jira backend smoke — PARTIAL.** The `edit_body` HTML path was verified
  live on 2026-12-02 against a legacy epic index in a work Jira project: its
  38-item body (task lists with PR links and code spans) was converted with
  the script, written with `contentFormat: "html"`, and read back as markdown
  with every task line a real `- [ ]` / `- [x]` and the rest of the body
  unchanged. The five-issue `create_issue` flow was not re-run (it would
  file throwaway issues in a work project).
- **5. `/resume-initiative`, legacy shape — PARTIAL.** The same converted
  legacy index read back with its `## Status block` bold labels and
  `## Children` mirror lines (`- [x] <ref> — <title> — PR [#N](url)`) in the
  grammar the legacy reader parses. The evergreen shape is untouched and is
  carried forward.
- **6. Install path — PASS (isolated config dir, release branch).** Bare
  `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add
  https://github.com/outdoorsy/agent-issue-tracker.git#chore/release-1.14.1`
  and `claude plugin install agent-issue-tracker` both exit 0;
  `installed_plugins.json` records **1.14.1** at e25e5e5, and the installed
  `scripts/md_to_jira_html.py` converts a task item with a link and a code
  span into a checked task item.
- **7. Plugin loads enabled post-install — PASS for the CLI checks.** As in
  1.14.0, it showed `failed to load` until the `superpowers` dependency was
  installed from `claude-plugins-official`; then `claude plugin list` shows
  `enabled` at 1.14.1 and `claude plugin details` inventories Skills (19) and
  Hooks (2): SessionStart and Stop. PENDING as before (interactive session):
  the slash commands resolving in a fresh session opened on the install.

## [1.14.0] - 2026-11-17

### Added

- **`/new-tab --repo <repo>`** opens the tab in another repository's VS Code
  window: focused if open, opened first if not. The extension's URI has no
  folder parameter and lands in the focused window, so
  `scripts/open-session-tab.sh --repo <dir>` runs `code <dir>`, polls
  `code --status` until a window titled with the folder's name is listed,
  waits for the extension to load, and only then fires the URI. A window that
  never shows up gets no URI (new reason `window-not-ready`); a missing
  directory is `no-such-repo`. The JSON carries `repo`. Asked in words ("open
  a window in Trading with a prompt to fix X"), the agent writes a
  self-contained prompt. A bare `/new-tab` now opens a step the session said
  must run elsewhere in that repository instead of dropping it.

### Changed

- **`/new-tab` with no prompt** takes the next step the session itself
  named (a `/work-issue <ref>` it said is workable here, a resume note it
  wrote) instead of asking. It still asks when the session named several
  steps or none, and opens one tab; a step the session said must run in
  another repository opens there (`--repo`, above).

### Fixed

- **`scripts/git-sign.sh` broke local signature checks.** git also runs
  `gpg.ssh.program` for `git log --show-signature` and `git verify-commit`
  (`-Y find-principals`, `-Y verify`, `-Y check-novalidate`). On the
  service-account path the wrapper swapped that call's `-f` (the
  allowed-signers file) for the agent public key, so every check printed
  "invalid key" and "No principal matched". Only `-Y sign` is handled now;
  every other mode goes to `ssh-keygen` unchanged and never touches
  1Password.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process". This release changes `/new-tab`
(and `scripts/open-session-tab.sh`) and `scripts/git-sign.sh`, none of which
any smoke scenario covers, so smokes 1-5 and 8-10 are carried forward. No tag
is pushed for 1.14.0: 1.13.0's PARTIAL smokes 3, 9 and 10 still block
tagging (the last tag is v1.12.0), so 1.14.0 ships as a version bump on
`main`, as 1.13.0 did.

- **1-5, 8-10 — CARRIED FORWARD from 1.13.0**, with 1.13.0's PARTIAL and
  PENDING items (3, 7's slash-command check, 9, 10) still open.
- **6. Install path — PASS (isolated config dir, release branch).** Bare
  `CLAUDE_CONFIG_DIR` at a short path: `claude plugin marketplace add
  https://github.com/maxdimitrov/agent-issue-tracker.git#chore/release-1.14.0`
  and `claude plugin install agent-issue-tracker` both exit 0;
  `installed_plugins.json` records **1.14.0** at c6e8ce6.
- **7. Plugin loads enabled post-install — PASS for the CLI checks.** Right
  after install it showed `failed to load` (dependency
  `superpowers@claude-plugins-official` not installed, its marketplace added
  after the install); after `claude plugin install superpowers` (7.0.2),
  `claude plugin list` shows `enabled` at 1.14.0 and `claude plugin details`
  inventories Skills (19, `new-tab` among them) and Hooks (2): SessionStart
  and Stop. PENDING as in 1.13.0 (interactive session): the slash commands
  resolving in a fresh session opened on the install.
- **`/new-tab --repo`** (not a numbered smoke) — PASS, live on MAXPC:
  `--repo F:/Claude/Projects/keel` opened the keel window and the tab landed
  there with the prompt typed in, in about 17 s.

## [1.13.0] - 2026-10-22

### Added

- **Recurring mode for `/tracker-loop`** (#181, maxdimitrov/keel#14). A loop
  fired by Windows Task Scheduler passes `--cron-id "schtasks:<TaskName>"`;
  its record's budgets then count per window (`max_hours` long, back to back
  from `started`) instead of per lifetime. `max_iterations` counts the
  window's acting entries, and neither `max_hours` nor `idle_stop_after`
  stops the loop, so a scheduled poll no longer dies after about three idle
  hours while every fire exits green. `--restart` is implicit after any stop
  but an `operator stop` (which pauses the scheduled loop), step 8 never
  `CronDelete`s a `schtasks:` id, and every fire ends with a
  `loop <id> window ok|skipped` line for the task's wrapper.
  `scripts/loop-record.sh` gains `claim` (a scheduled fire's load-or-create:
  it only uses, reopens or pauses on the task's own record, and refuses while
  an interactive or session-cron loop of the same mode and ref is alive, so
  that loop keeps its 1.12.0 budgets; one its own next check would stop, or
  that nothing has iterated for four pacing steps, is stopped with that
  reason and replaced) and `window <id>` (always `skipped` for
  a record that is not live); `check` numbers the fires of such a record,
  and `append` keeps two windows of entries. An interactive fire never
  adopts a live `schtasks:` record either.
- **keel reporting, optional** (#181). With the
  [keel](https://github.com/maxdimitrov/keel) CLI on `PATH`,
  `scripts/loop-record.sh` spools `loop.created`, `loop.iteration` and
  `loop.stopped` events and a `loop:<id>` heartbeat carrying `cron_id`;
  `/work-issue` spools `work.started`, `work.pr_opened` and `work.done`
  through the new `scripts/keel-emit.sh`, folded into Bash calls the
  command already makes, and skipped outright when keel is not installed.
  These go through `ait_keel` in `scripts/lib/common.sh`: spool only, capped,
  silent. `/tracker-brief` lists the project's open keel findings from keel's
  local cache and reads and sets its window watermark in keel directly
  (`keel watermark get` / `set`, keyed by the project key). Without keel, or
  with `AIT_KEEL=0`, nothing is reported and nothing behaves differently.
- **`loop-record.sh find --no-scheduled`** (#181): the interactive path's `find --any` leaves out a scheduled task's records, so it never reopens one or reports its stop.
- **`AIT_PROJECT_KEY`** (#181). When set to a safe name, `ait_project_key`
  returns it unchanged, so a separate clone or a runner checkout can share
  the primary checkout's state dir. `tests/test_project_key_parity.py` pins
  the key across the Git Bash, forward-slash and backslash spellings of one
  path, in bash and in a Python port.
- **`/tracker-init --answers <file>`** (#181). Non-interactive: renders the
  config from an answers file, with no prompts or probes. Both modes now
  render through `scripts/tracker-init-render.sh`, so the same answers give
  the same file.

### Changed

- The repo itself is adopted into keel: its own `.claude/issue-tracker.yaml`
  (with a `loops:` block for its scheduled poll), `.keel/project.yaml` and a
  `DECISIONS.md` in keel's dated grammar.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-10-22 against the release
branch (`feat/keel-emitters`; smokes 6 and 7 at 733dac6, the rest and the automated run at eb7500b) before tagging. This release
changes the surface of smokes 3 (`/tracker-init`), 9 (`/tracker-brief`) and
10 (`/tracker-loop`), plus the install pair (6, 7). The headless parts were
run in the release-branch session; the parts that need an interactive Claude
Code session or the owner are marked PENDING and are recorded here before
the tag.

- **1. GitHub backend smoke — CARRIED FORWARD from 1.12.0.**
  `backends/github.md` and the issue-shape skills are unchanged.
- **2. Jira backend smoke — CARRIED FORWARD / DEFERRED.** The Jira backend is
  unchanged, and the release session has no Atlassian connector.
- **3. `/tracker-init` from blank state — PARTIAL.** Headless: the new
  `--answers` path's renderer (`scripts/tracker-init-render.sh`) wrote a
  GitHub config from an answers file into a blank repo; `config-resolve.sh`
  reads back `backend`, `github.repo` and `default_pr_close_syntax`; it
  carries the keys `examples/github-config.yaml` has; a missing answers
  file exits 2. PENDING (interactive session): the `AskUserQuestion` flow on
  both backends and the next-step panel.
- **4. `/tracker-doctor` — CARRIED FORWARD.** Unchanged.
- **5. `/resume-initiative` against both epic shapes — CARRIED FORWARD.**
  Unchanged.
- **6. Install path — PASS (isolated config dir, release branch).** Bare
  `CLAUDE_CONFIG_DIR` at a short path: `claude plugin marketplace add
  https://github.com/maxdimitrov/agent-issue-tracker.git#feat/keel-emitters`
  and `claude plugin install agent-issue-tracker` both exit 0;
  `installed_plugins.json` records **1.13.0** at 733dac6. A config dir under
  the long session scratch path failed the clone (`Filename too long`), as in
  1.12.0.
- **7. Plugin loads enabled post-install — PASS for the CLI checks.** After
  adding `claude-plugins-official` and installing `superpowers` 7.0.0,
  `claude plugin list` shows `enabled` at 1.13.0 and `claude plugin details`
  inventories Skills (19) and Hooks (2): SessionStart and Stop. PENDING
  (interactive session): `/tracker-doctor`, `/tracker-init` and
  `/resume-initiative` resolving as slash commands in a fresh session opened
  on the install.
- **8. Session-title hook — CARRIED FORWARD.** The hook is unchanged;
  `ait_project_key` only gains the `AIT_PROJECT_KEY` override (pinned by
  `tests/test_project_key_parity.py`).
- **9. Briefs — PARTIAL.** Headless, in this repository with real `gh` and
  `AIT_KEEL=0` against an isolated state dir: `tracker-brief-collect.sh`
  ran, `--commit-run <generated_at>` stamped it, and the second run's
  `window.since` equals that stamp; `session-brief-collect.sh` finds PR #182
  on the branch with no errors. PENDING (interactive session): `/session-brief`
  printing both links and writing the resume note, and `/tracker-brief` run
  twice as commands.
- **10. Babysit loop — PARTIAL.** Headless, at eb7500b, `scripts/loop-record.sh` driven
  as a scheduled poll (`claim` / `check` / `append` / `window`): three idle
  fires stay live and print `window skipped`, an acting fire prints
  `window ok`, a spent window reports `window: max_iterations` without
  stopping, an operator stop pauses the task (`claim` refuses with the
  `is stopped` line and `window skipped`) until `--restart`, a live
  cron-less loop with the same mode and ref that is still iterating is
  refused with `loop <id> is owned by …` and not adopted, and one past its
  `max_hours` is stopped with `budget: max_hours` and replaced. PENDING (owner,
  interactive session): `/loop /agent-issue-tracker:tracker-loop babysit
  <pr>` against a deliberately red PR, as CONTRIBUTING.md describes.
- **Automated.** Full `pytest -q` on Windows (Git Bash) with keel absent from
  `PATH`, at eb7500b: 542 passed, 1 skipped. CI on #182 runs the same suite
  on Linux.

## [1.12.0] - 2026-10-09

### Added

- **Tracker nudges** (#114). A new `hooks/nudge.sh` shows one-line,
  user-only `[tracker]` messages through the hook `systemMessage` field: on
  resume, which epic the branch works under and its next-up; after a turn
  that deferred scope in a session that committed or opened a PR and filed
  nothing, a pointer to `/file-followup`. Each shows once per session.
  `AIT_NUDGES=0`, `AIT_NUDGES_OFF=resume,deferral` and `nudges: false` turn
  them off. `/work-issue` and `/resume-initiative --start` now leave a local
  branch-to-epic breadcrumb so the resume nudge works on Jira too; the
  branch-to-epic lookup moved from `hooks/session-title.sh` into
  `scripts/lib/common.sh` (`ait_branch_epic`), and its cache is now
  written atomically, so the two hooks can read it in parallel on resume.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-10-09 against the release
branch before tagging. As in 1.11.1, the smokes for the surface this release
changes are re-run, plus the install pair; the rest carry forward.

- **1. GitHub backend smoke — CARRIED FORWARD from 1.11.1.** `backends/github.md`
  and the issue-shape skills are unchanged.
- **2. Jira backend smoke — CARRIED FORWARD / DEFERRED.** The Jira backend is
  unchanged, and the release session has no Atlassian connector.
- **3. `/tracker-init` from blank state — CARRIED FORWARD.** Unchanged.
- **4. `/tracker-doctor` — CARRIED FORWARD.** Only Phase 4 wording changed
  (the `jq` WARN names both hooks; a `nudges: false` note).
- **5. `/resume-initiative` against both epic shapes — CARRIED FORWARD.**
  Next-up resolution is unchanged; Mode 3 only gained the breadcrumb write.
- **6. Install path — PASS (isolated config dir, release branch).** Bare
  `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add
  https://github.com/maxdimitrov/agent-issue-tracker.git#chore/release-1.12.0`
  and `claude plugin install agent-issue-tracker` both exit 0;
  `installed_plugins.json` records **1.12.0** at bfe0f01. The config dir had
  to live at a short path: under a long scratch path git failed the
  marketplace clone with `Filename too long`.
- **7. Plugin loads enabled post-install — PASS.** After adding
  `claude-plugins-official` and installing `superpowers` 6.4.1 (as in
  1.11.1), `claude plugin list` shows `enabled` at 1.12.0, and
  `claude plugin details` inventories Skills (19) and Hooks (2): SessionStart
  and Stop. The description names both hooks.
- **8. Session-title hook — PASS (installed 1.12.0 hook, payload-driven).**
  A scratch repo whose `origin` is this repository, on branch
  `feat/114-tracker-nudges`, with real `gh`: a `resume` payload yields the
  title `#114 tracker-nudges` after the live epic query (moved into
  `ait_branch_epic`). A second `resume` carrying a manual `session_title`
  emits nothing and pins the session. Driven by stdin payloads, not a live
  VS Code resume. The smoke also found
  [#179](https://github.com/maxdimitrov/agent-issue-tracker/issues/179): live
  evergreen epics store `## Current branch` as a bare branch name, which the
  lookup (unchanged from stage 6) never matches. That bug predates this
  release; the breadcrumb path is unaffected.
- **Tracker nudges (new) — PASS (installed 1.12.0 hook, payload-driven).**
  Same scratch repo:
  - A `resume` with no breadcrumb and no matching epic is silent.
  - After `ait_branch_epic_put` (installed `common.sh`), `resume` prints
    `[tracker] Resuming #114 on epic #59 "...". /session-brief for the full
    picture.` once, and is silent on the repeat.
  - A `Stop` with "out of scope for this PR", after a `git -C … commit` in
    the transcript, prints the deferral nudge once, and is silent on the
    repeat.
  - A `Stop` with no deferral phrasing is silent in 282 ms.

  Not yet seen in a live Claude Code session.
- **9. Briefs — CARRIED FORWARD.** Unchanged.
- **10. Babysit loop — CARRIED FORWARD.** Unchanged.
- **Automated.** Full `pytest -q` on Windows (Git Bash) at the merge of #178:
  467 passed, 1 skipped. CI on #178 passed every job, including Shellcheck,
  Python tests, Markdown lint, YAML validate and Backend contract.

## [1.11.1] - 2026-10-08

### Fixed

- **Jira checkboxes that stayed literal `[ ]`**. Descriptions written by
  earlier Atlassian MCP revisions stored `- [ ]` / `- [x]` lines as plain
  bullets with literal brackets, so Jira showed a bullet and `[ ]` instead
  of a checkbox. They read back escaped (`* \[ \] <text>`), and every
  read-modify-write stored them that way again, so they never healed.
  The legacy `## Children` mirror grammar also skipped them, so
  `/resume-initiative` missed those children. The Jira backend's
  `view_issue` now rewrites escaped checkbox lines to `- [ ]` / `- [x]`
  (outside code fences) and `edit_body` writes from that normalized body,
  so an affected issue gets real checkboxes on its next edit. The MCP
  already stores new `- [ ]` lines as real checkboxes, so the templates are
  unchanged. New `tests/test_jira_checkbox_normalization.py` pins the
  documented pattern against an escaped fixture.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-10-08 against the release
branch before tagging. As in 1.0.2, a patch release re-runs the smokes for
the surface it changes plus the install pair; the rest carry forward.

- **1. GitHub backend smoke — CARRIED FORWARD from 1.11.0.**
  `backends/github.md` and the skills that dispatch to it are unchanged.
- **2. Jira backend smoke — PASS (read half); write half DEFERRED.** Read: a
  live legacy epic, last written after the MCP began storing real task
  lists, still carried 31 escaped `* \[x\]` / `* \[ \]` mirror lines. The
  documented `view_issue` normalization rewrote 34 escaped lines (line
  count unchanged, none left), and the `## Children` mirror grammar then
  matched 32 children, against 1 before. Write: the round trip on a scratch
  issue (write `* \[ \]`, read it back escaped, normalize, write, read back
  as an ADF `taskList`) was blocked by the release session's permission
  classifier and not retried. It needs a session allowed to write to Jira.
- **3. `/tracker-init` from blank state — CARRIED FORWARD.** Unchanged.
- **4. `/tracker-doctor` — CARRIED FORWARD.** Unchanged.
- **5. `/resume-initiative` against both epic shapes — PASS (legacy, live
  Jira data); evergreen CARRIED FORWARD.** On the same epic, before
  normalization the only unchecked child the mirror grammar saw was a
  last-phase child, so next-up skipped every open earlier-phase child.
  After it, all 11 unchecked children parse in order and next-up resolves
  to the open Phase 0 child.
- **6. Install path — PASS (isolated config dir, release branch).** Bare
  `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add <fork>.git#<release
  branch>` and `claude plugin install agent-issue-tracker` both exit 0;
  `installed_plugins.json` records **1.11.1** at c29a2d8. Installed from a
  fork of this repo because the release session could not push here; the
  manifests are the same files.
- **7. Plugin loads enabled post-install — PASS.** Same dir: `failed to
  load` until `superpowers` is installed. On CLI 2.1.294 a bare config dir
  knows only `anthropic-plugin-directory`, so `claude-plugins-official` had
  to be added first (`claude plugin marketplace add
  https://github.com/anthropics/claude-plugins-official.git`); then
  `superpowers@claude-plugins-official` 6.4.1 installed, `claude plugin
  list` shows `enabled` at 1.11.1, and `claude plugin details` inventories
  Skills (19) (6 skills + 13 commands) and the SessionStart hook.
- **8. Session-title hook — CARRIED FORWARD.** Hook unchanged.
- **9. Briefs — CARRIED FORWARD.** Unchanged.
- **10. Babysit loop — CARRIED FORWARD.** Unchanged.
- **Automated.** `pytest -q`: 376 passed, 31 failed. Unmodified v1.11.0
  fails the identical 31 on the same machine (370 passed). They come from
  config-resolution tests picking up a machine-local config layer. The 6
  new normalization tests pass, and CI's Python-tests job on the PR is the
  clean-environment run. `markdownlint-cli2` on the CI globs: 0 issues.

## [1.11.0] - 2026-10-01

### Added

- **`/new-tab <prompt>`**. Opens a new Claude Code tab in VS Code with the
  prompt typed into its input box, ready for Enter — the handoff that
  `/file-followup` and `/session-brief` offer at the end of their flows,
  now invocable directly with any prompt. Same `scripts/open-session-tab.sh`
  contract underneath (URI handler, prompt not submitted, copy-paste
  fallback off VS Code). Invoking the command is the consent, so it has
  no offer step. New `tests/test_command_inventory.py` checks that every
  `commands/*.md` is listed in the README table, the README counts and
  both manifest descriptions.
- **Config layers** (#7). A global `~/.claude/issue-tracker.yaml` now acts as
  a base layer under the project file, merged by top-level key, and four env
  vars (`TRACKER_BACKEND_OVERRIDE`, `TRACKER_GITHUB_REPO_OVERRIDE`,
  `TRACKER_JIRA_SITE_OVERRIDE`, `TRACKER_JIRA_PROJECT_OVERRIDE`) override
  single values for a run. The global file never configures a repo on its
  own. New `scripts/config-resolve.sh` (with `--provenance`) is what commands
  and skills read; `ait_config_get` without a path reads the same view.
  `/tracker-doctor` shows each key's source and `/tracker-init --global`
  scaffolds the global file.

### Fixed

- **`--finish --released` in a shallow clone** (#149). The release check ran
  `git merge-base --is-ancestor <merge sha> <tag>`, which in a shallow clone
  exits 1 for a released commit behind the graft, the same as for an
  unreleased one. `/work-issue --finish --released <tag>` then warned
  "not in `<tag>`" and left the ticket in the merged status. The check is
  now `ait_commit_in_tag` in `scripts/lib/common.sh`: a yes from git is
  trusted, a no only in a full clone; otherwise it asks the git host
  (GitHub compare API, for the PR's repository and the tag's commit sha).
  With no host answer the warning says the clone is shallow and names
  `git fetch --unshallow`; the clone is never deepened automatically. A
  full clone behaves as before and makes no host call, except that one
  missing the merge commit now asks the host instead of warning.
- **Drift report on legacy epics covers stale checkboxes and counts**
  (#150). `/resume-initiative` only compared a legacy epic's `## Children`
  mirror with the tracker for membership, so an index whose children were
  all listed printed no drift report however stale it was. It now also
  reports **status drift** (a `[ ]` line on a closed child, an `[x]` line
  on a reopened one) and a **stale count** (the Status block's stored
  `N/M` against the live count), with a pointer to the legacy Maintenance
  ritual or `--adopt`. On Jira the check reads the status category and
  treats the merged status (`jira.merged_transition`) as matching a
  checked line; a child whose state cannot be told yields no finding.
  `/work-issue --finish` now recounts a legacy parent's `Phase` by the
  same "settled" definition, so resume agrees with what it wrote, and
  `backends/jira.md` keeps the status category on the child record as
  `status_category`. The phase breakdown shows the live status for a
  drifted child. The "released but not closed" part of #150 is not
  included.
- **Babysit merges where no review is required** (#154). GitHub reports
  `reviewDecision: ""` when the base branch requires no review, and the
  babysit table only merged (or stopped ready-to-merge) on `APPROVED`, so a
  `--merge` loop idled on a green PR until `idle_stop_after` ended it. The
  two review rows now fire when the PR is *review-clear*: approved, or an
  empty decision on a PR that is green on its head (`mergeStateStatus`
  `CLEAN`, the CI run a success on the head commit, no reviewer's standing
  verdict a change request). Babysit reads those fields itself before the
  table (`gh pr view --json headRefOid,mergeStateStatus,reviews`). With CI
  still running such a PR waits for it, and with no CI at all babysit still
  does not merge. A draft is never review-clear, approved or not, so a loop
  no longer retries a merge GitHub refuses. `REVIEW_REQUIRED` and
  `CHANGES_REQUESTED` never merge. `/session-brief` lists the no-review case
  under NEEDS YOU.
- **Two babysit stalls on the no-review path** (#158). A PR whose primary CI
  workflow is path-filtered, and so did not run on the head commit, was
  never review-clear even though GitHub reported it `CLEAN`: any workflow
  run that succeeded on the head now counts, provided none is still running
  there (the wait-ci row now sees those too). A PR that is behind a base
  branch requiring an up-to-date head (`mergeStateStatus` `BEHIND`) fell to
  `wait`; a new `update-branch` row merges the base in with
  `gh pr update-branch` (no rebase, so no force-push) when the review
  decision is empty and the PR is not a draft. Both used to idle until
  `idle_stop_after` ended the loop.
- **Worktree lookups by branch, not by directory name** (#155). `/work-issue`
  (Step 3 idempotency, `--finish` cleanup), `/tracker-loop` (babysit, poll
  claims) and `/resume-initiative --start` looked for a branch's worktree only
  at `.claude/worktrees/<branch-with-slash-as-plus>`. A worktree created under
  a bare slug and then renamed to `fix/<slug>` was never found: `--finish`
  refused its cleanup, a second `/work-issue` made a duplicate, and babysit
  collected from the primary checkout. The lookup is now
  `git worktree list --porcelain` matched on the branch, still gated to
  `.claude/worktrees/`, stated once in `/work-issue` Step 3 and available as
  `ait_worktree_for_branch` in `scripts/lib/common.sh`.
- **Signing fallback vs. an empty `.sig`** (#151). When the 1Password desktop
  signer failed with "failed to fill whole buffer" it left a zero-byte
  `<buffer>.sig` behind; the fallback `ssh-keygen -Y sign` in
  `scripts/git-sign.sh` then hit its "Overwrite (y/n)?" prompt, read git's
  null stdin as no, exited 0 without signing, and git recorded the empty
  signature as an unsigned commit with no error. The wrapper now removes
  the leftover before falling back, so headless commits are signed again.
- **Config lookup walks up** (#146). `ait_config_path` used to check only
  the current directory and its git toplevel, so a repo or linked worktree
  under a non-git workspace root that held `.claude/issue-tracker.yaml`
  silently saw no config. It now also checks each parent up to the
  toplevel, the main checkout root (from a linked worktree), and the
  directories above the toplevel, nearest first, stopping below `$HOME`.
  The session-title hook calls the same helper instead of its inline copy.
  The prose readers (`/work-issue`, `/resume-initiative`, `/tracker-init`,
  `/tracker-doctor` and the issue-shape skills) state the rule, and
  `/tracker-doctor` Phase 1 prints the path it resolved.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-10-01 against the release
branch (PR #170) before tagging.

- **1. GitHub backend smoke — PASS.** Filed bug (#164), feature (#165),
  followup (#166), and an **evergreen** epic (#167) with a phased sub-issue
  (#168) against this repo. Verified labels (`bug`; `enhancement`;
  `enhancement`+`followup`; `epic`; `enhancement`), `edit_body` (#168's
  `## Parent epic` placeholder → `#167` rewrite), native sub-issue linkage
  #167 → {#168} via the typed-integer `sub_issues` API confirmed by GET, and
  the machine-block comment via **`upsert_comment` create + replace** (same
  comment id 5926290386 across three writes; author association OWNER). All
  closed after verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not configured
  this session. New on the Jira surface this release: the `status_category`
  mapping read by the status-drift check (#150) and `--finish`'s `Phase`
  recount, and the merged-status comparison. Their live checks are added to
  #109's write pass.
- **3. `/tracker-init` from blank state — PASS (GitHub static slice).**
  `examples/issue-tracker.yaml.example` parses (PyYAML 6.0.3) with the
  expected top-level keys and `loops:` block. Config layers (#7), run live
  through `scripts/config-resolve.sh --provenance` in a scratch `$HOME`: a
  global file supplied `loops` and `merge_method`, the project file the
  rest, `TRACKER_GITHUB_REPO_OVERRIDE` showed as `env:` for `github.repo`,
  and a global file with no project file exited 1 (not configured).
  Interactive Jira scaffold deferred with smoke 2.
- **4. `/tracker-doctor` — PASS.** Valid config → Phase 1 parses; Phase 2
  live (`gh auth status` → maxdimitrov, keyring, `gho_`; `gh repo view`;
  `hasIssuesEnabled` true; write probe `POST /issues` with an empty body →
  422 `"title" wasn't supplied`, newest issue unchanged (#169 before and
  after); `view_issue(#1)` structured). WARN path: an `areas:` entry
  (`dashboard`) with no label on the tracker → a `[WARN]` line naming the
  missing area label. FAIL path: malformed YAML → parse error at 5:6.
  Phase 4: `jq` found; every commit on the release branch is signed
  (`%G?` = `G`) through the `git-sign.sh` wrapper.
- **5. `/resume-initiative` against both epic shapes — PASS, on live data.**
  Evergreen (#167): live comments and `sub_issues` fed through the
  executable spec (`tests/test_evergreen_fixtures.py`): the trusted machine
  block selected, two phase lines parsed, #168 an ordinary child, #165
  `unlinked` (in the phase map, live, not natively linked), #166 `unphased`
  (natively linked, not in the map), `#99999` a dead phase-map ref, next-up
  #168. Legacy (#169, body `## Status block` + `## Children` mirror, two
  native children, one mirror-only): fed through
  `tests/test_drift_fixtures.py`, the new #150 findings fire on real tracker
  state: status drift for #164 (`[ ]`, closed) and #165 (`[x]`, open), and
  stale count `2/3` stored against `1/3` live. The mirror-only child's
  `view_issue` state arrives upper-case (`OPEN`) and is read correctly.
- **6. Install path — PASS (isolated-config-dir variant, HTTPS URL).** Bare
  `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add
  https://github.com/maxdimitrov/agent-issue-tracker.git#chore/release-1.11.0`
  and `claude plugin install agent-issue-tracker` both exit 0;
  `installed_plugins.json` records version **1.11.0** at commit 217db3f. The
  `owner/repo` shorthand clones over SSH, which this headless session could
  not authenticate (1Password SSH agent unavailable); that is the session's
  credentials, not the manifest.
- **7. Plugin loads enabled post-install — PASS.** Same dir: without
  `superpowers` the plugin reports `failed to load`; after installing it
  from `claude-plugins-official`, `claude plugin list` shows `enabled` at
  1.11.0 and `claude plugin details` inventories Skills (19) (6 skills + 13
  commands, `/new-tab` among them) and the SessionStart hook.
- **8. Session-title hook — PASS.** The hook suite on the release branch is
  green in the full run below and in CI's Python-tests job on PR #170.
- **9. Briefs — PASS.** `/session-brief` collector on `chore/release-1.11.0`
  (open PR #170): PR and CI line rendered (`OPEN` · CI `success` on
  217db3f), `ticket: null` on a release branch as specified, resume note
  written under the cache dir and reported back (`handoff.exists: true`).
  `/tracker-brief` collector run twice against an isolated state dir: the
  second run's window started exactly at the first run's committed stamp
  (`2026-10-01T06:58:12Z`). Collector `errors[]` empty throughout; 36
  ledger rows, none actionable.
- **10. Babysit loop — PASS, on the new decision table.** Draft PR #171
  with a deliberately failing test, driven with the release branch's
  `loop-record.sh`, collector and `decide_babysit`. Iteration 1 saw
  `ci.conclusion == "failure"` (`Python tests` in `failed_jobs`), took
  **fix-ci** and pushed ba70d05; iteration 2 was **wait-ci** while CI ran;
  iteration 3, CI green on a draft, was the idle **wait**
  (`trailing_noops: 1`): GitHub reported the draft `CLEAN`, and the #154
  rule's draft exclusion is what kept it from being review-clear. Marked
  ready for review, the same PR read review-clear (empty decision,
  `mergeStateStatus` `CLEAN`, CI success on the head): `stop:
  ready-to-merge` without `--merge`, `merge` with it (decision only, not
  acted on). `/tracker-loop stop` marked the record stopped; the next fire
  found no live record and `check` returned `stopped: operator stop`;
  `--restart` created a fresh record. PR closed unmerged, branch deleted.

Full local suite on the release branch: `python -m pytest -q` → **400 passed, 1 skipped** (2026-10-01, Windows, Git Bash; the skip is the symlinked-checkout test, which runs on Linux in CI). Session-title hook suite alone: 51 passed.

## [1.10.0] - 2026-09-25

### Added

- **Headless commit signing** (#119). `scripts/git-sign.sh` is a
  `gpg.ssh.program` wrapper: it signs through `op-ssh-sign` as before and,
  when the 1Password app is locked, falls back to a dedicated agent key
  read with the Automation service-account token into a private
  ssh-agent (the private key only ever travels through a pipe). The
  `/tracker-loop` doc names it as a prerequisite, and `/tracker-doctor`
  Phase 4 warns when commits are signed by a bare `op-ssh-sign`.
- **Post-merge finish phase** (#115). `/work-issue <ref> --finish` (no
  writes unless merged) applies `jira.merged_transition` (`--released
  <tag>` then closes), refreshes the parent index, and removes the worktree
  and local branch behind provenance gates. `merge_method` (default
  `squash`) drives `--merge`, now head-pinned; the babysit loop honours it
  and runs `--finish` on `stop: done`.
- **`/tracker-doctor` write probe** (#113). Phase 2's GitHub branch adds an
  `hasIssuesEnabled` check and a non-destructive write probe (empty-body
  `POST /issues`) so doctor proves the token can *create* issues, not just
  read them — on a public repo the old read-only probes all pass for a
  token that can't write. Reports the credential source, token type, and
  expiry when GitHub returns one. A new WARN-only upstream-contribution
  check runs the same probe against the plugin's own repo for both
  backends, surfacing the fine-grained-PAT public-repo limitation before a
  `tracker-contribute` filing fails.
- **`/tracker-doctor` validates the optional `skill_currency:` block**
  (#76). Phase 1 now emits WARN-only lines when the block is present but
  malformed — not a mapping, `doc_globs` not a list of strings, a
  `paired_rules` entry missing one of `watch` / `pattern` / `expect` /
  `message`, or a `pattern` that does not compile — so config typos
  surface at doctor time instead of as an `/audit-skills` exit 1. A
  valid or absent block adds no output; Phases 2-3 are unaffected.
- **New tab handoff in VS Code** (#129). After a follow-up is filed, and
  on a `/session-brief` **fresh session** verdict, the agent offers to
  open a new Claude Code tab with the next prompt typed in but not
  submitted. The new `scripts/open-session-tab.sh` fires the extension's
  `vscode://anthropic.claude-code/open?prompt=…` URI through
  `code --open-url`. It always exits 0 with JSON, and on a non-VS Code
  host it reports `opened:false` with a reason, so the prompt is printed
  for copy-paste as before.
- **Jira active-sprint assignment on start** (#112). Optional
  `jira.in_progress_sprint: active`, alongside `jira.sprint_board_id` and
  `jira.sprint_field`, adds an issue to the project's single active sprint
  right after `/work-issue` Step 3 / `/resume-initiative --start` Mode 3
  fire the in-progress transition. Best-effort and opt-in like the
  transition itself; `/tracker-doctor` validates the new keys and reports
  an unset `in_progress_sprint` as `[INFO]`.

### Fixed

- **Loops: lifecycle and wording minors** (#121, partial). `reopen`
  clears the dead session's `cron_job_id`; a `queued` (or `waiting`,
  `pending`) CI status waits as `wait-ci`; clear-mode skips no longer burn
  `max_iterations`; `find --any` breaks `started` ties by id; `create`
  claims its id atomically and rejects `007`. `/tracker-loop` normalises
  the `babysit` ref, adds an `idle` pacing row, pins the checkpoint,
  `/compact` and subagent verdict rules, and lists every flag in its H1.
- **Session-title hook: test gaps** (#121, partial). Pins the fail-open
  path when `scripts/lib/common.sh` is missing and the `release/1.8.0`
  no-ref case at the hook level.
- **Loops and briefs: collector edge cases** (#121, partial). Both
  collectors URL-encode the branch in the Actions `?branch=` query, and
  `/tracker-brief`'s per-PR CI now skips skipped/cancelled runs the way
  `/session-brief` does. `/session-brief` reports a staged rename's new path
  (with `orig_path`). `tracker-brief-collect.sh` now records temp-file and
  wrong-type fragment failures in `errors[]`, fails cleanly when no temp
  file can be written, keeps a PR whose title has a line break, and no
  longer reports `--commit-run` as committed when the write failed.
  `ait_ref_from_branch` is pure bash, and the branch-ref map is built in
  one pass (the 100-branch test went from 36 s to 8 s). `backends/github.md`
  `list_updated_issues` leaves the `#` to the translation layer like its
  sibling ops. Poll loops attach to the ledger rows of the issues their
  `prs_opened` PRs resolve to instead of appearing under the PR numbers.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-09-25 against the release
branch (PR #145) before tagging.

- **1. GitHub backend smoke — PASS.** Filed bug (#138), feature (#139),
  followup (#140), and an **evergreen** epic (#141) with a phased sub-issue
  (#142) against this repo. Verified labels (`bug`; `enhancement`;
  `enhancement`+`followup`; `epic`; `enhancement`), `edit_body` (#142's
  `## Parent epic` placeholder → `#141` rewrite), native sub-issue linkage
  #141 → {#142} via the typed-integer `sub_issues` API confirmed by GET, and
  the machine-block comment via **`upsert_comment` create + replace** (Phase 2
  added; same comment id 5833345073; earliest-trusted-marker selection,
  OWNER). All five closed after verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not configured
  this session. The Jira surface gained the sprint keys (#112) and
  `merged_transition` (#115); their live checks are folded into #109's
  write pass.
- **3. `/tracker-init` from blank state — PASS (GitHub static slice).**
  `examples/issue-tracker.yaml.example` parses (PyYAML 6.0.3); `backend`,
  `areas`, the `github:`/`jira:` blocks, `loops:`, the new top-level
  `merge_method` and the commented `in_progress_sprint` / `sprint_board_id`
  / `sprint_field` / `merged_transition` keys shape-checked. Interactive
  Jira scaffold deferred with smoke 2.
- **4. `/tracker-doctor` — PASS.** Valid config → Phase 2 live (`gh auth
  status` → maxdimitrov, keyring, `gho_`; `gh repo view`; new
  `hasIssuesEnabled` true; new **write probe** `POST /issues` with an empty
  body → 422 `"title" wasn't supplied`, newest issue unchanged (#142 before
  and after); `view_issue(#1)` structured); malformed YAML → parse error at
  4:9, Phase 1 FAIL stops Phases 2–3; new `skill_currency:` validation: a
  string `doc_globs`, a rule missing `expect`/`message`, and an invalid
  `pattern` each produce the specified WARN line. New Phase 4 signing check
  on this machine: `commit.gpgsign` true, `gpg.format` ssh,
  `gpg.ssh.program` is the `git-sign.sh` wrapper, service-account token
  file present → PASS path.
- **5. `/resume-initiative` against both epic shapes — PASS.** Evergreen:
  live #141 data fed through the executable spec
  (`tests/test_evergreen_fixtures.py`): the one trusted machine block
  selected, two phase lines parsed (`Phase 1` → #142, `Phase 2` empty).
  Legacy and drift fixtures green (`tests/test_drift_fixtures.py`,
  `tests/test_pr139_replay.py`; 19 passed).
- **6. Install path — PASS (isolated-config-dir variant).** Bare
  `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add
  maxdimitrov/agent-issue-tracker#chore/release-1.10.0` and `claude plugin
  install agent-issue-tracker` both exit 0; `installed_plugins.json` records
  version **1.10.0** at the release commit 7c497ea.
- **7. Plugin loads enabled post-install — PASS.** Same dir: without
  `superpowers` the plugin reports `failed to load`; after installing it
  from `claude-plugins-official`, `claude plugin list` shows `enabled` at
  1.10.0 and `claude plugin details` inventories Skills (18) (6 skills + 12
  commands) and the SessionStart hook.
- **8. Session-title hook — PASS.** The hook suite on the release branch,
  now including #121's fail-open (missing `scripts/lib/common.sh`) and
  `release/1.8.0` no-ref cases, is green in the full run below and in CI's
  Python-tests job on PR #145.
- **9. Briefs — PASS.** `/session-brief` on `chore/release-1.10.0` (open
  PR #145): PR/CI line rendered (`OPEN` · CI `in_progress` then `success`),
  the resume note written under the cache dir and reported back by the
  collector (`handoff.exists: true`). `ticket: null` on a release branch, as
  specified. `/tracker-brief` run twice: the second run's window started
  exactly at the first run's committed stamp (`2026-09-25T15:14:32Z`).
  Collector `errors[]` empty throughout; 29 ledger rows, none actionable.
- **10. Babysit loop — PASS.** Draft PR #143 with a deliberately failing
  test, driven with the release branch's `loop-record.sh` and collector.
  Iteration 1 saw `ci.conclusion == "failure"` (`Python tests` in
  `failed_jobs`), took **fix-ci** and pushed b535311; iterations 2 and 3
  reported the idle `wait` (`trailing_noops: 2`, `wait-ci` skipped because
  CI had already completed green). `/tracker-loop stop` marked the record
  stopped; the next fire found no live record and `check` returned
  `stopped: operator stop`; `--restart` created a fresh record. PR closed
  unmerged, branch deleted.

Full local suite on the release branch: `python -m pytest -q` → **267 passed** (2026-09-25, Windows, Git Bash).

## [1.9.0] - 2026-09-25

### Added

- **`/session-brief`, `/tracker-brief`, `/tracker-loop`** — ports of the
  operator's personal session/morning briefs, re-rooted on the configured
  tracker backend and `.claude/worktrees/`, plus a one-iteration loop
  runtime with three modes (`babysit`, `clear`, `poll`), budgets kept on
  disk, and recurrence from `/loop` or a `--loop`-armed session cron on
  `/work-issue` and `/resume-initiative --start`. State lives under
  `${XDG_CACHE_HOME:-~/.cache}/agent-issue-tracker/<project-key>/`.
- **Backend contract 10 → 11: `list_updated_issues`** — issues with
  activity since a timestamp, optionally restricted to the viewer.
  GitHub via `gh issue list --search "updated:>=… involves:@me"`; Jira
  via JQL `updated >= …` (live verification deferred to the next Jira
  smoke).
- **`scripts/lib/common.sh`** — shared ref/slug parsing (the session-title
  hook now sources it), project key, state dir, flat config reader and
  issue-URL rendering. Shellcheck now covers `scripts/`.
- **`loops:` config block** (optional) — validated by `/tracker-doctor`.

### Changed

- **Session-title hook: stricter leading-number rule.** A leading number
  in the branch leaf becomes an issue ref only when it is followed by
  `-` or ends the leaf, so `release/1.8.0` and `feat/42_widget` no
  longer yield a ref (`feat/42-widget` and `feat/42` still give `#42`).
  The rule now lives in `scripts/lib/common.sh` and the hook sources it.
- **Live read-only verification of the Jira surface (#109, partial).**
  Re-verified the read half of `backends/jira.md` against a live Jira
  Cloud site via the Atlassian Remote MCP (2026-07-28): issue-type
  metadata, transition enumeration (names + workflow-scoped ids —
  the 2026-06-03 illustrative datum still byte-identical),
  `read_comments` unwrap shape, and the `<PROJECT>-1` reachability
  probe (structured 200). Documented three observed deltas: the
  `issues.nodes[]` response envelope (+ loosely-honored `fields`
  filter), the new `contentFormat`/`responseContentFormat` params
  (pin `"markdown"` explicitly), and comment-body translation of
  non-text nodes to literal `<custom …>` tags — with machine-block
  sentinel ADF survival flagged as the open #109 write-pass item.

- **The start-of-work status gap is no longer silent.** Two independent
  documented no-ops — a parentless issue (no `## Parent epic` block) and an
  unconfigured in-progress affordance — combined into the one path where a
  completed `/work-issue` run leaves the tracker indistinguishable from
  untouched: no board flip, no workflow transition, and no `Current branch`
  line, because there is no parent to carry one. Neither half warned, and
  `commands/work-issue.md` Step 3 claimed the `Current branch` signal as a
  fallback even when step 2 had been skipped.
  - `commands/work-issue.md` — Step 3 now emits a single WARN naming both
    halves when it would otherwise emit no in-progress signal at all, and
    Failure modes indexes the case (succeeds-but-signals-nothing, distinct
    from the sync-fails bullet above it).
  - `commands/tracker-doctor.md` — Phase 1 gains a fourth WARN-only item:
    Jira configs with `jira.in_progress_transition` unset are flagged at
    doctor time, with the paste-able opt-in, instead of surfacing as silence
    when work starts.
  - `skills/initiative-tracking/SKILL.md` — the "Neither configured"
    affordance bullet records the WARN so the skill matches driver behaviour.

  Found by dogfooding: a real Jira consumer ran a full 13-commit
  `/work-issue` implementation while the issue sat in `Backlog`, was read as
  unowned during the operator's absence, and got reassigned — producing a
  duplicate implementation of the same ticket.

### Fixed

- **`/tracker-doctor` Jira check 2 names the verified components call
  (#61).** The project-components probe is
  `getJiraIssueTypeMetaWithFields({cloudId, projectIdOrKey,
  issueTypeId, requiredFieldsOnly: false})` → the `allowedValues[]`
  of the `components` field, chained off check 1's issue-type ids —
  the Atlassian Remote MCP family has no dedicated components tool.
  Replaces the runtime `ToolSearch` hedge; empty `allowedValues`
  (no Components configured) is surfaced as the same `WARN-info`.

- **Docs drift sweep (backlog triage 2026-09-24).** `commands/tracker-doctor.md`
  no longer cites a `/audit-pii` sibling that never existed in this repo
  (it stayed local to the originating project; the porting spec records
  the decision). `README.md` "Roadmap" was frozen at the v1.0.0 framing
  ("this release", "v1.4 shipped", "v2 MCP server planned") four releases
  on; it now points at the CHANGELOG for what shipped and at the open
  `enhancement` issues for what's next. The "Adding a backend" paragraph
  claimed Linear / Asana / plaintext-file / Jira Server follow-on issues
  that were never filed (or, for Jira Server, closed as not planned).

- **Session-title hook stops inventing titles (#116).** Three defects in
  `hooks/session-title.sh` made `<ref>`-less sessions come up as `#302`
  (an Amazon order number in a tool result), `APR-2026` (a broker
  statement line), `#4` (another repo's issue linked by the assistant) or
  `#12 · idle 1d` on a session being actively worked in. The transcript
  fallback now reads only text the operator typed (user records, string
  content or `text` blocks — never assistant prose or `tool_result`
  blocks), matches whole tokens only, and follows the configured backend's
  ref shape (`#N` on GitHub; `KEY-N` on Jira, narrowed to `jira.project`
  when set). The `idle Nd` part is removed outright: the hook fires at
  start/resume, the one moment a session stops being idle, and cannot
  retitle later, so the marker was wrong for every live session. The AI
  tail is no longer discarded when `claude -p` prints a valid phrase and
  then exits non-zero (on Windows process exit alone overruns the 8 s
  budget, status 124). Docs that spelled the old format (`README.md`,
  `CONTRIBUTING.md` smoke 8, `skills/initiative-tracking/SKILL.md`, the
  design spec) are updated in the same change.

- **`/tracker-init` names the `loops:` block as an explicit omission.** The
  scaffolder listed `types:` and `triage:` as deliberately omitted but never
  mentioned the new optional `loops:` block, so a fresh config tripped
  `/tracker-doctor`'s WARN-only "loops absent" note with no pointer from
  init. Found by release smoke 3.
- **Release gate smoke 7 counts the current component set** (6 skills + 12
  commands + the SessionStart hook) instead of the v1.0.2-era "9 components
  (6 skills + 3 commands)".

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-09-25 against the release
branch (PR #127) before tagging.

- **1. GitHub backend smoke — PASS.** Filed bug (#122), feature (#123),
  followup (#125), and an **evergreen** epic (#124) with a phased sub-issue
  (#126) against this repo. Verified labels (`bug`; `enhancement`;
  `enhancement`+`followup`; `epic`; `enhancement`), `edit_body` (#126's
  `## Parent epic` placeholder → `#124` rewrite), native sub-issue linkage
  #124 → {#126} via the typed-integer `sub_issues` API confirmed by GET, and
  the machine-block comment via **`upsert_comment` create + replace** (Phase 2
  added; same comment id; earliest-trusted-marker selection, OWNER). Every
  `backends/github.md` invocation worked as documented on the first try. All
  five closed after verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not configured
  this session. The Jira surface gained `list_updated_issues` (#120); its
  live check is folded into #109's write pass.
- **3. `/tracker-init` from blank state — PASS (GitHub static slice).**
  `examples/issue-tracker.yaml.example` parses (PyYAML 6.0.3); `backend`,
  `areas`, the `github:`/`jira:` blocks and the new `loops:` block
  shape-checked. Found and fixed in this release: `commands/tracker-init.md`
  never named `loops:` as an omitted block. Interactive Jira scaffold
  deferred with smoke 2.
- **4. `/tracker-doctor` — PASS.** Valid config → Phase 2 live (`gh auth
  status` → maxdimitrov; `gh repo view`; `view_issue(#1)` structured);
  missing-area config → empty label search → WARN + paste-able `gh label
  create`; malformed YAML → parse error at 11:5, Phase 1 FAIL stops Phases
  2–3, summary still prints. New `loops:` validation: a well-formed block
  gives no findings; `pr_mode: yolo` / `max_iterations: -5` FAIL in Phase 1
  as the check table specifies; an absent block is the WARN-only note.
  `jq` 1.8.1 found.
- **5. `/resume-initiative` against both epic shapes — PASS.** Evergreen:
  live #124 data fed through the executable spec
  (`tests/test_evergreen_fixtures.py`) — the one trusted machine block
  selected, phases parsed (`Phase 1` → #126, `Phase 2` empty), #126 clean
  (no `unphased`/`unlinked`), no dead refs, next-up correctly none (all
  closed). Legacy: #59 legacy-detected; all four Status fields and the
  6-entry `## Children` mirror parse; drift pass reports zero findings.
- **6. Install path — PASS (isolated-config-dir variant).** Bare
  `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add
  maxdimitrov/agent-issue-tracker#chore/release-1.9.0` and `claude plugin
  install agent-issue-tracker` both exit 0; `installed_plugins.json` records
  version **1.9.0** at the release commit.
- **7. Plugin loads enabled post-install — PASS.** Same dir: without
  `superpowers` the plugin reports `failed to load` naming the dependency;
  after installing it, `claude plugin list` shows `enabled` at 1.9.0 and
  `claude plugin details` inventories Skills (18) (6 skills + 12 commands)
  and the SessionStart hook.
- **8. Session-title hook — PASS.** Via Git Bash against a real temp repo
  and tracker config: branch `max/88-affordance-parity` with a 3-day-old
  transcript emitted `#88 affordance-parity` (no `idle Nd`, removed by
  #116); a manual rename made later runs silent and wrote the `.pinned`
  file. #116 end to end: on `main`, `#N` tokens only inside an assistant
  record and a `tool_result` block (`#302-1234567`, `INT FOR APR-2026`)
  produced no title; a user record `let's work #42` produced `#42`. A stub
  `claude` printing a phrase then exiting 124 still yielded
  `#88 affordance-parity · wiring board webhook`. The hook suite now runs on
  Windows too: 45 passed locally.
- **9. Briefs — PASS.** `/session-brief` on `chore/release-1.9.0` (open
  PR #127): PR/CI line rendered (`OPEN, draft` · CI `success`) and the resume
  note written under the cache dir. The ticket link is absent because a
  release branch carries no issue ref (`ticket: null`, as the command
  specifies); the ticket-link path is pinned by
  `tests/test_session_brief_collect.py`. `/tracker-brief` run twice: the
  second run's window started exactly at the first run's committed stamp.
  Collector `errors[]` empty throughout.
- **10. Babysit loop — PASS.** Draft PR #128 with a deliberately failing
  test. Iteration 1 saw `ci.conclusion == "failure"`, took **fix-ci** and
  pushed the fix; iteration 2 reported `wait-ci`, iteration 3 the idle
  `wait` (`trailing_noops: 1`). `/tracker-loop stop` marked the record
  stopped; the next fire reported it stopped and took no action;
  `--restart` created a fresh record. PR closed unmerged, branch deleted.
  Three doc gaps (no `idle` pacing row, the step-6 checkpoint verdict on
  long multi-branch transcripts, `128` vs `#128` refs) filed on #121.

## [1.8.0] - 2026-07-28

### Added

- **Evergreen epics (#100).** The epic description is now **evergreen** —
  `## Goal`, `## Scope`, `## Success criteria`, `## Design spec` only —
  edited when the initiative's own goal or scope changes, never per
  child. Child membership, per-child open/closed status, direct-child
  counts, rolled-up leaf counts, and next-up are no longer written
  anywhere; `/resume-initiative` derives them live on every read from
  the backend's native parent-child linkage (`list_child_issues` +
  per-child `view_issue`), so **closing a child now triggers no epic
  body or comment write** (the optional GitHub Projects-board `Done`
  sync remains) — the next resume just reflects it. This supersedes the
  hand-maintained `## Status block` + `## Children` task-list mirror
  that rotted the instant a child was added, renamed, or closed without
  the ceremony.
- **Backend contract 8 → 10: `read_comments` + `upsert_comment`
  (#100).** Two new cross-backend operations join `backends/_interface.md`
  — `read_comments(ref)` returns an issue's comments with a derived
  `author_trust` field (GitHub: `authorAssociation` ∈ OWNER/MEMBER/
  COLLABORATOR; Jira: trusted by default on org-internal instances);
  `upsert_comment(ref, marker, body)` finds the earliest trusted
  comment containing `marker` and destructively replaces it, or creates
  one if none exists (cross-backend invariant 2 — read-modify-write —
  now extends to comments). `list_child_issues` is re-annotated as
  **load-bearing for `/resume-initiative`**, not just adoption/drift
  tooling.
- **Machine-block comment convention (#100).** Structure that isn't
  natively derivable — phase name + ordered child refs (`## Phases`),
  a sub-epic's immediate parent (`## Parent epic`), the in-progress
  fallback signal (`## Current branch`), an optional ground-truth
  hook (`## Scope probe`), and an append-only `## Decision log`) —
  lives in a single comment carrying the HTML sentinel
  `<!-- agent-issue-tracker:machine-block -->`. The comment is omitted
  entirely when every section is empty. **Trust rule:** the machine
  block is the **earliest** marker-carrying comment from a **trusted**
  author, so a legitimately-upserted block can never be shadowed by a
  later attacker comment on a public repo; untrusted marker comments
  are ignored with a one-line WARN. New template:
  `templates/epic-machine-block.md`.
- **`/resume-initiative` derive-live read model (#100).** Child set is
  the union of native linkage and any live phase-map refs (a
  phase-map-only ref that's live renders flagged `unlinked` with a
  `link_sub_issue` fix pointer where the backend allows; a phase-map
  ref that resolves to nothing is a drift finding) — this keeps Jira
  trees deeper than the Epic → Story/Task → Sub-task ceiling working,
  since those edges can't be natively linked. Native-but-unmapped
  children render flagged `unphased`. Ordering for unphased children
  and flat epics is native return order (`list_child_issues`'s own
  order — GitHub: operator-reorderable sub-issue list order; Jira:
  rank order via `ORDER BY Rank ASC`). Modes 2/3 now also surface
  **non-machine** comments — the latest few plus a total count — for
  the resumed node and the resolved next-up leaf, absorbing #56. A
  **legacy reader** keeps parsing today's `## Status block` +
  `## Children` mirror shape byte-for-byte, selected whenever a body
  still carries a `## Status block` heading — no forced migration.
  New **`--adopt <ref>`** mode converts a legacy epic in place:
  reconciles + natively links live mirror-only children, builds the
  machine block from the legacy body's `## Phases` / mirror
  annotations, rewrites the description to the evergreen shape
  (unfoldable remainder preserved under `## Notes (pre-adoption)`,
  never dropped), then drops the retired sections — the machine-block
  write and the body rewrite are ordered, not independently
  best-effort: a failed `upsert_comment` aborts before the body is
  touched, so a partial `--adopt` never leaves an epic in neither
  shape.
- **`/work-issue` start-side sync targets the machine block (#100).**
  Step 3's parent-epic "work has started" sync now branches on shape:
  evergreen parents get `upsert_comment` setting the machine block's
  `## Current branch` section; legacy parents keep the unchanged
  `edit_body` path against the body's Status block.
- **Session-title hook reads the machine block (#100).**
  `hooks/session-title.sh` gains a second pass for new-shape epics —
  locate the trusted marker comment via the comments API, extract the
  derived `next` value, tolerant of CRLF machine-block bodies. Legacy
  epics keep the existing body-parse path.
- **Templates rewritten for the evergreen shape (#100).**
  `templates/epic-body.md` now specifies the evergreen description
  only; new `templates/epic-machine-block.md` specifies the
  marker-tagged comment format; `templates/sub-issue-body.md`'s
  composition guidance is updated for both epic shapes.
- **Tests.** `tests/test_evergreen_fixtures.py` — 11 executable-spec
  tests covering union membership, `unphased` / `unlinked` flags,
  earliest-trusted-marker selection (including untrusted-shadow and
  post-hoc-attacker cases), flat-epic native ordering, and the legacy
  reader — plus fixtures, and 3 new `hooks/session-title.sh` tests for
  the machine-block second pass.
- **`/resume-initiative --start` in-progress affordance parity (#88).**
  Mode 3's start step now marks the started leaf in progress the same
  way `/work-issue` Step 3 does, replacing the GitHub-board-only
  "(Optional board sync.)" paragraph with the full cross-backend
  dispatch from `skills/initiative-tracking/SKILL.md` "In-progress
  status (optional affordances)": GitHub Projects board Status →
  `In Progress` when `github.project` is set (unchanged behaviour,
  now phrased via the shared section); the `jira.in_progress_transition`
  workflow transition when configured (new); and the parent epic's
  `## Current branch` fallback signal (machine-block `upsert_comment`
  for evergreen parents, Status-block `edit_body` for legacy — new).
  All best-effort: a failure WARNs and never aborts the brainstorm
  handoff. Closes the "once parity follow-up #88 lands" caveats in
  `backends/jira.md`, `backends/_interface.md`,
  `skills/initiative-tracking/SKILL.md`, and
  `examples/workflows/resume-an-initiative.md`.

### Notes

- **Supersedes #87** — the close-side reconcile-on-read follow-up is
  moot by construction: there is no close-side body edit left to
  automate. Closed as superseded by #100.
- **Absorbs #56** — `/resume-initiative` now surfaces non-machine
  comments on resume; the "contract field vs display affordance"
  question #56 left open is resolved as the `read_comments` op.
- **#88 unaffected** — the `--start` in-progress-affordance parity
  work proceeds unchanged; where it writes the fallback signal, it
  now targets the machine block on new-shape parents, exactly as
  `/work-issue` does.
- Design record: `docs/superpowers/specs/2026-07-27-evergreen-epics-design.md`.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-07-28 (same day as the
release commit, #108; the tag waited on this gate).

- **1. GitHub backend smoke — PASS.** Filed bug (#103), feature (#104),
  followup (#105), and an **evergreen** epic (#106) with a phased sub-issue
  (#107) against this repo. Verified labels (`bug`; `enhancement`;
  `enhancement`+`followup`; `epic`; `enhancement`), `edit_body` (#107's
  `## Parent epic` placeholder → `#106` rewrite), native sub-issue linkage
  #106 → {#107, #104} via the typed-integer `sub_issues` API confirmed by
  GET, and the machine-block comment via **`upsert_comment` create + replace**
  (`#TBD` → `#107`, Phase 2 added; earliest-trusted-marker selection, OWNER).
  All five closed after verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not configured
  this session; `backends/jira.md` changed only in the driver parenthetical
  this release (#88 parity) — no operation dispatch changes vs 1.7.0.
- **3. `/tracker-init` from blank state — PASS (GitHub static slice).**
  `examples/issue-tracker.yaml.example` parses; `backend`/`areas` plus the
  `github:`/`jira:` blocks (incl. `in_progress_transition`) shape-checked;
  the GitHub-shape config was live-validated via smoke 4's PASS path.
  Interactive Jira scaffold deferred with smoke 2.
- **4. `/tracker-doctor` — PASS.** All three routings: valid config →
  Phase 2 probes live (`gh auth status` → maxdimitrov; `gh repo view`;
  `view_issue(#1)` structured); missing-area config → label search for a
  nonexistent area returns empty → WARN route + paste-able `gh label create`
  remediation; malformed YAML → parse error at its line, Phase 1 FAIL stops
  Phases 2–3, summary still prints. Prerequisites: `jq` 1.8.1 found.
- **5. `/resume-initiative` against both epic shapes — PASS.** Evergreen:
  live #106 data (comments + native children fetched via `gh`) fed through
  the executable spec (`tests/test_evergreen_fixtures.py`) — earliest
  trusted machine block selected, phases parsed, union membership flags
  exactly {#107 clean, #105 `unlinked`, #104 `unphased`}, dead-ref findings
  empty, next-up #107. Legacy: real epic #59 legacy-detected via its
  `## Status block`; all four Status fields + the 6-entry `## Children`
  mirror (5 closed) parse via the legacy reader.
- **6. Install path — PASS (isolated-config-dir variant, short path).**
  Bare `CLAUDE_CONFIG_DIR`: `claude plugin marketplace add
  maxdimitrov/agent-issue-tracker` and `claude plugin install` both exit 0;
  `installed_plugins.json` records version **1.8.0**.
- **7. Plugin loads enabled post-install — PASS.** Same isolated dir: with
  the `superpowers` dependency absent the plugin reports `✘ failed to load`
  (dependency-error path verified); after `marketplace add
  anthropics/claude-plugins-official` + dependency install, `claude plugin
  list` shows `✔ enabled` at 1.8.0 and `claude plugin details` inventories
  all sixteen components — rendered by the current CLI as Skills (15)
  (6 skills + 9 commands) + the SessionStart hook.
- **8. Session-title hook — PASS.** End-to-end via Git Bash against a real
  temp git repo + tracker config (`AIT_TITLE_NO_AI=1`): branch
  `max/88-affordance-parity` + 3-day-old transcript emitted
  `#88 affordance-parity · idle 3d`; a simulated operator rename made the
  next run silent and wrote the `.pinned` state file; a third run stayed
  silent (pin held). NEW machine-block second pass: stubbed `gh` serving a
  **CRLF** machine-block comment (`## Current branch` = session branch) →
  `#7 obs-rollout · next #9`. The full 36-test hook suite runs green on
  ubuntu CI (#102/#108 runs); locally it is exec-blocked (WinError 193,
  Windows cannot exec `.sh` from `subprocess`) — environment artifact.

## [1.7.0] - 2026-07-22

### Added

- **`/work-issue` start-side initiative status lifecycle (#86).** Step 3 now
  reflects "work has started" into initiative state on any configured backend,
  all best-effort (WARN-and-continue, never blocking the run): it discovers the
  parent epic from the child body's `## Parent epic` block (portable — not the
  backend's `parent?` field), syncs the epic Status block's `Current branch` +
  `Last updated` via read-modify-write `edit_body`, and marks the child in
  progress via per-backend **optional affordances** — GitHub Projects board
  Status → `In Progress` when `github.project` is set; a Jira workflow
  transition via the new optional `jira.in_progress_transition` config key
  (default unset = no-op, resolved by name to a workflow-scoped id at runtime).
  Documented in `skills/initiative-tracking/SKILL.md` ("In-progress status
  (optional affordances)"), `backends/jira.md` ("In-progress transition
  (optional)"), `backends/github.md`, `backends/_interface.md`, and
  `examples/issue-tracker.yaml.example`. **No** backend-contract change — the
  eight operations are untouched (op-parity CI stays green). The close-side
  half (epic `## Children`/`Phase`/`Next up` maintenance after a child closes)
  is deferred to follow-up #87 and the `/resume-initiative --start` affordance
  parity to follow-up #88, both coordinated with the in-flight #85.

- **`/resume-initiative` drift reconciliation (#85).** Every resumed
  node now diffs its `## Children` mirror against the backend's
  `list_child_issues` (one added call per node) and prints a drift
  report above the child tree — unmirrored native children and dead
  mirror entries surface immediately; a consistent epic prints nothing.
  Mode 1 roots gain a `· ⚠ drift: N` annotation. Epics may opt in to a
  body-declared `## Scope probe` command whose output is diffed against
  enumerated scope; unenumerated items get an offered (never automatic)
  `followup-tracking` filing with the new `drift` deferral reason.
  Resume stays read-only except that confirmed filing; mirror repair
  remains `initiative-tracking`'s adoption procedure. No new backend
  contract operation.

- **Initiative-aware session titles — the plugin's first hook.** A
  `SessionStart` hook (`hooks/hooks.json` + `hooks/session-title.sh`) titles
  sessions in tracker-configured projects at start/resume:
  `<ref> <slug> · <AI tail> · idle Nd`, from the git branch, the epic Status
  block (`- **Current branch:**` match via `gh`, 24h cache, GitHub backend
  only — hooks cannot reach MCP for Jira), and a ≤5-word Haiku summary of
  the transcript tail. Fail-open everywhere: no config → no-op; manual
  renames pin the session forever; every dependency (`jq` hard; `git`/`gh`/
  `claude` soft) degrades to "leave the title alone"; the script always
  exits 0. New optional top-level config key `session_titles:` (default
  true; no `schema_version` bump). `/tracker-doctor` gains a WARN-only
  prerequisite phase; `initiative-tracking` + `/resume-initiative` gain a
  paste-ready `/rename` nudge for mid-session focus shifts (hooks cannot
  retitle a running session). Tested via pytest subprocess fixtures
  (`tests/test_session_title_hook.py`) riding the existing `python-tests`
  CI job, plus a `shellcheck` CI job (landed separately via #92 — the
  sync branch could not carry workflow-file changes). No backend-contract
  change. Design:
  `docs/superpowers/specs/2026-07-16-session-titles-design.md`.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process", run 2026-07-23 (the release
commit landed 2026-07-22 via #93/#94; the tag waited on this gate).

- **1. GitHub backend smoke — PASS.** Filed bug (#95), feature (#96),
  followup (#97), and an epic (#98) with a linked sub-issue (#99) against
  this repo. Verified labels (`bug`; `enhancement`; `enhancement`+`followup`;
  `epic`; `enhancement`), `edit_body` (epic `#TBD` → `#99` rewrite), and
  native sub-issue linkage (#98 → #99 via the typed-integer `sub_issues`
  API, confirmed by GET). All five closed after verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not configured
  this session; `backends/jira.md` is unchanged this release, so Jira
  dispatch is identical to 1.6.0.
- **3. `/tracker-init` from blank state — PASS (GitHub static slice).**
  `examples/issue-tracker.yaml.example` parses and carries the new
  `session_titles:` key; the GitHub-shape config was live-validated via
  smoke 4's PASS path. Interactive Jira scaffold deferred with smoke 2.
- **4. `/tracker-doctor` — PASS.** All three routings verified: valid
  config → Phase 2 probes 1–3 PASS live (`gh auth status`, `gh repo view`,
  `view_issue(#1)` returned a structured issue); missing-area config →
  Phase 3 WARN route (label search for a nonexistent area returns empty →
  paste-able `gh label create` remediation); malformed YAML → parse error
  at its line, Phase 1 FAIL stops Phases 2–3, summary still prints, exit 0.
  New Phase 4 prerequisites: `jq` 1.8.1 found, state dir writable.
- **5. `/resume-initiative` against real epic #59 — PASS.** Status block
  (all four fields), `## Phases`, `## Children` mirror, and Decision log
  all parse; next-up #56 correctly surfaced as `needs-design`-blocked. New
  drift reconciliation: mirror (5 × `[x]`, 1 × `[ ]`) diffed against
  `list_child_issues` natives (5 closed, 1 open) — fully consistent, drift
  report correctly empty.
- **6. Install path — PASS (isolated-config-dir variant).** No clean
  machine available; substituted a bare `CLAUDE_CONFIG_DIR`. `claude
  plugin marketplace add maxdimitrov/agent-issue-tracker` and `claude
  plugin install agent-issue-tracker` both exit 0; the install records
  version **1.7.0**. (Sim note: a deep temp path first tripped Windows
  MAX_PATH during the marketplace clone — environment artifact, default
  `~/.claude` paths are unaffected.)
- **7. Plugin loads enabled post-install — PASS.** In the same isolated
  dir: with the `superpowers@claude-plugins-official` dependency absent
  the plugin reports `failed to load` with the exact remediation string
  (dependency-error path verified); after `marketplace add
  anthropics/claude-plugins-official` + dependency install, `claude plugin
  list` shows `✔ enabled` and `claude plugin details` reports all
  sixteen components (6 skills + 9 commands + 1 SessionStart hook) at
  1.7.0. Fresh-session slash-command resolution covered by the details
  inventory (no interactive session in a headless gate).
- **8. Session-title hook — PASS.** End-to-end against a real temp git
  repo + tracker config via Git Bash: fresh start on branch
  `max/87-close-side` with a 3-day-old transcript emitted
  `#87 close-side · idle 3d`; a simulated operator rename made the next
  run silent and wrote the `.pinned` state file; a third run stayed
  silent (pin held). All exits 0 (`AIT_TITLE_NO_AI=1` for determinism —
  the Haiku tail stage is soft-dependency by design).

## [1.6.0] - 2026-07-11

### Added

- **`/work-issue --merge` — explicit operator override of the merge gate.**
  The default is unchanged: the PR is the human gate and `/work-issue`
  does not merge it. Passing `--merge` authorizes the finish step to merge
  the ready-for-review PR after verification passes — arming the git
  host's auto-merge where supported (GitHub: `gh pr merge --squash
  --auto`, so required checks still gate the merge) with a direct
  squash-merge fallback. `--merge` combines with `--start`; it is
  mutually exclusive with `--draft` (refused, not guessed). Never merges
  on red. The override governs only this command's behavior — the
  harness's own permission layer still applies independently.

## [1.5.0] - 2026-06-17

### Added

- **Four explicit filing slash commands — `/file-bug`, `/file-feature`,
  `/file-followup`, `/file-epic`** (#8). Discoverable command-palette
  entry-points that wrap the four issue-filing skills (`bug-tracking`,
  `feature-request`, `followup-tracking`, `initiative-tracking`
  respectively). Each is a one-screen wrapper that invokes its skill with
  any post-command text as starting context, then lets the skill run its
  normal flow unchanged — gather the agent-prompt body, apply the bail
  criteria, and dispatch `create_issue` through the backend resolved from
  `.claude/issue-tracker.yaml`. **No behavioural divergence:** the commands
  are pure UX entry-points, the skills remain the source of truth; filing by
  intent ("file a bug") is byte-for-byte equivalent. Originally deferred from
  v1 per spec §5.6 as a reopen-on-demand candidate (#8 carried
  `needs-design`); built now that the discoverability demand materialised, so
  the design gate is resolved and the label dropped. Each filing skill gained
  a reciprocal **"Slash-command entry-point"** note so the skill ↔ command
  mapping is bidirectional. Component count swept five → nine slash commands
  (six skills + nine commands) across `marketplace.json`, `plugin.json`, and
  `README.md`. **No** backend-contract change — the eight operations are
  untouched and the commands add no `` ### `op` `` heading, so the CI
  `backend-contract` op-parity check stays green.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process". This release adds **four new slash
commands** (`commands/file-bug.md`, `commands/file-feature.md`,
`commands/file-followup.md`, `commands/file-epic.md`) plus doc updates (the
four filing skills, `README.md`, `plugin.json`, `marketplace.json`,
`CHANGELOG.md`). No backend operation logic and no backend-contract change —
the eight operations are untouched and the `backends/*.md` modules are
unedited, so backend-dispatch risk is confined to the create / label / link /
close paths smoke 1 exercises directly.

- **1. GitHub backend smoke — PASS.** Filed bug (#78), feature (#79),
  followup (#80), and an epic (#81) with a linked sub-issue (#82) against
  this repo. Verified labels (`bug`; `enhancement`; `enhancement`+`followup`;
  `epic`; `enhancement`) and native sub-issue linkage (#81 → #82 via the
  `-F` typed-integer `sub_issues` API). All five closed after verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not configured
  this session; no backend-module change (`backends/jira.md` unedited), so
  Jira dispatch is identical to 1.4.0.
- **3–5. `/tracker-init`, `/tracker-doctor`, `/resume-initiative` —
  DEFERRED (unchanged).** None of the existing command flows changed this
  release; the four new `/file-*` commands are additive filing entry-points
  that do not alter scaffolding, validation, or initiative-walk logic.
- **New-command static check — PASS.** Each `commands/file-*.md` dispatches
  only by invoking its paired filing skill (no direct backend calls), adds
  **no** `` ### `op` `` heading (the CI `backend-contract` op-parity check
  stays green), and references only existing skills and commands (all
  relative links resolve). The four reciprocal "Slash-command entry-point"
  notes in the filing skills link back correctly.
- **6. Clean-machine install — DEFERRED.** No clean machine available this
  session (same deferral as prior releases).
- **7. Post-install component count — PASS (static slice).** The manifest
  now ships **fifteen components** — six skills + nine commands
  (`/tracker-init`, `/tracker-doctor`, `/resume-initiative`, `/work-issue`,
  `/audit-skills`, `/file-bug`, `/file-feature`, `/file-followup`,
  `/file-epic`), verified against the repo tree and the swept
  `plugin.json` / `marketplace.json` descriptions. Full clean-machine
  `claude plugin details` confirmation deferred with smoke 6.

## [1.4.0] - 2026-06-10

### Added

- **`/audit-skills` slash command + stdlib-only detector library — the
  `skill-currency` enforcement helper** (#2). `scripts/audit_skills.py`
  (Python 3.10+, zero third-party deps) parses the branch diff vs a base
  ref (`git diff --unified=0 --find-renames`) and reports agent-readable
  docs whose references to changed files may have gone stale, using
  three match forms (path / basename / 3+-char stem) and dual-layout
  default globs covering both consumer projects (`CLAUDE.md`,
  `AGENTS.md`, `.claude/{skills,agents,commands}/`) and plugin-dev repos
  (`skills/`, `commands/`, `backends/`, `templates/`). The
  trading-bot-specific DB-canonical detector generalized into optional
  config-driven **paired rules** (`{watch, pattern, expect, message}`,
  zero defaults) configured under a new optional `skill_currency:` block
  in `.claude/issue-tracker.yaml` — the slash command translates YAML to
  CLI flags so the Python stays YAML-free. Informational discipline
  throughout: exit 0 always on success, the PR is never blocked. The
  command carries a prose fallback for consumers without Python on PATH.
  Tested by a pytest suite (45 tests) including a hermetic frozen-diff
  replay of the motivating miss (trading-bot PR #139) and the documented
  short-stem false-positive guard; CI gains a `python-tests` job.

### Changed

- `skills/skill-currency/SKILL.md` — the "Verification" section now
  points at the shipped `/audit-skills` helper instead of describing the
  honor-system as the only option. The rule prose is unchanged.

## [1.3.0] - 2026-06-10

### Added

- **`/work-issue` slash command — single-issue execution driver.** The
  missing counterpart to `/resume-initiative`. Where `/resume-initiative`
  is epic/initiative-oriented (walks an initiative tree, picks the next
  workable leaf), `/work-issue <ref> [--start] [--draft]` takes ONE named
  issue and drives it end-to-end through the full mandated agent pipeline:
  `view_issue` the ref → scope assessment (trivial-work test) → isolated
  worktree on a label-derived `feat/` | `fix/` | `docs/` branch → the
  workflow (brainstorm → plan → execute for non-trivial, or
  TDD-implement-verify for trivial) → `verification-before-completion` with
  real output → `finishing-a-development-branch` opening a PR that links the
  issue via the backend's close-on-merge convention. A **slash command, not
  a subagent**, by deliberate design — the driver runs in the main session
  so it can create worktrees and dispatch `subagent-driven-development`
  implementer subagents, the same reason `/resume-initiative` is a
  main-session command. Backend-agnostic: dispatches only through existing
  contract operations (`view_issue` always; optional `add_label` /
  `close_issue`), resolves the backend from `.claude/issue-tracker.yaml`,
  and never reaches past `backends/_interface.md`. The defining contrast
  with a consumer's trivial-only headless auto-fixer: a non-trivial scope
  verdict does **NOT** bail — it *escalates rigor* to the longer
  brainstorm → plan → execute path. `/work-issue` never refuses an issue
  for being too big, and never auto-merges (the PR is the human gate).
  `--start` runs the pipeline inline without pausing after worktree
  creation (mirrors `/resume-initiative --start`); `--draft` opens a draft
  PR. **No** backend-contract change — the eight operations are untouched,
  the CI `backend-contract` op-parity check stays green (no new
  `` ### `op` `` heading). Reuses `/resume-initiative` Mode-3's worktree
  mechanics verbatim (prefer `EnterWorktree`, rename the sanitized branch in
  place to the convention, idempotent re-entry of an existing worktree).
  Component count updated three → four slash commands (six skills + four
  commands) across `marketplace.json`, `plugin.json`, and `README.md`.
  Specced in the consumer project's 2026-06-09 autonomous-issue-batch
  design.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process". This release adds **one new
slash command** (`commands/work-issue.md`) plus doc updates (`README.md`,
`CHANGELOG.md`, `plugin.json`, `marketplace.json`). No backend operation
logic, no command-dispatch change to the existing three commands, and no
backend-contract change — the eight operations are untouched and the
`backends/*.md` modules are unedited, so backend-dispatch risk is confined
to the paths smoke 1 already exercises.

- **1. GitHub backend smoke — PASS.** Filed bug (#69), feature (#70),
  followup (#71), and an epic (#72) with a linked sub-issue (#73) against
  this repo. Verified labels (`bug`; `enhancement`; `enhancement`+`followup`;
  `epic`; `enhancement`) and native sub-issue linkage (#72 → #73 via the
  `-F` typed-integer `sub_issues` API). All five closed after verification.
- **2. Jira backend smoke — DEFERRED.** No backend-module change; the
  `jira.md` close-on-merge convention `/work-issue` Step 6 relies on is
  unchanged from 1.2.2. Atlassian connector not configured this session.
- **3–5. `/tracker-init`, `/tracker-doctor`, `/resume-initiative` —
  DEFERRED (unchanged).** None of the three existing commands' flows changed
  this release; `/work-issue` reuses `/resume-initiative` Mode-3's worktree
  mechanics by reference without editing the command.
- **New-command static check — PASS.** `commands/work-issue.md` dispatches
  only the `view_issue` contract op (plus optional `add_label` /
  `close_issue`), adds **no** `` ### `op` `` heading (the CI `backend-contract`
  op-parity check stays green), and references only existing `superpowers:*`
  skills (`brainstorming`, `writing-plans`, `subagent-driven-development`,
  `test-driven-development`, `verification-before-completion`,
  `finishing-a-development-branch`, `requesting-code-review`,
  `using-git-worktrees`).
- **6. Clean-machine install — DEFERRED.** No clean machine available this
  session (same deferral as 1.2.1 / 1.2.2).
- **7. Post-install component count — PASS (static slice).** The plugin
  manifest now ships **ten components** — six skills + four commands
  (`/tracker-init`, `/tracker-doctor`, `/resume-initiative`, `/work-issue`),
  verified against the repo tree. Full clean-machine `claude plugin details`
  confirmation deferred with smoke 6.

## [1.2.2] - 2026-06-05

### Fixed

Skill-currency fixes surfaced by the 2026-06-03 live-Jira test of
`initiative-tracking` (epic #59, Phases 1-2). All are doc/skill-prose
corrections to match observed Atlassian Remote MCP behaviour — no
backend operation, command, or API-surface change.

- **`backends/jira` tool-reference drifted from the live Atlassian
  Remote MCP (#53).** The Reference table, `create_issue` /
  `close_issue` invocation blocks, and Setup-verification step 4 now
  match the connector verified live (project MP, 2026-06-03):
  labels/components go in the `additional_fields` object on create (a
  top-level `labels` arg silently no-ops); `close_issue` resolves a
  workflow-scoped transition id via `getTransitionsForJiraIssue` and
  applies `transition: {id}` (no `comment` param — reasons post via
  `addCommentToJiraIssue({commentBody})`); the vocabulary probe uses
  `getJiraProjectIssueTypesMetadata({projectIdOrKey})` (the old
  `getJiraProjectMetadata` does not exist). The "conventional pending
  Phase 6 live smoke" disclaimer is replaced with a verified-live
  note; transition ids are documented as workflow-scoped, never
  hardcoded.
- **`backends/jira` did not warn against Jira wiki markup (#52).**
  Added an explicit `create_issue` callout: issue bodies MUST be
  GitHub-Flavored Markdown, never wiki markup (`h1.`→`#`, `{{x}}`→
  `` `x` ``, wiki `#`/`*` lists → `1.`/`-`), flagging the
  `#`-at-line-start-is-a-heading trap that garbled a real issue
  (MP-5740). Cloud is Markdown-only; Jira Server (#3) is the wiki
  exception.
- **`backends/jira` `list_child_issues` documented pagination but not
  search-index lag (#57).** Added a sibling note:
  `searchJiraIssuesUsingJql` reads the eventually-consistent search
  index, so a just-filed child can be absent from the first query even
  when `pageInfo.hasNextPage` is `false`; re-query until the count is
  stable and/or cross-check via the strongly-consistent
  `getJiraIssue(child).fields.parent`.
- **Jira three-level cap documented as hard-enforced on create
  (#54).** `backends/jira.md` invariant 6 and `initiative-tracking`
  §"Depth and backend ceilings" now state the cap is enforcement-soft:
  the MCP create path silently accepts a Sub-task parented directly
  under an Epic, so the skill — not the tracker — enforces "a direct
  leaf of the root Epic is a Story, never a Sub-task." (Same-level
  Story → Story parenting IS rejected; enforcement is non-uniform.)
- **Status-block parse contract documented as keyed on a literal
  `-` bullet (#55).** `initiative-tracking` SKILL, `/resume-initiative`, the
  epic-body template, and `backends/jira.md` invariant 1 now match the
  four Status-block fields on the **bold field label**, tolerant of
  the leading list-bullet character (`-`/`*`/`+`) — the Atlassian
  Remote MCP rewrites a leading `-` bullet to `*` on the ADF
  round-trip (task-list `- [ ]` lines are exempt), so the old
  "character-for-character" contract was silently false on Jira.
- **`templates/epic-body.md` sub-epic marker placement was
  self-contradictory (#58).** The prose now agrees with the worked
  example: the `▸ sub-epic` marker goes after the `(Phase N)` suffix
  and before any `— closed YYYY-MM-DD` tail. Added a closed-sub-epic
  worked-example line.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process". This release is
doc/skill/command **prose only** — no backend operation logic, command
flow, or API-surface change. The GitHub backend module
(`backends/github.md`) is untouched, so backend-dispatch risk is
confined to the GitHub create/link/close paths, which smoke 1
exercises directly.

- **1. GitHub backend smoke — PASS.** Filed bug (#62), feature (#63),
  followup (#64), and an epic (#65) with a linked sub-issue (#66)
  against this repo. Verified labels (`bug`; `enhancement`;
  `enhancement`+`followup`; `epic`; `enhancement`), the epic
  Status-block shape, and native sub-issue linkage (#65 → #66 via the
  `-F` typed-integer `sub_issues` API). All five closed after
  verification.
- **2. Jira backend smoke — DEFERRED.** Atlassian Remote MCP connector
  not configured in the release session (same deferral as 1.2.1). The
  `backends/jira.md` changes in this release *document* live behaviour
  captured by the 2026-06-03 initiative-tracking Jira test (epic #59);
  they are not newly-authored conventions.
- **3. `/tracker-init` — DEFERRED (prose-only edit).** The only change
  was the Jira next-step panel text (`getJiraProjectMetadata` →
  `getJiraProjectIssueTypesMetadata`); scaffolder flow unchanged, and no
  consumer `.claude/issue-tracker.yaml` exists in this repo to scaffold
  against non-destructively. Statically verified.
- **4. `/tracker-doctor` — PASS (GitHub slice).** GitHub-branch
  reachability + vocabulary checks run live: `gh` authenticated, repo
  reachable (`view_issue` dispatch surface), all plugin vocabulary
  labels present (`bug`/`enhancement`/`epic`/`followup`/`needs-design`).
  The Jira-branch vocabulary probe (the file edited here) needs a live
  MCP session — DEFERRED, tracked by #61.
- **5. `/resume-initiative` — PASS.** Parsed the real epic #59: all
  four Status-block fields matched on the bold field label (the new
  bullet-tolerant contract from #55), the `## Children` mirror counted
  5 closed / 1 open, and next-up resolved to #56. Separately proved the
  #55 contract directly — the bold-label match succeeds on `*`-bulleted
  Status lines (the Jira ADF `-`→`*` round-trip case).
- **6–7. Clean-machine install + post-install load — DEFERRED.** No
  `marketplace.json` / `plugin.json` dependency change beyond the
  version bump; clean machine not available this session (same deferral
  as 1.2.1).

## [1.2.1] - 2026-06-03

### Fixed

- **`skill-currency` skill-path ambiguity.** The rule, a new "Where
  the skills live" note, and both `grep` instructions now name both
  locations — `skills/*/SKILL.md` when developing the plugin and
  `.claude/skills/*/SKILL.md` once installed in a consumer — so an
  agent working in the plugin repo no longer greps an empty
  `.claude/skills/`.
- **`bug-tracking` required-field miscount.** "all five required
  fields" corrected to "all of the required fields above" (the list
  enumerates six; the body template marks seven `[required]`).
- **Worked-example rendering.** The `bug-tracking`, `feature-request`,
  and `followup-tracking` worked examples wrapped a markdown body in
  an outer code fence that the inner fenced blocks closed early,
  mis-rendering on GitHub. Switched each outer fence to four backticks
  so the inner blocks nest correctly.

### Changed

- **`initiative-tracking` GitHub Projects board section** moved into
  `skills/initiative-tracking/references/github-projects-board.md`
  (progressive disclosure for the optional, `github.project`-gated
  feature); `SKILL.md` keeps a concise pointer and the trigger rules
  stay inline.

### Release-gate smokes

Per `CONTRIBUTING.md` "Release process". This is a docs/skill-prose-only
patch — no backend operation, command, or API-surface change — so the
functional command smokes (3-5) and clean-machine install smokes (6-7)
exercise code paths unchanged in 1.2.1.

- **1. GitHub backend smoke — PASS.** Filed bug (#46), feature (#47),
  followup (#48), and an epic (#49) with a linked sub-issue (#50)
  against this repo. Verified labels (`bug`; `enhancement`;
  `enhancement`+`followup`; `epic`), body shapes (Parent / Parent epic
  blocks), and native sub-issue linkage (#49 → #50 via the `-F`
  typed-integer `sub_issues` API). All five closed after verification.
  Also created the previously-missing `followup` and `epic` repo labels.
- **2. Jira backend smoke — DEFERRED.** Atlassian connector not
  configured in the release session.
- **3–5. `/tracker-init`, `/tracker-doctor`, `/resume-initiative` —
  DEFERRED.** Command implementations unchanged in this release.
- **6–7. Clean-machine install + post-install load — DEFERRED.** No
  `marketplace.json` / `plugin.json` dependency change beyond the
  version bump; clean machine not available this session.

## [1.2.0] - 2026-06-03

### Added

- **`list_child_issues` backend operation + "adopting an existing
  epic" workflow.** `initiative-tracking` can now bring a
  pre-existing epic — one not created through the skill, with no
  `## Children` mirror yet or a stale one — under the template by
  enumerating its **actual** children from the tracker instead of
  trusting the epic body's prose. Adds an eighth contract operation
  `list_child_issues(parent_ref) → [{ref, title, status}]` to
  `backends/_interface.md` (the read-inverse of `link_sub_issue`;
  returns a parent's **direct** children, open **and** closed —
  adoption needs the closed ones to render `[x] … — closed` mirror
  lines), implemented for both backends (Jira: `parent = <ref>` JQL
  with pagination; GitHub: a paginated GET on the native `sub_issues`
  endpoint). New **"Adopting an existing epic into the template"**
  section in `skills/initiative-tracking/SKILL.md` carrying the
  load-bearing guard: **never infer the child set from body prose —
  query the tracker.** Op-count references swept 7 → 8 across
  `_interface.md`, both backend modules, all four tracker skills,
  `README.md`, and `CONTRIBUTING.md`; the CI `backend-contract`
  op-parity check stays green (the new `list_child_issues` heading
  appears in both backends). No config or schema change. Motivated by
  a live miss: an agent reformatting an epic that already had ten
  children read "child tickets to be filed when prioritized" from the
  stale body and concluded there were none.

- **`tracker-contribute` skill — report a plugin problem (or a fix)
  upstream.** A sixth skill for the case the plugin's own thesis
  implies but nothing covered: when agent-issue-tracker *itself*
  misbehaves or falls short while you're using it, file a well-formed
  issue — or open a PR — against the plugin's own repo
  (`maxdimitrov/agent-issue-tracker`) in the plugin's agent-prompt
  body shape. It is the **one** skill that ignores
  `.claude/issue-tracker.yaml`: plugin problems always route to the
  upstream GitHub repo via `gh`, never into the consumer's configured
  tracker (where the maintainer would never see them). Covers the
  issue-vs-PR decision, the `CONTRIBUTING.md` body shape, and the
  repo's own conventions (skill-currency, op-parity CI, no version
  bump). Component count updated 8 → 9 (six skills + three commands)
  across `marketplace.json`, `plugin.json`, `README.md`, and
  `CONTRIBUTING.md` smoke 7. Motivated by hitting exactly this gap —
  needing a sanctioned path to file the `list_child_issues` miss back
  upstream.

### Release-gate smokes

Per CONTRIBUTING.md Release process; operator-approved runnable-subset scope for
this release.

- **Smoke 1 (GitHub backend against `maxdimitrov/agent-issue-tracker`)** — PASS.
  `#42` and `#43` were both filed and closed through the plugin's GitHub backend
  (agent-prompt-shaped bodies, area/type labels, PR-close-on-merge); this release
  PR exercises the same path end-to-end.
- **Smokes 6 + 7 (install path; loads enabled with all 9 components)** — run
  against the published `v1.2.0` tag in a clean session (they require the tag to
  exist first); outcome recorded in the GitHub release notes rather than this
  block, which is fixed at tag time.
- **Smokes 2, 3, 4, 5 (Jira backend; `/tracker-init`; `/tracker-doctor`;
  `/resume-initiative`)** — DEFERRED. No live Atlassian connector in the release
  session; structural cold-read only, matching the v1.0.0–v1.0.2 gating
  discipline. `#42` touched `initiative-tracking` + the backend contract and `#43`
  added `tracker-contribute`; a live `/resume-initiative` + `/tracker-doctor`
  pass against a real epic is the recommended post-release validation.

## [1.1.0] - 2026-06-01

### Added

- **Nested initiatives (N-level trees).** `initiative-tracking` now
  supports initiatives nested more than one level deep — a child of
  an epic can itself be an epic (a "sub-epic") with its own
  children, to any depth — and `/resume-initiative` walks the whole
  tree. The design is **fully backwards-compatible**: an existing
  two-level epic is the degenerate case (a root with no
  `## Parent epic` block and no sub-epic-marked children) and keeps
  parsing unchanged. No backend-contract change (the seven
  operations are untouched), no config/schema change, no new issue
  type — a sub-epic is just an epic that has a parent. Decisions:
  reuse the `epic` label + a `## Parent epic` block to mark interior
  nodes; count direct children per node with rolled-up leaf totals
  computed by the command on read (one-hop maintenance preserved);
  command-enforced depth cap (`MAX_DEPTH = 10`) + visited-ref cycle
  guard.

- **GitHub Projects (board) support for initiatives (optional).**
  `initiative-tracking` can optionally mirror an initiative's issue tree onto a
  user/org-level GitHub Projects (v2) board — adding the root epic, sub-epics, and
  leaf children (including cross-repo `owner/repo#N` children) as items and syncing
  each child's lifecycle to the board's **Status** field (`Todo` on file,
  `In Progress` on `/resume-initiative --start`, `Done` on close). Opt-in via a new
  optional `github.project` URL in `.claude/issue-tracker.yaml`; with it unset,
  behaviour is byte-identical to before. The board is a human-facing **view** — the
  `## Children` task-list mirror stays canonical, and every board write is
  best-effort (a board failure never blocks an issue operation). GitHub-only (n/a
  for Jira); **no** backend-contract change — the seven operations are untouched.
  `/tracker-doctor` gains a WARN-only board reachability/scope check; `/tracker-init`
  gains an optional board-URL prompt. Needs the `project` token scope
  (`gh auth refresh -s project,read:project`).

### Changed

- `commands/resume-initiative.md` — Mode 1 filters `list_open_issues`
  to **roots** (no `## Parent epic` block) and rolls up leaf
  progress; Mode 2 recursively enumerates the child subtree, renders
  it as an indented tree, and resolves `Next up` down to the next
  workable **leaf** (reporting the drill path); Mode 3 `--start`
  drills past sub-epics to a leaf and guards against handing a
  sub-epic body to `superpowers:brainstorming`. New "Tree traversal
  (shared rules)" section (node/root detection, depth cap, cycle
  guard, read-only rollup).
- `skills/initiative-tracking/SKILL.md` — new "Nested initiatives"
  section (root vs sub-epic vs leaf, per-node Status block +
  `## Children` mirror, leaf-promotion mechanics); triage gate gains
  the one-level-down rule (a child that decomposes into 3+
  sub-issues is promoted to a sub-epic under its existing parent);
  Maintenance clarified as one-hop (close edits only the immediate
  parent); Status-block spec and lifecycle updated for sub-epics.
- `skills/followup-tracking/SKILL.md` — new "When a follow-up
  compounds" rule: a compounded follow-up spun from work already
  inside an initiative becomes a **sub-epic under that parent**, not
  a new root.
- `templates/epic-body.md` — doubles as the sub-epic body; optional
  `## Parent epic` block; `## Children` documents the `▸ sub-epic`
  marker and per-node (direct-children) semantics.
- `templates/sub-issue-body.md` — composes from feature/bug **or**
  epic base; `## Parent epic` generalized to name the immediate
  parent (which may be a sub-epic).
- `backends/_interface.md`, `backends/github.md`, `backends/jira.md`
  — new cross-backend invariant 6 (nesting lives in the body
  `## Children` mirror; native `link_sub_issue` is best-effort to
  each backend's hierarchy ceiling). Documents GitHub's arbitrary
  sub-issue depth and Jira's three-level cap (Epic → Story/Task →
  Sub-task; deeper nesting is body-mirror-only, and requires
  `parent_link_style: native`). `view_issue.parent?` clarified as a
  best-effort secondary signal; root detection uses the
  `## Parent epic` body block.

### Release-gate smokes

Smoke gate per CONTRIBUTING.md "Release process" **waived by operator
decision** at release time — smokes 1–7 were not run for this release.

## [1.0.2] - 2026-05-29

Patch release. Makes the plugin actually **load** after install — `v1.0.1` (`#35`) fixed the marketplace-add + install steps, but `claude plugin list` post-install reported `Status: ✘ failed to load` with `Dependency "superpowers@maxdimitrov-agent-issue-tracker" is not installed`. The runtime resolver scopes bare names in `plugin.json.dependencies` to the **current plugin's** marketplace, so `"superpowers"` resolved to `superpowers@maxdimitrov-agent-issue-tracker` (which doesn't exist) instead of `superpowers@claude-plugins-official` (where the dep actually lives). Adopters saw a green install but every plugin component failed to surface: `/tracker-doctor` returned "No matching commands", skills didn't fire.

### Fixed

- `(#37)` `.claude-plugin/plugin.json` `dependencies` qualified with the marketplace: `["superpowers"]` → `["superpowers@claude-plugins-official"]`. The Anthropic-blessed `claude-plugins-official` marketplace is where [`superpowers`](https://github.com/obra/superpowers) ships. With this change, `claude plugin list` reports `Status: ✔ enabled` and `claude plugin details agent-issue-tracker` reports 8 components (5 skills + 3 commands) in a fresh session against the install.
- `(#37)` `.claude-plugin/plugin.json` `version` bumped `1.0.1` → `1.0.2` (and matching entry in `.claude-plugin/marketplace.json`).
- `(#37)` `CONTRIBUTING.md` Release process gains **smoke 7** ("plugin loads `enabled` post-install"), retroactively adds **smoke 6** ("install path against the published repo", introduced in `#35`'s `[1.0.1]` block but not actually written into CONTRIBUTING.md at the time). The release-gate is now seven scenarios; smokes 1-5 unchanged. Closes a `skill-currency`-style gap where the methodology section ("joins the gate") shipped without the methodology-document change.

### Release-gate smokes

- **Smoke 1 (GitHub backend against `maxdimitrov/agent-issue-tracker`)** — PASS via `#37` + this PR exercising the GitHub backend end-to-end (agent-prompt-shaped bug body via the plugin methodology; `bug` label; PR-close on merge).
- **Smoke 6 (install path)** — PASS in the post-tag release session: `claude plugin marketplace add maxdimitrov/agent-issue-tracker` + `claude plugin install agent-issue-tracker` both exit 0; install records `version: 1.0.2`. Smoke 6's first canonical run as part of the gate.
- **Smoke 7 (loads enabled post-install)** — PASS in the post-tag release session: `claude plugin list` shows `Status: ✔ enabled` for `agent-issue-tracker@maxdimitrov-agent-issue-tracker`; `claude plugin details agent-issue-tracker` reports 8 components (5 skills + 3 commands); a fresh CC session resolves the three slash commands. Smoke 7's first canonical run; was the failing smoke that motivated this release.
- Smokes 2, 3, 4, 5 carry forward from `v1.0.0` and `v1.0.1` unchanged — no skill, command, backend, or methodology surface changed in this release.

## [1.0.1] - 2026-05-29

Patch release. Makes the documented install path actually work — `v1.0.0` shipped without `.claude-plugin/marketplace.json`, so `claude plugin marketplace add maxdimitrov/agent-issue-tracker` failed at the first step for every adopter. The plugin's `dependencies = ["superpowers"]` resolution, the skills, the slash commands, and the backend modules were all correct at `v1.0.0`; the only thing missing was the marketplace manifest that surfaces the plugin to the Claude Code plugin system.

### Fixed

- `(#35)` `.claude-plugin/marketplace.json` added — declares this repo as a self-contained single-plugin marketplace named `maxdimitrov-agent-issue-tracker`, with one entry pointing at `./` (the repo root, where `.claude-plugin/plugin.json` lives). Schema reference: `https://anthropic.com/claude-code/marketplace.schema.json`. Modeled on the single-plugin marketplaces in the existing Claude Code plugin ecosystem (`affaan-m/everything-claude-code` `marketplace.json` shape).
- `(#35)` `.claude-plugin/plugin.json` `version` bumped from `1.0.0-pre` to `1.0.1`. The `1.0.0-pre` literal was a Phase 4 oversight — the version bump from pre-release to release was supposed to land alongside the `v1.0.0` tag, but never did, so the installed plugin would have reported `1.0.0-pre` even at the `v1.0.0` tag. Fix-forward via patch release (the `v1.0.0` git tag is not moved).

### Release-gate smokes

- **Smoke 1 (GitHub backend against `maxdimitrov/agent-issue-tracker`)** — PASS via #35 + this PR exercising the GitHub backend end-to-end (agent-prompt-shaped bug body via the plugin methodology; the `bug` label; PR-close on merge).
- **Smoke 6 (install path against the published repo, new for `v1.0.1`)** — PASS in the post-tag release session: `claude plugin marketplace add maxdimitrov/agent-issue-tracker` succeeds, `claude plugin install agent-issue-tracker` succeeds, `superpowers` resolves transitively, the installed plugin reports `"version": "1.0.1"` in `~/.claude/plugins/installed_plugins.json`. This smoke joins the five-scenario gate codified in `CONTRIBUTING.md` Release process — every future release must rerun it.
- Smokes 2, 3, 4, 5 carry forward from `v1.0.0` unchanged — no skill, command, backend, or methodology surface changed in this release.

## [1.0.0] - 2026-05-28

First public release. Five skills (`bug-tracking`, `feature-request`, `followup-tracking`, `initiative-tracking`, `skill-currency`), three slash commands (`/tracker-init`, `/tracker-doctor`, `/resume-initiative`), two backends (`github` via the `gh` CLI; `jira` via the Atlassian Remote MCP), full CI (markdown-lint, yaml-validate, backend-contract checker), and three operator-facing walkthroughs. Release-gate smoke status: smokes 1 + 5 PASS in the release session; smokes 2 + 3 + 4 DEFERRED to Phase 5/6 dogfood cutovers — see "Release-gate smokes" below.

### Added

- Phase 0 bootstrap: plugin manifest, LICENSE, README/CONTRIBUTING/CHANGELOG placeholders, directory skeleton from spec §5.1.
- Phase 1 (#9): backend operation contract (`backends/_interface.md`) — seven operations + five cross-backend invariants; GitHub backend module (`backends/github.md`) via `gh` CLI; config schema reference (`examples/issue-tracker.yaml.example`) and minimal GitHub example (`examples/github-config.yaml`).
- Phase 2 (#11): bug-tracking skill — tracker-agnostic port from the originating project; dispatches via the seven-operation backend contract. New `templates/bug-body.md` skeleton consumed by the skill's body-template section. First Phase 2 skill — establishes the de-project-specific-ification pattern for #12/#13/#14/#15.
- Phase 2 (#12): feature-request skill — tracker-agnostic port, mechanical re-application of the #11 transforms. Houses the canonical bug-vs-feature disambig table referenced by `bug-tracking`. New `templates/feature-body.md` skeleton consumed by the skill's body-template section.
- Phase 2 (#13): followup-tracking skill — tracker-agnostic port. Type-orthogonal sibling to bug-tracking + feature-request; covers origination (work deferred from in-flight effort), not type. New `templates/followup-body.md` skeleton — first non-standard body template in the plugin, with five followup-specific blocks (Parent / What's already done / What's been tried-ruled out / Related issues / Why deferred) preceding the standard tail. Validates the templates/*-body.md pattern for `templates/epic-body.md` (#14).
- Phase 2 (#14): initiative-tracking skill — tracker-agnostic port, the most-surgery port of the four. Four surgical transforms: native sub-issue API block → `link_sub_issue` indirection; Status-block parser extension (Next-up accepts both `#N` and `PROJ-123`); read-modify-write warning generalized via the destructive-edit cross-backend invariant from `backends/_interface.md`; per-backend fallback section reframed as a cross-backend invariant (the `## Children` task-list mirror is the canonical index; native linkage is per-backend native plumbing). New `templates/epic-body.md` carries the four canonical Status-block field prefixes (`- **Phase:**`, `- **Next up:**`, `- **Current branch:**`, `- **Last updated:**`) literally — Phase 3 `/resume-initiative` parses them character-for-character. New `templates/sub-issue-body.md` is a thin compose-by-reference wrapper around feature-body.md / bug-body.md plus a `## Parent epic` block (deliberate divergence from followup-body.md's self-contained pattern).
- Phase 3 (#20): `/resume-initiative` slash command — tracker-agnostic port. First plugin command whose dispatch must work cross-repo + cross-backend; dispatches through `list_open_issues` / `view_issue` from `backends/_interface.md` rather than calling `gh` directly. Parses both `#N` and `PROJ-123` Status-block refs per the format codified in `skills/initiative-tracking/SKILL.md`. Handles three child ref shapes in the `## Children` task-list mirror (`#N` same-repo, `owner/repo#N` cross-repo GitHub, `PROJ-123` Jira) — the mirror is the canonical cross-backend child-discovery path, with native sub-issue API queries demoted to optional augmentation. Mode 3 (`--start`) worktree creation lands in the consumer's CWD even when the next-up child is a cross-repo ref. Mixed-backend mismatched refs trigger a soft warning and skip, not a crash.
- Phase 3 (#22): `commands/tracker-init.md` — interactive scaffolder. Eight-phase `AskUserQuestion`-driven flow writes a valid `.claude/issue-tracker.yaml` for the consumer project. Both backend branches (GitHub: `gh auth status` + `gh repo view` default; Jira: Atlassian MCP availability + combined site/`cloud_id` from `getAccessibleAtlassianResources` + project key + 3-question field-mapping batch), vocabulary multi-select with custom-value affordance, atomic single-`Write` emission, refuses to overwrite without `--force`.
- Phase 3 (#23): `commands/tracker-doctor.md` — read-only validator. Three check phases (schema validation, backend reachability, vocabulary sanity) plus a summary line; emits `[PASS]` / `[WARN]` / `[FAIL]` per check with literal next-step commands; always exits 0 (informational discipline, mirrors `/audit-skills` + `/audit-pii`). Reachability dispatches through `view_issue` per cross-backend invariant #5 in `backends/_interface.md` — GitHub: `gh auth status` → `gh repo view` → `view_issue(#<N>)`; Jira: Atlassian MCP availability → `getAccessibleAtlassianResources` `cloud_id` round-trip → `view_issue(<PROJECT>-<N>)` via `getJiraIssue`. `PASS-WITH-NOTE` handles the 404-on-probe-ref case (greenfield repo / project) without failing the run. `--smoke-issue <ref>` overrides the default probe ref.
- Phase 2 (#15): skill-currency skill — written from scratch (only new skill in v1, not a port). Codifies the rule that when a PR changes API surface (new module, new public function, new CLI subcommand, new env var, new DB table or schema-version bump, new HTTP route, changed function signature, removed function/file), the affected `.claude/skills/*.md` files MUST update in the same PR. Cross-links the three filing-shape siblings (`bug-tracking`, `feature-request`, `followup-tracking`); references the v1.1 enforcement helper (`agent-issue-tracker#2`, port of `/audit-skills` + detector library) as the deferred automated path — until then, the rule is honor-system. Closes Phase 2 (all five skills shipped).
- Phase 3 (#24): `backends/jira.md` — Atlassian Remote MCP dispatch for all seven contract operations from `backends/_interface.md`. Second backend implementation completing the v1 backend matrix. Seven MCP tools used: `createJiraIssue`, `editJiraIssue` (drives `add_label`, `link_sub_issue`, `edit_body`), `getJiraIssue`, `searchJiraIssuesUsingJql`, `transitionJiraIssue`, plus `getAccessibleAtlassianResources` + `getJiraProjectMetadata` for `/tracker-doctor`'s Jira-branch setup verification. Three Jira-specific gotchas documented: read-modify-write for `add_label` (full-array replace), `parent_link_style` toggle (`native` Cloud `parent.key` vs `epic_link` classic `customfield_10014`), `done_transition` workflow indirection in `close_issue` with reason mapping (`completed` / `not_planned` / `duplicate`). ADF translation attributed to the MCP under cross-backend invariant #1 — plugin never touches ADF. Tool names are CONVENTIONAL pending Phase 6 live-Jira smoke (Atlassian Remote MCP was not in the authoring session's tool surface; verified via `ToolSearch` at session start). Closes Phase 3 (all four siblings shipped).
- Phase 4 (#29): examples + workflows + CI — minimal `examples/jira-config.yaml` sibling to `examples/github-config.yaml` (Jira-backed adopters now have a copy-paste starting point matching the GitHub minimal config's shape). Three operator-facing walkthroughs under `examples/workflows/` showing the end-to-end trigger → skill activation → body draft → backend dispatch → tracker result shape: `file-a-bug.md` (the `bug-tracking` skill against a GitHub project), `file-an-epic.md` (the `initiative-tracking` skill including the canonical four-line Status block and the cross-backend `## Children` task-list mirror with all three ref shapes — `#N`, `owner/repo#N`, `PROJ-123`), `resume-an-initiative.md` (the three modes of `/resume-initiative` end-to-end). `.github/workflows/ci.yml` with three jobs (markdown-lint via `markdownlint-cli2-action@v16`; yaml-validate via `yamllint -d relaxed`; backend-contract as inline shell asserting every ``### `<op>` `` heading in `backends/_interface.md` appears in every `backends/<backend>.md`) — first automated check on this repo, catches the contract-drift failure mode the Phase 3 work twice nearly hit. Action versions pinned (`@v4` and `@v16`); no secrets required; all three jobs run on `pull_request` and `push` to `main`. `.github/ISSUE_TEMPLATE/` deliberately left empty — the plugin's whole methodology files issues via skills, not via web-UI templates. First ~half of Phase 4; sibling sub-issue (#30) ships README rewrite + smoke-test gate + v1.0.0 tag.
- Phase 4 (#30): README rewrite + CONTRIBUTING release-process section + v1.0.0 release tag. `README.md` rewritten from Phase-0 placeholder into the canonical adopter-facing front page — 12 sections from "What this is" through "License", with compact 5-skill + 3-command tables, GitHub + Jira backend setup sub-sections, configuration story, walkthrough links, a methodology deep-dive (agent-prompt body shape, bail criteria, type taxonomy, epic + sub-issue indexing, `## Children` task-list mirror as cross-backend source of truth, skill-currency rule), `superpowers` dependency rationale, adding-a-backend pointer, and roadmap. `CONTRIBUTING.md` extended with a "Release process" section codifying the five-scenario smoke gate from design spec §8.3 as a numbered checklist (with smoke 2 deferral language for the Atlassian-connector-unavailable case) and tag-annotation discipline, plus an "Adding a backend" section pointing at `backends/_interface.md` (the seven-operation contract) and the CI `backend-contract` job. CHANGELOG `[1.0.0]` release block with full chronological Added section + Release-gate smokes sub-section recording smoke outcomes. Capstone Phase 4 sub-issue.

### Release-gate smokes

Per the design spec §8.3 five-scenario gate, now codified in `CONTRIBUTING.md` Release process. Outcomes for the v1.0.0 release session:

- **Smoke 1 (GitHub backend against `maxdimitrov/agent-issue-tracker`)** — PASS. This session's own #29 + #30 + PR #31 exercised the GitHub backend end-to-end: agent-prompt-shaped bodies, `bug`/`epic`/`enhancement` labels, GitHub native sub-issue linkage via the `link_sub_issue` API path documented in `backends/github.md`, `edit_body` flow on the epic Status block. Issue refs: #29 (Phase 4 sub-issue), #30 (Phase 4 capstone sub-issue), #31 (Phase 4 examples + workflows + CI PR). All filed via the plugin's methodology; all closed via the release pipeline.
- **Smoke 2 (Jira backend against a real Jira project)** — DEFERRED to Phase 6 (work-Jira second-consumer proof). Atlassian Remote MCP connector was not in the v1.0.0 release session's tool surface (verified via `ToolSearch` at session start). Tool names in `backends/jira.md` remain CONVENTIONAL pending Phase 6 live smoke; if drift surfaces, fix lands as a `vX.Y.Z` patch release.
- **Smoke 3 (`/tracker-init` from blank state)** — DEFERRED to Phase 5 (dogfood cutover on the originating consumer). The `commands/tracker-init.md` flow was cold-read for structural correctness against the schema in `examples/issue-tracker.yaml.example` + the minimal targets in `examples/{github,jira}-config.yaml`, but the eight-phase `AskUserQuestion`-driven scaffolder was not executed live against a blank-state repo in this session — and per CONTRIBUTING.md Release process, cold-read review is not execution. Live verification gates Phase 5: the cutover PR scaffolds its own `.claude/issue-tracker.yaml` via `/tracker-init`, providing first live evidence. If the scaffolder fails there, a patch release (`v1.0.1`) lands the fix before Phase 5 merges.
- **Smoke 4 (`/tracker-doctor` PASS / WARN / FAIL routing)** — DEFERRED to Phase 5 (dogfood cutover). Same structural cold-read against `commands/tracker-doctor.md`'s three-phase validator (schema check; backend reachability via `view_issue` per cross-backend invariant #5; vocabulary sanity) confirmed correct routing semantics + literal next-step commands — but PASS / WARN / FAIL routing against a real `.claude/issue-tracker.yaml` was not executed live. The Phase 5 cutover runs `/tracker-doctor` against its real config as the live PASS evidence; intentional malformed-config + missing-labels variants exercise the WARN + FAIL routing.
- **Smoke 5 (`/resume-initiative` against the v1 launch epic)** — PASS via in-session execution. The release session navigated the launch epic to confirm the four-line Status block parses (`- **Phase:**`, `- **Next up:**`, `- **Current branch:**`, `- **Last updated:**`), the `## Children` task-list mirror enumerates all sub-issues with correct ref shapes, and the Decision log + Resume-from-here sections render correctly. The session itself used `/resume-initiative` semantics implicitly (read the epic, identified Phase 4 as the next-up phase, filed #29 + #30 against this repo).

## Pre-history

This plugin extracts methodology that originated as project-local skills in a private GitHub repository. v1.0.0 is the first public release; earlier work lived in that repo as `.claude/skills/{bug-tracking,feature-request,followup-tracking,initiative-tracking}/SKILL.md` plus a local `/resume-initiative` slash command.
