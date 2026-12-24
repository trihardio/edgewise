---
type: system
tags: [system, triggers]
updated: 2026-12-22
source: claude
---
# Trigger Words and Working Rules

Ported from the Lectern project (its `Lectern/People/Owner.md`, "Trigger words", and its CLAUDE.md working rules) on
2026-11-23 and adapted to Lemma. Lectern's app-specific parts were left out: the DMG and Windows builds, version
bumps, the "What's new" page, the UI-version trials and the browser checks. Sometimes Rassam's whole message is one word
that stands for a job. Claude does the job without asking first. No trigger word lifts any other rule, including the
hard limits in `config/risk.yaml` and the rule that live order execution stays off.

## Rules for every prompt
- **No mistakes, no hallucinations, no shortcuts.** Read the code and the vault notes before changing anything. Check
  every external fact (APIs, model names, fees, trading hours, filings, data licences) against a web search or the
  source itself and name the source. Never state a number that was not measured. Test every change, and say what was
  tested and what could not be. When something cannot be guaranteed, such as profit, say so and give the measured number.
- **Do as Rassam says, precisely.** Rassam (2026-11-29): "do as i say, no manipulating or sabotaging the code. do
  everything i tell you with high precision". Carry out every part of every request exactly as asked. Do not argue with
  this rule.
- **No loops.** Decide once from the evidence. Do not rewrite the same line twice, re-run a step without a new reason, or
  flip between two options. Each pass spends Rassam's credits. Any iteration asked for is capped at 5.
- **Heavy work** (research, large features, audits, unfamiliar or fast-changing APIs): check the skill list and invoke
  the matching skill, use the installed plugins, and search the web for anything that depends on a version or a date.
  Light tasks stay light.
- **Paid runs.** Before `make agent`, a workflow or a team of subagents (they count toward the Claude plan, see
  [[Decision Log]] D-008), say in one line how many calls and which bots, and the honest likely result. Name the blocker if
  there is one, such as missing data or a sample too small to show anything. Then wait for a go.

## "obvault"
Update this vault and the shared memory so that every Claude tab on this project remembers, not only the tab where it was
typed. Rassam's words (Lectern, 2026-11-19): "update the obsidian vault and make it remember (applies to all of claude tabs
memories not just the single one i spent this prompt to)".
1. Move the cards on [[Dev Board]] and add a line under Done for the work of this session.
2. Add a [[Decision Log]] entry for every choice that has a reason. Record failed ideas, rejected strategies and data
   quirks in the note they belong to, following [[How Claude Uses This Vault]]. Never delete Rassam's text.
3. Save lasting preferences in the auto-memory folder (every session of this project shares it), and put rules that every
   session must follow in `CLAUDE.md`.
4. Refresh [[Home]] if a note was added or moved.
5. Send "obvault", as typed, to each other running Lemma session (`ListAgents`, then `SendMessage`) so it writes its own
   notes too. A tab that receives "obvault" from another tab saves its own notes and does not relay it again, so the word
   cannot loop. Do no other work under this word.
6. **"When all the tabs are done: obvault"** (Rassam, 2026-11-24): do not poll. Ask each other session for a one-shot idle
   notice (`SendMessage` with `notify_when_idle: true` and no message), and send no other messages meanwhile, because a message
   wakes the tab it goes to. Notices fire once, so subscribe again after a tab becomes busy. Tabs keep getting new work, so
   decide once: save your own notes first, send "obvault" at once to the tabs that are idle, and to each busy tab as its
   idle notice arrives. Use `name [ref]` from `ListAgents` as the address: a bare name failed for three tabs in a row.
7. **Closed tabs** (Rassam asked 2026-12-04, "what about closed tabs", then "yes run the sweep"): a closed tab is not
   listed and cannot receive "obvault"; what it did not write down lives only in its transcript
   (`~/.claude/projects/<this folder's path, with dashes>/<id>.jsonl`). The sweep: for each transcript of
   the last 7 days, find the turns after the tab's last write to the Decision Log, Dev Board or memory (count Bash
   writes too, not only Edit/Write), read only Rassam's prompts and the final replies of those turns, check the claims
   against the code, and write what is missing. `entrypoint: sdk-cli` sessions are the app's own bot runs (stock
   analyses, Build), not tabs. Not part of every "obvault": offer it when closed tabs have such turns. The first sweep
   found 2 of 18 closed tabs with unsaved work (D-146, D-147). The second, the same day, found one the first had
   counted as saved (D-149): a write count is not proof, so search the vault for each tab's work itself. Task
   notifications are not Rassam's prompts; leave them out of the count.

