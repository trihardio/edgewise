# Bot pictures of your own (optional)

The app draws every bot itself: low-polygon people with small painted textures, in the manner of a PlayStation 1 game
(`ui/src/cabin/`, Decision Log D-237). Nothing has to be put here.

A PNG named `<bot-id>.png` in this folder replaces that bot's face beside its name and on the workflow map. The room on the
Desk and the working figures always use the drawn person. The path is set by `avatar:` in each `agents/<bot>/agent.yaml`.

Each bot is a character with a job, **not** a robot mascot (`../../references/avoid/04-cute-vector-robots.png`), and not a
smooth clay figure either: both were tried and turned down.
