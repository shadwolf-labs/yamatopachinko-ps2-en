# Technical notes - game 4 (Fever 7, SLPS-20265)

Not a BEC game: a Sankyo pachinko simulator (developer International Card System, CodeWarrior build). Nothing
of games 1-3's formats applies; their PS2 tools (tools/ps2, capture, run.py) and methods do.

## Disc (checked 2026-12-06)
- `Fever 7 (Japan) [SLPS-20265] [CRC32-ca6c2758].bin` + `.cue`: a CD (Mode 2/2352, one data track),
  531,265,056 bytes. Matches Redump "Fever 7 - Sankyo Koushiki Pachinko Simulation (Japan)" exactly: CRC32
  CA6C2758, MD5 33e2b39321d5c3783c73d2441d6fb66f, SHA-1 1d1e4c275652aff29b681a8cc0d158735ecf4a19 (libretro copy
  of the Redump database, as for games 1-3). The release patch is made against this .bin.
- PCSX2 2.x opens the .bin (not the .cue: "Unable to identify the ISO image type"). tools/game.py ORIGINAL.
- SYSTEM.CNF: BOOT2 = cdrom0:\SLPS_202.65;1, VER 1.03, NTSC. Files: SLPS_202.65 (5.0 MB), \MOD (IOP modules),
  OL_P1/LB/DY/P2/P3.BIN (code overlays, "MWo3"), IMAGE.BIN + *LMPIMG/*LCDIMG.BIN (pictures), SOUND_*.BIN +
  VOICE.BIN (VAGp clips), SOUND_LB.RAW, DYMOV.BIN (47 silent MPEG streams: the Dai Yamato LCD animations),
  \MOVIE\OPMOV/OP2MOV/ENMOV/FP01_B.PSS.
- Archives are opened by name (strings "\IMAGE.BIN;1" ... at $263BF0); the pieces inside are found through
  sector tables in the program (below).

## Program (SLPS_202.65)
- Loads at $100000 (file offset 0x180), main image 0x174B80 bytes; overlays at $1AD1D80 (OL_*.BIN, one at a
  time: LB = Lucky Bell, DY = Dai Yamato, P1-P3 = the three parlour/other machines). gp = $27B9F0.
- **Full symbol table and debug info** (229 source files: DyMain.c, DyMovie.c, Dyndf_*.c reach scenes, ...):
  work/symbols.tsv; Ghidra project out/ghidra/fever7.gpr, decompiled text out/ghidra/export/decomp.c
  (tools/re/ghidra_analyze.bat, ghidra_export.bat).

## Text
- Plain Shift-JIS, 0-terminated, in the program's data. tools/textscan.py -> work/text_ja.tsv: 1,874 messages,
  ~24,600 characters, each with its room (bytes up to the next data) and pointer count. 729 are the Ranking
  mode rivals' chatter (symbol @1244, $2654xx-$273xxx, 16-byte aligned slots). Overlays hold no text.
- '\n' = new line. '@' in chatter = wait for a button (MsgPrint_Act). '^' around "PlayStation 2" in some
  memory-card lines = quote marks in the small font.
- Font 1 "Cf" (CfGetCharInfo $177D10, CfDrawString $178290, WriteStr $1712B0): **ASCII 0x20-0x7E has its own
  12x24 glyphs** (fixed width 12 px); 811 Japanese characters in uwtCfCode ($1F3A00) at 24x24; bitmap
  btCfFontData ($1F4180, 0x42000 bytes, 4-bit, stored swizzled). Used for help lines and chatter.
  Checked 2026-12-06: English poked over Option help lines shows correctly (captures/m2/sheet.png).
- Font 2 (GetFontParam $1571B0, MsgPrint_Act $157300): FontList_Han ($1B8FE0) = 0-9 ^():+- A-Z a-z (12 px),
  FontList_Zen ($1B8D80) = kana + ~60 kanji (the kanji match the memory-card / diary messages: probably their font; not yet seen).

## Pictures
- Tables FileList_* (names $1A1280, lists $1A12C0; 15 archives): 5 words per entry = sector, sector count,
  stored size, width, height (width 0 = palette/sound). tools/imgarc.py list.
- Pictures: CPXa-compressed (tools/cpx.py, the game's CPXexpand $126150; our packer round-trips and is a bit
  smaller), all 8-bit, each followed by its 256-colour palette (1024 bytes, uncompressed, CSM1 order).
  Full-screen backgrounds are 8-bit swizzled (tools/swz.py; imgarc picks the reading with less noise).
  tools/imgarc.py png ARCHIVE OUTDIR -> work/png (1,006 pictures). Menus, buttons, help bars, machine
  descriptions (IMAGE #028) are all pictures: most of the visible Japanese is here.

## Sound and movies
- VOICE.BIN: 970 VAGp clips (22,050 Hz mono) S001_* .. S009_* (102 each: the nine rivals), S010 (48), S011/12.
  SOUND_DY.BIN: 87 clips (11 kHz stereo pairs + 12 kHz mono long ones) for the Dai Yamato machine.
  tools/vagbank.py BANK -> work/audio/BANK/*.wav. Movies: tools/movie_audio.py (PSS = 48 kHz stereo PCM;
  DYMOV.BIN streams have no sound).

## Test discs (tools/build.py -> test_j.bin + .cue)
- tools/ps2/binpatch.py writes replaced files into a copy of the .bin (each must fit the sectors up to the next
  file; directory size updated); tools/ps2/cdsector.py rebuilds each sector's EDC/ECC (checked: recomputing
  3,000 original sectors gives identical bytes), so the image burns like a pressed disc.
- tools/entext.py: script/en/*.json, KEY = address in work/text_ja.tsv; English goes in place (room check),
  no more lines than the Japanese and no line wider than its widest (ASCII 12 px, signs ○ × △ □ ▼ 24 px).
  Checked 2026-12-06 in PCSX2 from the disc: Option help and memory-card windows (captures/m3/sheet.png).

## Movie captions (tools/moviecap.py)
- playPss $134BA0 (Sony libmpeg sample): sceMpegGetPicture(mp, buf=$17BD440, 0x546) -> RGB32 macroblocks
  stored column-major (setLoadImageTagsYX: block (x/16)*(H/16)+y/16, 1024 bytes); then uploaded via path 3.
  Movies 320x224 (OPMOV, ENMOV), 320x176 (OP2MOV, placed at y 40), FP01_B 720x480; 30 fps; shown double size.
- Hooks: $1368B0 jal strFileOpen (Movie_Play, a0 = name: $263920 FP01_B, $263940 OPMOV, $263960 ENMOV,
  $263980 OP2MOV), $134E38 jal sceMpegGetPicture (playPss). Movies: OPMOV at boot/idle, OP2MOV = Extras >
  Fever Dai Yamato Movie, ENMOV = Extras > Ending Movie (MovieVideo_Run).
- Dai Yamato machine-screen clips: DYMOV.BIN = 47 PSS-style streams (table: 20-byte entries at $1D43920 in
  OL_DY.BIN = sector offset, sectors, size; clip number = entry). Video = private stream 1 packets (4-byte
  sub-header) holding an "ipum" file (16-byte header: size, 320x240, frame count) whose frames each carry a 16-byte
  header (size + 12 zero bytes, 16-aligned): strip those and ffmpeg -f ipu decodes them (work/dymov/NN_f.ipu).
  DyMain (overlay) seeks the clip in DyMovieNo $274A2C, plays it as DyMoviePrev $274A30; IPU_IpuPlay ($1AD3350)
  decodes one frame per call with IDEC into IPUcscBuff (pointer at $275300; RGB32 16x16 blocks row by row),
  frame counter $1F58F54. The machine shows the clip squashed to ~0.65 of its height. Text clips: 28, 31-34,
  36-39, 41-45. DYLCDIMG #181-185 are 5 short plain .ipu clips (no text). Lucky Bell and P1-P3 have no clips.
  OL_*.BIN ("MWo3"): 0x40-byte header (magic, 2, load address $1AD1D80, text, data, bss sizes), loaded whole
  (header included) at $1AD1D80; all five end at or below _end.
- Free memory: _end $1FC0C80 .. _stack $1FE8000 (stack 0x18000 up to $2000000, _heap_size -1: the heap starts
  at _end; only libc stdio uses it). Our block at $1FD0000 (was $1FE0000 until the machine-screen captions), added as an 8th program header (room for one more:
  headers end at 0x114, data at 0x180); its bytes overwrite the start of the debug data after the loaded part
  (file offset 0x174D00), so the file size is unchanged.

- Hook 3: $1AD356C in OL_DY.BIN (IPU_IpuPlay's `jal $100E68` after the decode) -> CAP_IPU (tools/moviecap.py
  apply_dy). Checked in PCSX2 2026-12-07: captures/m17 (idle demo), m18 (clips forced with poke 274a2c:NN).

## Machine board blobs (checked in PCSX2 2026-12-07, m34-m37)
- DYLMPIMG #241-245, LBLMPIMG #317-325 and one LBLCDIMG entry have no size in the table and are not compressed:
  each is a machine's board pictures (unpacked, as stored) copied end to end, each followed by its 1 KB palette,
  in the order of its load list (DzBgTexTblDY $18EC70: 16-byte entries flag, type, picture, address; type 7 =
  the blob, picture gPData + 0xEE + 2 * setting, so FX = 242/244, JX = 243/245; type 3 = picture -> graphics
  address, type 2 = palette -> palette address). The game loads the blob, not the separate pictures: editing a
  picture alone changes nothing on screen (paint test m34-m36). tools/picedit.py writes every edit into each
  exact copy in the archive's blobs too. DaiTexDY $191410 lists the board textures (TBP, CBP, w, h, 0, TBW).

## Dai Yamato machine voices (subtitled in 1.1, script/voices_dy.json)
- DY_PLAY_SOUND(n) (n < 50 plays, n >= 50 stops channel n - 50) -> LbSound_Play(chtab[n], n) -> aqVoicePlay2(voice
  n + 13): DyVoiceInfo entry n + 13, whose third word - 13 = the clip's place in SOUND_DY.BIN. So n is NOT the
  clip's name number: e.g. n 29 = DY_36 (戦闘体制に入れ!). Table: DY_SOUNDS in tools/moviecap.py.
- Speech clips (Whisper + spectrograms): DY_22 もらったぜ!, DY_34 リーチです, DY_35 行くわよ!, DY_36 戦闘体制に入れ!,
  DY_37 私に勝てるかな?, DY_38 勝負!, DY_43-46 countdown (3) 2 1 ゼロ!, DY_16_m 大ヤマト砲、発射! (start),
  DY_40_m 大ヤマト砲、発射! (~4.6 s in; maybe 行くぜ! at the start, too unclear). DY_39_m is a song. Others: effects/music.
- Our hooks: OL_DY.BIN $1ADB270 -> j VSND (remembers the line, also counts every call + last n at VLAST: handy
  with run.py watch; makes our task VACT with Act_SetBottom(VACT, 8) when its heartbeat VHEART is stale); main
  loop $125EDC jal CfUpdate -> VTICK (frame counter VTICKN, counts the line's frames down). VACT (an Act task like
  Act_InfoWnd: Act_SetPtn, act[9] = sprite +0/+4/+8 = 0,0,0x7fed, act[0xc] = sprite list, flags |= 0x12) turns
  on the letter sprites of the line due in our list VLIST (VLN = line number per entry) each frame.
- The machine screen can't carry them: during the reels it is pure sprites (DyMoviePrev = 0x100, no video
  decode), so drawing into video frames (CAP_IPU) only works during clips.
- Play-screen atlas IMAGE #036 / #038 (640x320, index 0 = transparent, texture register 0; same layout, ball
  colour differs). Almost every "empty" area is still read by some window's sprite list (Ranking view, Sonota,
  SaveCant, Ooatari ... at v 160-192 and 288-320: their empty pixels draw nothing, ours would show). The one
  corner no sprite list of the program, OL_DY or OL_LB reads: u 328-640, v 304-320; it holds our letters
  (DejaVu Sans Bold 13, edge to edge; script/pictures/voice_strips.json from `moviecap.py --strips`).
- Sprite-list entry (44 bytes): 0, texture register, u, v, w, h, x/y (16 bit each, 640x448 screen), priority,
  2 words, shown (word 10); list ends with -1. Checked in PCSX2 2026-12-07 (m30, m32: line shown during the
  reel spin, under the machine screen, gone after its time).
- The game font can't be used during play: its texture is at graphics address 0 (CfTex TBP 0, PSMT4 384x704,
  CLUT $29FC), which the play screen draws over (text comes out as white bars).
- Old notes: Played from the DY overlay: DY_PLAY_SOUND $1ADB270,
  Dy_set_sound $1AD4870, Dy__taskcall_set_sound $1AD4820; tables DyVoiceInfo $185330, DySoundTbl $186340;
  library side aqVoicePlay2 / aqSound_KeyOn $12BB10. Text drawing: CfDrawString $178290 (game font).
- Game font btCfFontData $1F4180: two 384x704 4-bit pages, stored swizzled (PSMT4); ASCII at 12x24 cells,
  row-major 32 per row (CfGetCharInfo).
