---
name: next
description: Decide the next Edgewise build step from the Dev Board, TODO and Roadmap, then keep the board in sync while working.
---

1. Read `vault/00-System/Dev Board.md`, `TODO.md`, `vault/00-System/Roadmap.md`, `RUN_ALL.md`,
   and new entries in `vault/05-Inbox/Ideas.md`.
2. Propose the **next 1–3 build steps** (smallest valuable first), each with: why now, files touched,
   how we'll know it works (test / command). Flag anything blocked on Rassam (from TODO.md).
3. When he agrees: move the card to **Doing**, build it (tests first), run `make test` and `make map`,
   then move it to **Done**, tick the Roadmap, and add anything he must run locally to `RUN_ALL.md`.
4. Triage Ideas inbox entries into Dev Board cards when they're clearly build work.