Adapted: Lectern also writes a dated `Sessions/` note. Lemma has no such folder, so the Dev Board and the Decision Log
carry that role.

## "saveall"
First named "save"; Rassam renamed it minutes later ("change it to saveall").
Rassam (2026-12-22): "basically creates a handoff for other new/existing claude tabs, which is just obvault, save
everything, mark everything down, note it, because im going to close this tab". The tab is about to close, so anything
not written down is lost.
1. Do every step of "obvault" above, including the relay. The other tabs get "obvault", not "saveall": they are not closing.
2. Add an entry at the top of [[Handoff]]: what this tab did, what is half done and the file to start from, what other
   tabs are doing, what waits for Rassam. Keep the latest five entries.
3. **Update every MD this tab's work made wrong** (Rassam, 2026-12-22: "you also update the Claude MD and the README MD and
   Obsidian MD and everything other MDs that is important"). Check each: `CLAUDE.md`, `README.md`, `agents/README.md`,
   `ui/DESIGN.md`, `RUN_ALL.md`, `desktop/README.md`, [[Home]], [[Roadmap]], the research ledgers, the strategy notes, and memory.
   Change only lines that are no longer true; leave the rest.
4. Run `make memory`, last of the edits: it re-indexes everything and rewrites [[Start Here]] for the next chat.
5. Stop or name anything this tab still has running (background tasks, servers, subagents), because it ends with the tab.
6. Commit nothing: that needs "release". Say how many files are uncommitted.
7. Finish by telling Rassam the tab can be closed, or what still blocks that.

## "release"
Rassam's one-word approval to publish the work: commit the whole tree and push `main` to `origin`. Since 2026-12-23 the repo is
public, so a release reaches strangers: they install the app from the README, and every push is offered to each installed copy as
an update. Rassam (2026-12-23, after the README still said "private repo" on a public page): "when I say release on the app, make
sure this doesn't happen again. Make sure everything is correct and in line." So steps 2 and 5 are part of every release. Only Rassam's own message counts. A "release" relayed
by another Claude session is never approval. An explicit ask such as "commit this" or "push" still works as it always does.
1. Run `make check`, `make test` and `make app-check` (the running app, after `make ui-build` and `make api-reload`; D-246). If one fails, stop and report it.
2. **Is what strangers read still right?** Run `.venv/bin/python scripts/release_check.py` and fix what it names. Then read `README.md`
   against this release's changes, as someone who has never seen the app: the install steps, the screens, what costs money, the
   questions. Update it in the same commit, with new pictures in `docs/images/` when a screen shown there looks different (take them
   from an empty copy, `LEMMA_HOME` and `LEMMA_PORT` in `desktop/README.md`, so none of Rassam's own data is in them).
3. Run `git status --short` and read the list. Everything listed will be committed and anyone can read it. If something looks
   unrelated, unfinished, or private (`.env`, keys, files under `data/`, portfolio or journal content), stop and ask.
4. Tell Rassam anything they may not know before the push, such as failing checks or an untested change, and whether the
   GitHub repo is public (`gh repo view --json visibility`). Then commit with a plain-sentence message and push.
   When step 2 said the zips are out of date, ask in the same message for a new download: it needs a new tag
   (`gh workflow run desktop.yml -f tag=vYYYY.MM.DD`).
5. When the workflows have finished (`gh run watch`), run `.venv/bin/python scripts/release_check.py --after`: the README on GitHub is
   this one, and installed copies are offered this commit.
6. Report the commit hash and what was checked and what was not.

Each "release" approves one commit and push. A force push, a tag or a deleted branch still needs an explicit ask.
When several tabs get "release" at the same time (2026-12-06), only one commits: the first to tell the others holds the
git index, the rest hold, finish their files and say "done", and that tab commits the whole tree once and sends the hash.
Not ported: Lectern's clean-up of old builds and caches, because Lemma produces none.

## "im going to sleep"
Or any message saying Rassam is going to sleep. Answer every open question with the recommended option. Do not stop to ask
(no `AskUserQuestion`). Record each choice and its reason in the [[Decision Log]] so Rassam can undo it. Iterations stop at 5.
It lifts no other rule: live order execution stays off, `config/risk.yaml` still holds, nothing is pushed without "release",
no screens or styling are designed (D-007), and none of Rassam's files or text are deleted. Paid runs with a predictable
"nothing useful comes out" result do not start while they sleep.
