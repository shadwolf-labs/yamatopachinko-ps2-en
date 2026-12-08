# Yamato PS2 (game 4) translation - project guide

English fan translation of the Japanese PS2 game *Fever 7: Sankyo Koushiki Pachinko Simulation* (Sankyo /
International Card System 2003, SLPS-20265, a CD), a pachinko simulator whose machines include *CR Fever Dai
Yamato* (Leiji Matsumoto's "Great Galaxy" series Yamato) next to the Lucky Bell machines. Translation only,
not a port: it stays a PS2 game, released as an xdelta patch. Done exactly the way games 1-3 were (../Game 1,
../Game 2, ../Game 3: read their CLAUDE.md, NOTES.md and docs/ for every rule and method; don't edit those
folders). **Different engine from games 1-3** (not BEC): their PS2 tools carry over, their format tools don't.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons.
- When they must do something: one step at a time, wait for them to confirm.
- Never claim something works without proof (screenshots, test runs, memory checks); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing).

## Ground rules
- Never modify, move or rename the .bin/.cue. Work on copies; every test disc is a new file (reuse test_j.bin).
- Only translation-related changes. Must work on a real PS2 (burned CD and usual loaders): no
  emulator-only tricks; respect PS2 memory, timing and disc-reading limits.
- Wording: Star Blazers dub where it matches; names and terms from docs/GLOSSARY.md (start: game 3's glossary
  for Yamato terms; Dai Yamato and pachinko terms added there). Subtitle all speech, not songs; no theme-song
  title card. Don't move subtitles; black box behind ours if they overlap the game's captions.
- "Translation by shadwolf-labs" on the title screen. Reviews: at most two scenes per viewing, a group's pending
  fixes reviewed together, jumps/states for each scene, feedback in REVIEW_LOG.md.
- PCSX2 automation stays invisible: hidden desktop "yamato4_capture", screenshots of the emulator window only,
  never take focus. Use only the private copy in captures\pcsx2 (PINE port 28128). Never touch
  D:\pcsx2-v2.0.2-windows-x64-Qt, the user's PCSX2 settings in Documents, games 1-3's PCSX2 copies (a game 3
  PCSX2 may be running: leave it alone), nor the Headhunter or PS1 project folders (copy, don't edit).
- Git: user shadwolf-labs, 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step.
  Never commit game data or anything extracted from it (work/, extracted/, captures/, out/, test discs, xlsx).
- Release: xdelta patch against the Redump image (the .bin), repo
  https://github.com/shadwolf-labs/yamatopachinko-ps2-en (given by the user), v1.0. Push only when they say so.
  In the README and all public text the game is called **Dai Yamato Fever 7**.

## Every task
- At the end of every task, update docs/progress.md (finished, learned, didn't work, next step) without being asked.
- Working unattended: don't stop to ask. Take the option most consistent with docs/PLAN.md, the user's
  decisions (games 1-3's carry over unless they say otherwise) and their DECISIONS.md, log it in
  docs/DECISIONS.md with how to reverse it, note anything only the user can decide in docs/progress.md,
  and move on (work around a blocker or switch to another task rather than halting).

## Folder layout
- `NOTES.md` technical findings (formats, addresses). Read first. `docs/PLAN.md` milestones + open decisions;
  `docs/progress.md`; `docs/DECISIONS.md`; `docs/GLOSSARY.md`; `REVIEW_LOG.md`.
- `tools/` our tools (Python 3). `tools/game.py` names this game's disc. `tools/ps2/` game-independent PS2
  tools (from game 3), `tools/capture/` hidden desktop, `tools/re/` Ghidra scripts, `tools/from_ps1/` PS1 tools
  kept for reference/reuse. Key: `tools/run.py` scripted invisible PCSX2 runs; `tools/sjscan.py` Shift-JIS text.
- Not in git: `work/` (disc files, scans, memory dumps), `captures/` (PCSX2 copy, screenshots, states), `out/`
  (Ghidra), `devtools/` (use game 1's copy: ../Game 1/devtools), test discs.
- Python: `python -X utf8 -I tools/X.py`; tools that need Pillow or numpy run without `-I`.
