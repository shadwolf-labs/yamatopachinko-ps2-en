# Plan (game 4: Fever 7) - same kind of milestones as games 1-3

Each milestone gives something to see in PCSX2. Game 4 is a new engine (Sankyo / International Card System),
so tools are new except the PS2 ones (disc, PCSX2 automation, Ghidra).

| # | Milestone | State |
|---|---|---|
| 0 | A good disc image (Redump match) | done 2026-12-06 (exact match) |
| 1 | Tools set up: disc read, private PCSX2 (port 28128), Ghidra with the program's own symbols, picture archives unpacked and repacked (CPXa) | done 2026-12-06 |
| 2 | First English on screen (proof) | done: English help lines in the Option screen (captures/m2/sheet.png, memory poke) |
| 3 | Test-disc builder: program text in place, pictures repacked, files moved/grown on the CD (+ sector tables in the program) | program text in place done (tools/build.py -> test_j.bin, EDC/ECC rebuilt; captures/m3); pictures to do |
| 4 | Program text translated (1,874 messages: menus, help lines, memory card, rules, rivals' chatter, shop clerk, profiles) | 42 done (Option help, memory card: script/en/system.json) |
| 5 | Picture words: title screen + "Translation by shadwolf-labs", menus, button bars, machine descriptions, HUD, Dai Yamato and Lucky Bell LCD captions | to do |
| 6 | Speech: rivals' voices (970 clips, text already on screen?), Dai Yamato machine voices (SOUND_DY), opening/ending movies (OPMOV, OP2MOV, ENMOV, FP01_B) | speech recognition running |
| 7 | Check every screen in PCSX2 (modes: Strategy/Research, Ranking battles, extras, diary, memory card) | to do |
| 8 | User reviews (two screens/scenes per viewing), fixes | to do |
| 9 | xdelta patch v1.0 against the Redump .bin, GitHub release (ask first) | to do |

## Decisions made by the user (2026-12-06)
1. Fever 7 is the right disc for game 4.
2. Translate the whole game (all machines, modes and the rivals' chatter).
3. Keep the game's own fixed-width English letters.
4. Title screen subtitle "Official Pachinko Simulation" + "Translation by shadwolf-labs".
5. Pachinko terms as in docs/GLOSSARY.md (jackpot, reach, kakuhen, jitan ...).

6. **Repo**: https://github.com/shadwolf-labs/yamatopachinko-ps2-en; push only when you say so.
7. **Public name**: in the README, release notes and other public text the game is called **Dai Yamato Fever 7**
   with the original title mentioned once, in brackets, for searchers: *Fever 7: Sankyo Koushiki Pachinko
   Simulation* (フィーバー７ ＳＡＮＫＹＯ公式パチンコシミュレーション), SLPS-20265 (user confirmed). The in-game title screen is unchanged by this.

## Still open
- Nothing at the moment.
