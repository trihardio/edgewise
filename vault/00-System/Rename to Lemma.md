# Rename Edgewise to Lemma

**GitHub is `trihardio/lemma` since 2026-12-24;** the old links, downloads and updater feed were checked and redirect.

**Second pass, 2026-12-24.** Rassam: "rename everything to lemma ... also the GitHub repo". This replaces most of "Keep as Edgewise" below.
- Renamed: all wording in code, docs, bots and working notes; links and the updater to `trihardio/lemma`; the workspace file; the API agent
  (`com.lemma.api`, from the next `make api-service`).
- Saved data moves by itself, once: browser keys (`ui/src/lib/oldkeys.ts`) and the desktop app's storage folder (`desktop/home.js`).
- The answer block is now `lemma`. The reader takes `edgewise` too, because saved answers contain it.
- The project folder: `scripts/rename_folder.sh`, run by Rassam with every Claude tab, VS Code and the desktop app closed.
- Still Edgewise: old records, and the stand-in `src/edgewise` (downloads v2026.12.16 and v2026.12.23 start through it; past rounds import it).

**Finished on 2026-12-23 (D-228).** The app on :8000 runs `lemma.api.app`. The sections below are the plan as it was written before the move.
- Undo copy, outside the repo: `~/edgewise-undo-2026-12-23/` (`tree.tgz` is the whole work tree before the move, `src-edgewise/` the old package).
- The question about installed desktop apps is answered: `src/edgewise/__init__.py` sends their old start command to the new code.
  A real update of an installed app was not tried.
- The answer block keeps its name `edgewise`.

Asked by Rassam on 2026-12-23: rename everything from Edgewise to Lemma, files with uncommitted work only after the other
Claude tabs finish. They gave full permission for the rename, then closed the first tab and asked for the rest to be done
by the tab that runs round 20. Commit and push were not asked for.

## Done
- "Edgewise" became "Lemma" in sentences: 558 places in 219 files that had no uncommitted work. The list is
  `data/cache/rename/pass1.txt`, the script is `data/cache/rename/names.py`.
- 903 tests nearest the change passed. The full suite has not been run.
- No folder, package, command or path has changed yet.

## When
- Start only after the tab "Repo public visibility change" says that it and its subagent are done. It was editing
  `src/edgewise/research/stock.py` and `ui/src/brief/` at 07:10. Idle is not the same as done.
- Before round 20 or after it, never during it: the round imports the package for 7 to 10.5 hours.
- Let running scans and other jobs finish first.

## Left to do
1. Save an undo point for the uncommitted work, for example a copy of those files outside the repo.
2. Sentences in the files skipped earlier: `names.py` skips every file that has uncommitted work, and the 219 files now
   count as such, so change that rule before running it again. Run it through `scripts/heavy.py`.
3. Move `src/edgewise` to `src/lemma` and change every import, `python -m edgewise`, `edgewise.` inside strings, and paths
   in comments, in `src`, `tests`, `scripts`, `ui`, `desktop`, `agents`, `config`, `docs`, the `Makefile`, `pyproject.toml`,
   `CLAUDE.md`, `.claude/skills` and the working vault notes. Strings to catch: `core/voice.py`, `research/stock.py`
   (`context()`), `core/mapped.py`, `scripts/heavy.py` and `tests/test_heavy.py`.
4. Rename `EDGEWISE_NO_SCHEDULER` and `EDGEWISE_API`, and fix the sentence in `agents/lemma/prompt.md` about the code's name.
5. Reinstall the package in `.venv` (`pip install -e`), then run `make map` and `make sync-claude`.
6. Delete `data/cache/brief/context-*.bin`: these pickles name the old package and are rebuilt on first use. Look for other
   pickles that do the same.
7. Update `~/Library/LaunchAgents/com.edgewise.api.plist`, which starts the API.
8. Run `make check`, `make test` and `make ui-build`. The API on :8000 needs a full restart, because its running command
   names `edgewise.api.app`. Then check `/health` and run one scan: scans start by module name.

## Keep as Edgewise
- The project folder: `.venv` and Claude's memory and chats depend on its path.
- The GitHub repo `trihardio/edgewise`: `desktop/update.js` reads updates from it.
- The storage folder `Application Support/Edgewise` and the browser keys that start with `edgewise.`: they hold saved data.
- Old records: backtests, journals, past decisions, research ledgers, past rounds and `docs/archive/`.

## Check before the next release
- An installed app starts `edgewise.api.app` from its own `desktop/main.js`. If an update replaces only the Python code, that
  app will not start after the move. Not checked yet.
- Saved answers may contain the `edgewise` answer block. If its name changes, the reader should accept both.
