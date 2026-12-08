# Progress (game 4)

## 2026-12-06
**Finished**
- Disc checked: exact Redump match ("Fever 7 - Sankyo Koushiki Pachinko Simulation (Japan)", CRC32 CA6C2758).
- Project set up as games 1-3: CLAUDE.md, NOTES.md, docs/, REVIEW_LOG.md, git; game-independent tools copied
  from game 3; own PCSX2 copy (port 28128, hidden desktop "yamato4_capture"). The game boots and is
  screenshotted invisibly (captures/boot/sheet.png, captures/explore1/sheet.png).
- Program analysed in Ghidra: it ships with its full symbol table and debug info, so every function has its
  real name (font, messages, file lists, Dai Yamato reach scenes).
- Text found: plain Shift-JIS in the program, 1,874 messages, ~24,600 characters (tools/textscan.py ->
  work/text_ja.tsv). Most is the Ranking-mode rivals' chatter (729 messages).
- Pictures: compression (CPXa) cracked both ways (tools/cpx.py), file tables read (tools/imgarc.py), all
  1,006 pictures extracted (work/png). Most visible Japanese (menus, buttons, help bars, machine
  descriptions, HUD) is in pictures.
- Proof of English on screen: English help lines in the Option screen, in the game's own letters
  (captures/m2/sheet.png; memory poke, no disc built yet).
- Sound: 970 voice clips (nine rivals x 102 + clerk), 87 Dai Yamato machine sounds, 4 movies with sound; the
  47 Dai Yamato LCD movies are silent. All converted to WAV (tools/vagbank.py, tools/movie_audio.py).

- Test-disc builder: tools/build.py -> test_j.bin (+ .cue). Program text goes in place; changed CD sectors get
  their error-correction bytes rebuilt (checked identical on 3,000 original sectors), so a burned disc reads
  like a pressed one. First 42 English messages (Option help, memory card) checked in PCSX2 from the disc,
  button marks included (captures/m3/sheet.png).

**Learned**
- Not a BEC game: a new engine, so new format tools; the PS2 tools and the working method carry over.
- The Yamato content is the Dai Yamato machine's LCD pictures, animations and sounds, not program text.
- The game's own English letters are fixed-width 12 px (typewriter look).

**Didn't work**
- PCSX2 2.x won't open the .cue ("Unable to identify the ISO image type"): the tools open the .bin.

