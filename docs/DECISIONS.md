# Decisions taken while working unattended (game 4)

Games 1-3's decisions (../Game 1/docs/DECISIONS.md, ../Game 2, ../Game 3) carry over unless listed here. Each
says how to reverse it.

1. **PCSX2 copy on PINE port 28128, hidden desktop "yamato4_capture"**, program files copied from game 3's copy
   (no saves, states or settings), same SCPH-70004 BIOS. Never clashes with games 1-3 (28125-28127).
   Reverse: PORT in tools/ps2/pcsx2_setup.py, NAME in tools/capture/hidden_desktop.py, rerun pcsx2_setup.py.
2. **Only the game-independent tools copied** from game 3 (tools/ps2, capture, re, from_ps1, run.py, vag.py):
   games 1-3's format tools are for the BEC engine and don't apply. Reverse: copy more from ../Game 3/tools.
3. **Test runs open the .bin directly** (PCSX2 2.x refuses the .cue). Reverse: tools/game.py ORIGINAL.
4. **Redump match checked against the libretro copy** of the Redump database (as games 1-3), and confirmed on
   redump.org itself (http only; disc 91284: CRC ca6c2758, MD5 33e2b393..., 531,265,056 bytes).
5. **Speech recognition with Whisper large-v3, --compute_type float32** (as game 3) on all voices, the Dai
   Yamato sounds and the four movies, to find what needs subtitles. Reverse: none needed (work/asr only).
6. **Program text translated by helper agents, one per character** (as games 2-3), from docs/translation_brief.md;
   checked by tools/entext.py (fit, letters, waits/page breaks). Reverse: edit script/en/*.json.
7. **Lines too long for their slot move** into space freed by other lines, and every pointer to them is updated
   (164 moved); the chatter window's real size (48 letters x 3 lines) is used instead of the Japanese length.
   Reverse: LIMITS / limits() in tools/entext.py.
8. **Contest names shortened where only 18 letters fit** (data screen): "Kakuhen Streak", "Big Dry Spell".
   Reverse: script/en/menus.json 266B70 / 266BC0.
9. **Title screen**: 公式パチンコシミュレーション -> "Official Pachinko Simulation" on the same strip, "Translation by
   shadwolf-labs" above the copyright line (script/pictures/title.json). Reverse: delete that file.
10. **Our private PCSX2 copy waits up to 3 minutes for start-up** (other sessions kept the graphics card at ~100%);
   the software renderer was tried and then put back to hardware (Renderer = -1) once the card was free.
   Reverse: tools/ps2/pcsx2_ctl.py wait_ready timeout.
11. **Our speech-recognition job was stopped** (1 of 47 files done in over an hour on the busy graphics card);
   rerun when the card is free (command in docs/progress.md). The other sessions' Whisper jobs were left alone.
12. **Records-screen counters %d発 / %d回転 show the number alone** ("1234" instead of "1234 balls"): the code
   addresses them directly (they can't move), %d回転 has 8 bytes, the column is 6 letters wide, and the column
   headings (pictures) already say Payout / Spins. Reverse: script/en/menus.json 2669C0 / 2669E8.
13. **Machine screen words redrawn in English** (Dai Yamato narration and jitan/kakuhen/END cards, Lucky Bell speech
   pictures) in bold lettering inside each original block (script/pictures/dy_lcd.json, lb_lcd.json); the frames have
   no palette of their own, so they are edited as brightness values. Reverse: delete those files.
14. **Rivals' voices (VOICE.BIN) get no separate subtitles**: speech recognition shows each clip speaks the chatter
   line shown on screen at the same time (e.g. 早く始めようぜ = message 2674B0), which is now English (as game 1's
   battle voices: subtitles only where the game shows no text). Reverse: none needed.
15. **Movies with no speech get no subtitles; burned-in Japanese gets an English caption drawn under it** in the
   frame (no black bar exists in these movies to hold it); black box only where the background is busy.
   Copyright lines and the 大ヤマト logo are left as they are (as on the title screen). Reverse: script/moviecaps*.json.
16. **Dai Yamato machine-screen clips (DYMOV.BIN) captioned the same way as the movies** (2026-12-07, user: "tackle
   that"): the overlay's IPU player (OL_DY.BIN, $1AD356C) calls our CAP_IPU, which draws into the decoded frame.
   Clips with text: 28 (idle demo: narration + 原作 credit), 45 (story prologue), 31-34/36-39/41-44 (character
   cards). Their letters are bigger and drawn 1.45x taller because the machine shows the clips squashed. Card
   captions (name / post / home and age) sit in one black box over the big katakana name, under the post line;
   the prologue sits in a box at the top while the Japanese scrolls up. Character and place names are read from
   the katakana (Japanese name order) and are unconfirmed. Reverse: delete script/moviecaps_dymov.json (the
   overlay is then left untouched).
17. **Our caption block moved from $1FE0000 to $1FD0000** (the bigger letters need ~63 KB): still in the free area
   between _end $1FC0C80 (every overlay ends at or below it) and the stack's lowest point $1FE8000, leaving 64 KB
   above _end for the C library's stdio buffers. Reverse: ORG in tools/moviecap.py.
18. **The user's controller settings**: captures/pcsx2/inis/PCSX2.ini.controller (pad + sound + stick dead zone
   0.25); PCSX2.ini.keyboard_only for our automated runs. The camera pan the user saw is the game's own (same on
   the original disc). Reverse: copy the wanted file over PCSX2.ini.
19. **Published as a single fresh commit** on branch `main` (orphan branch: the older commits contain the
   Windows user-folder path in a few helper scripts and briefs, now made relative). Local `master` keeps the full
   history; later releases are committed on `main`. Reverse: push master instead (would publish those paths).
20. **1.1: no Japanese left on screen** (user, 2026-12-07: "There should be no untranslated japanese left"). This
   reverses the "left as they are" part of 9 and 15: the title-screen copyright lines (IMAGE #002), the Dai Yamato
   movie's end logo and copyright line (captions, "(C)" because the caption font is ASCII only), the cabinet
   side-rail plates (script/pictures/cabinets.json, names turned to the plate's slant; the unreadable 3 px spec
   line is wiped), the parlour sign 御晴度 -> "Ohareido" (signs.json), Lucky Bell ribbons, the You Win/Lose "Next",
   the reel-symbol tiles 通/確 -> N / K (normal / kakuhen symbol). Kept: the hiragana/katakana name-entry grids
   (they are the letters the player types). Reverse: the files named, git history.
21. **Dai Yamato machine voices subtitled on the play screen**, just under the machine's screen (y 356), white
   letters on a dark strip, while the line is spoken (2-3 s), drawn by the game's own sprite system from letters
   added to the play-screen atlas. Tried first: the game's font (its texture is overwritten during play) and the
   machine's own screen (works only during video clips, but most lines come during the reel spin). Only clips
   that clearly hold speech are subtitled; DY_43 "3..." is inferred from the countdown; DY_40_m's opening
   shout is too unclear and is left out. Reverse: delete script/voices_dy.json and
   script/pictures/voice_strips.json (no hooks are then made).