**Next**
- Speech recognition results (running, slowly: two other sessions' Whisper jobs share the GPU): which
  voices/movies need subtitles (rivals' lines are probably already shown as text).
- Picture rebuild in the builder (repack CPXa into the same sectors; the sector tables in the program allow
  moving a picture that grows).
- After the user's answers (PLAN.md decisions 1-2): translate the program text (helpers, as games 2-3), then
  the pictures.

**Only the user can decide / do** (docs/PLAN.md "Decisions needed")
- Is Fever 7 the disc you meant for game 4? Whole game or Dai Yamato only? Fixed-width English letters OK?
  Subtitle wording "Official Pachinko Simulation"? Pachinko terms? Repo name.

## 2026-12-06 (2) - all program text in English, title screen

**Finished**
- All 1,043 program messages in English (script/en/*.json): rivals' and clerk's chatter (one helper per
  character), menus, names, profiles, diary/memory-card windows. tools/entext.py: 0 problems; the builder fits
  them all (164 long lines moved, 9 KB still free).
- Proof in PCSX2 from the built disc (captures/m4b/sheet.png): Gaugero's profile in English, the data screen
  with the player name and contest name (contest names then shortened to fit 18 letters).
- Picture editor tools/picedit.py (erase old letters, draw English, repack) built into tools/build.py. Title
  screen done: "Official Pachinko Simulation" + "Translation by shadwolf-labs" (captures/m4c/sheet.png
  frame 10, from the disc).

**Didn't work**
- Further PCSX2 runs stalled: the graphics card is at ~100% from other sessions' speech-recognition jobs (start-up
  took 40-160 s, the game crawled). Switched our copy to the software renderer; still slow while the card is busy.
  Our own Whisper job was stopped for the same reason (rerun later: see the command in the git log of this file's
  previous entry / tools; output to work/asr).
- Loading a save state made with an older test disc restarts the game: always test new discs from boot.

**Learned**
- Picture inventory (work/sheets/*.png contact sheets): IMAGE.BIN (108 pictures) holds every menu, with Japanese
  in about 50 of them (mode names, button bars 選択/決定/戻る, headings, machine descriptions #028, research
  modes, pause/settings panels, data-screen labels). The Lucky Bell / Dai Yamato machine archives
  (LBLMPIMG/LBLCDIMG/DYLMPIMG/DYLCDIMG) mostly decode as noise with the menu settings: a different pixel format
  (probably 4-bit or another swizzle) to work out before checking them for text.

**Next**
- Pictures: the IMAGE.BIN menus, one group at a time (button bars first: they're on every screen), each checked in
  PCSX2. Then the machine archives' format.
- Check the chatter screens in PCSX2 when the card is free (route: New Game > Ranking > character > name >
  data screen > parlour).
- Rerun speech recognition when the card is free.

**For the user** (nothing needed now; questions for the first review)
- Helpers' doubtful lines: Uha-Uha Campaign and "Check Nails screen" (clerk); "Dammit!" for がっでーむ and
  "nori-nori" (Roy); Yuta's "one-off jackpot" / "normal jackpot" for non-kakuhen jackpots, his Time Attack reply
  (2725E0) and the "dry spell all his life" joke (2731A0); Arisa's "can't show my skill" (268DB0, maybe a typo in
  the Japanese); Sayaka's "start pocket" for チャッカー and "Even at 1/50" (26EAB0).
- Repo: decided, https://github.com/shadwolf-labs/yamatopachinko-ps2-en (nothing pushed yet).

## 2026-12-07 - pictures, machine screens, movie captions

**Finished**
- Chatter checked in PCSX2 from the built disc (captures/m5): the clerk's welcome, Arisa's challenge and advice lines
  in English in the parlour. Route from boot: New Game > Ranking Mode > character > name > room menu
  (View Data / Go Play / Save / Quit) > Go Play > parlour.
- Menu pictures (IMAGE.BIN), by four helpers from docs/picture_brief.md: menus (13 pictures), play screens (11),
  study screens (12); ranking group still running. Their generator scripts are in tools/picgen. Seen in PCSX2:
  warning screen, game mode menu with its button bar (captures/m6, m7).
- Machine screens: the 3D cabinet textures (*LMPIMG) are art only; the screen frames (*LCDIMG) have Japanese in
  5 Dai Yamato cards (narration, jitan/kakuhen/END) and 3 Lucky Bell speech pictures: redrawn in English
  (script/pictures/dy_lcd.json, lb_lcd.json). Not yet seen in the game (they show during jackpots).
- Movie captions: tools/moviecap.py draws English into each decoded movie frame (extra program block at
  $1FE0000, laid over unused debug data in the program file so the file keeps its size). The Dai Yamato
  opening (Extras > Fever Dai Yamato Movie) shows "A.D. 3199" and the narration in English, proven in PCSX2
  (captures/m7). Ending credits: helper running (script/moviecaps_ENMOV.json).
- Counters %d発 / %d回転 show the number alone (decision 12).

**Learned**
- Save states are filed under the program's checksum: each rebuilt disc needs a fresh run from boot.
- Machine archives: a run of images followed by a run of the same number of palettes; the screen frames have no
  palette (greyscale, tinted by the game). The 47 DYMOV clips and the big entries are IPU movies ("ipum").
- Speech recognition: the four movies have no speech (only music: Whisper's "ご視聴ありがとうございました"
  hallucinations). The Dai Yamato machine has short voice lines (戦闘体制に入れ! Battle stations!, 大ヤマト砲、
  発射! Fire the Yamato Cannon!, もらったぜ!, 私に勝てるかな?, a 4-3-2-1-zero countdown...).

**Next**
- Ranking pictures (helper) and ending credits (helper): review previews, build, check in PCSX2.
- Dai Yamato machine voices: subtitles while playing (needs a hook where the game draws its screen; the
  rivals' voices in VOICE.BIN: recognition still to finish, to see whether they say what the text shows).
- Movie captions: "Original story: Leiji Matsumoto" (57-60 s) not yet seen in a capture.
- First review for the user (two scenes per viewing).

## 2026-12-07 (2) - all pictures in, credits, checks

**Finished**
- All four picture groups done (51 IMAGE.BIN pictures + 8 machine-screen frames). Seen in PCSX2 from the built
  disc: game mode, machine select (both screens), study mode, parlour rules, character select, Ranking map,
  parlour chatter with contest buttons, Extras menu, the play screen panel and PAUSE (captures/m8-m12).
- Ending credits captions: 12 cards (script/moviecaps_ENMOV.json, previews work/credits/prev). Not yet seen in
  the game: Extras > Ending Movie is locked until the game is finished (needs a save with it unlocked).
- Text placement: chatter lines with pointers are now all repacked in address order (860 moved), so the free
  space stays in big pieces; the build stops with a clear message if a line ever doesn't fit.
- Speech recognition finished (work/asr): rivals' voices = the chatter lines on screen (decision 14).

**For the user (first review)**
- Credits name readings the helper was unsure of (list in its notes: e.g. 天神有海 Umi Tenjin, 村岡敬 Takashi
  Muraoka, 繁浩一 Koichi Shige, 中井上悠 Yu Nakaigami; companies ティー・ツィー "T.C.", ウィンズ "Winds"; "SP Production").
- Picture wording guesses: 番台 "No." (reads "12 No."), 位 as "1." "2.", 保3/保4 "Hold 3/4", 大ヤマト砲 "Yamato Cannon",
  reach names (Sky Castle, Winter Bell, Space Zero...), 信頼度 "Odds"/"Hit%", Dai Yamato character names
  (Yuki, Haguro, Gailer, Ozma).

**Next**
- Dai Yamato machine voice subtitles (NOTES.md "Dai Yamato machine voices").
- See the machine-screen cards and the HUD during real play (jackpot, jitan, kakuhen) and the ending credits.
- First user review (two scenes per viewing), then the release patch.
- User asked to play with a controller: our PCSX2 copy's Pad1 now also has SDL-0 (controller) bindings, controller
  input and sound are on (backup without them: captures/pcsx2/inis/PCSX2.ini.keyboard_only). Before the next
  automated run, restore that backup (muted, keyboard only) so a connected pad can't interfere.

## 2026-12-07 (3) - user's first play with a controller
- User: Dai Yamato shows Japanese text in the background; the table slides right and won't come back.
- **Sliding = the game's own camera**: the analog sticks pan the view around the machine and it stays put; R2
  zooms. Same on the original disc (captures/m15 ours, m16 original). The user's pad probably drifts / rests
  off-centre: added Deadzone 0.25 + ButtonDeadzone 0.2 to captures/pcsx2/inis/PCSX2.ini.controller (the
  controller settings; PCSX2.ini.keyboard_only = the automation settings) and restarted the game for them.
- **Japanese = DYMOV clip 28** (3000 frames, the machine screen's idle demo): the narration typed out (西暦3199年 /
  大ヤマト千年の眠りは ただこれ一日が為なり), then 原作 松本零士, "produced by SANKYO", the 大ヤマト logo + copyright.
  Card #90 (translated) is a different picture. The DYMOV clips are IPU streams (PSS packs, private stream 1,
  4-byte sub-header, "ipum" header + per-frame 16-byte headers: size + 12 zero bytes, 16-aligned); decoded to
  work/dymov/NN_f.ipu with ffmpeg -f ipu. Not translated yet: next task (caption hook in the DY overlay's IPU
  player, like moviecap; or re-encode those frames).

## 2026-12-07 (4) - Dai Yamato machine-screen clips captioned
**Finished**
- All 47 DYMOV clips and the 5 DYLCDIMG clips looked at (work/dymov/all*.png): text in 28 (narration +
  原作 credit), 31-34/36-39/41-44 (character cards), 45 (story prologue); 35/40 are English already; Lucky Bell
  and the P1-P3 machines have no clips.
- tools/moviecap.py: hook 3 in the Dai Yamato overlay (CAP_IPU, OL_DY.BIN now part of the build), drawing code
  shared with the movies, a bigger/taller letter style for the machine screen, "block" boxes; block moved to
  $1FD0000 (decisions 16, 17). script/moviecaps_dymov.json: 17 captions in 14 clips.
- Seen in PCSX2 from the built disc: idle demo narration (captures/m17), prologue paragraphs and three cards
  (m18, clips requested by writing their number to $274A2C); the movie captions still work after the change (m19).

**Learned**: the clips are IPU streams inside PSS packs with 16-byte per-frame headers (NOTES.md); the machine
shows them squashed to ~0.65 height; the decode buffer holds 16x16 blocks row by row.

**For the user**: the crew names/posts/places on the cards are read from the katakana (docs/GLOSSARY.md
"Dai Yamato crew cards"), e.g. Oki Shinma, Hongo Yuki, Moore L. Proster, Ozma Soji, Ganon Gailer; 幻影搭乗戦士 =
"Phantom Pilot"; prologue wording ("scrap heap", "Metanoids", "Galactic Alliance").

**Next**: Dai Yamato machine voice subtitles; first user review.

## 2026-12-07 (5) - release v1.0
- User: "please declare 1.0 and upload". tools/release.py (CD version of game 3's; tools/vcdiff.py copied from
  game 3): release disc work/release/disc.bin = test_j.bin byte for byte (MD5 3ff5a67ad58d560a9573bed7ada51d1c,
  tested in PCSX2: m17-m19, and the user's own play). Patch "Dai Yamato Fever 7 [English v1.0].xdelta" 4.03 MB;
  our applier reproduces the disc from the Redump .bin. Patched image: 531,265,056 bytes, CRC32 6EF20893,
  SHA-1 266d718bf7b28d69c00f42d16551951ffc5cc163. Delta Patcher not run (it is a window program and the user was
  playing); same patch writer as game 3, whose patch Delta Patcher applied correctly.
- README.md (public name Dai Yamato Fever 7, original title once), screenshots/ (title rendered from the game's
  picture with our edit; the rest from PCSX2 captures).
- Personal paths (the Windows user folder) removed from tracked files; GitHub gets one fresh commit on branch
  main (no older history, which still has those paths); local master keeps the full history (decision 19).
- **Published**: github.com/shadwolf-labs/yamatopachinko-ps2-en, branch main (default; one commit e69029f), release
  v1.0 with Dai.Yamato.Fever.7.English.v1.0.xdelta (MD5 1344b226ad7847f961b5327e1f98efa7) + README.txt; downloaded
  back: identical, and it rebuilds the translated disc. Work continues on local branch main (master = old history).
- Next: Dai Yamato machine voice subtitles (v1.1?); the user's review of names/wordings.

## 2026-12-07 (6) - 1.1: voice subtitles, last Japanese, board blobs
**Finished**
- User: "proceed with the 1.1 ... There should be no untranslated japanese left" (decision 20).
- Pictures: title copyright lines, cabinet side plates (DY FX/JX, LB FX/JX/MX/RX), Ohareido sign (parlour
  close-up + town map), N/K tiles, "Next" button, Lucky Bell ribbons, study-mode leftovers; movie end captions
  ("Dai Yamato" logo, copyright line); "Command %X" debug line.
- Dai Yamato voice lines (script/voices_dy.json, 11 lines): shown as sprites of the game's own 2D system, just
  under the machine screen, while spoken. Letters drawn into the one free corner of the play atlas (IMAGE
  #036/#038, u 328-640, v 304-320); our Act task VACT shows the letters of the line due (decision 21).
  Seen in PCSX2: a real spin sound mapped to "Here I go!" for the test (m32), shown during the reel spin, gone
  after 2 s; the real list then rebuilt.
- Found and fixed: the machines' boards are loaded from "blobs" (DYLMPIMG #241-245, LBLMPIMG #317-325,
  LBLCDIMG #202: the pictures copied end to end), so edits of the plates (and 1.0's Lucky Bell speech
  bubbles!) did not reach the screen. tools/picedit.py now writes each edit into every copy. Seen: DY plate
  "Fever Dai Yamato FX" (m37), LB plate "Fever Lucky Bell FX" (m39).
- Found and fixed: two spec files editing one picture overwrote each other (now stacked in file order).

**Learned**: paint tests (fill a picture with a solid colour, boot, look) settle "which picture is drawn"
quickly; most "empty" atlas areas are still read by some sprite list (NOTES.md).

**Didn't work**: the game's own font during play (its texture is overwritten), drawing voice lines into the
machine-screen video (no video during the reels), whole-line strips in the atlas (not enough free room).

**Not seen in game (previews only, same mechanism as pictures seen)**: the Ohareido sign, N/K tiles, Next
button, Lucky Bell ribbons/bubbles (the LCD events are rare), the OP2MOV end captions.

**Next**: release v1.1 (work/release), user's OK to publish.
