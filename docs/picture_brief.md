# Picture brief - for helpers translating the words drawn in the game's pictures

Game: *Fever 7* (PS2 pachinko simulator; public name Dai Yamato Fever 7). Folder:
this project folder. Read docs/GLOSSARY.md (use its words, especially
"Buttons and menu words") and the program text already translated (script/en/menus.json) for consistency.

**Only write your own `script\pictures\<group>.json` and files under `work\picprev\<group>\`.** No git, no
emulator, no disc builds, don't edit tools or other files, don't touch ../Game 1-3.

## The pictures
- `work\png\IMAGE\IMAGE_NNN.png` = picture NNN of IMAGE.BIN as the game stores it (unswizzled). Most are
  **atlases**: many separate pieces (headings, buttons, labels, button bars) packed into one picture; the game
  cuts out rectangles. Green/empty areas are transparent. Look at them zoomed (crop + resize with Pillow, then
  Read the PNG) - the text is small.
- Many atlases hold the same word several times in different states (normal / highlighted / dimmed): translate
  every copy the same way, matching each copy's colours.

## How to edit: `tools\picedit.py` (read its docstring)
A spec file is a JSON list, one entry per picture: `{"arc": "IMAGE.BIN", "pic": N, "note": "...", "ops": [...]}`.
Usual recipe per Japanese word: `erase` it (match = its letter and outline colours, so the plate/background
behind is rebuilt), or `fill` a plain plate with its own colour / `from` a clean copy of the same plate; then
`text` with the English in a `box` = the original word's area, same text colour and outline colour as the
Japanese (pick them from the pixels). `squeeze: true` (default) narrows long text to the box.
Preview: `python -X utf8 tools\picedit.py preview script\pictures\<group>.json work\picprev\<group>` writes
before/after PNGs (before on top). Zoom in on every edit and check it.

## Rules
- **Never draw outside the original word's rectangle** (its plate/button). Neighbouring pieces of an atlas
  belong to other things on screen. Don't move or resize anything.
- One spec entry per picture, and each picture in only one group (given below). Never edit pictures not in
  your list.
- Readable first: English must be legible at the game's size (no letters under ~8 px tall; squeeze at most to
  about 60% width - if it would be tighter, use a shorter word: "OK" for 決定, "Info", etc.).
- Keep the look: same colours, outline and boldness as the Japanese; centred where the Japanese was centred.
- Leave alone: logos and machine art (e.g. ＣＲフィーバー logos drawn as art, the 御晴度 building sign), digits,
  English already there (NOW LOADING, PAUSE, You Win), button symbols (○×△□, arrows, the cross).
- Machine names: "CR Fever Lucky Bell FX" (JX/MX/RX), "CR Fever Dai Yamato FX" (JX); series:
  "Fever Lucky Bell Series", "Fever Dai Yamato Series". Short where tight: "Lucky Bell FX", "Dai Yamato FX".
- Long paragraphs drawn in pictures (warning screen, machine descriptions): translate fully, in the same box,
  smaller font if needed (size >= 10); break lines yourself (text op draws one line: use one op per line).

## Report back
Which pictures you did, any you skipped and why, any word you were unsure of, and anything picedit can't do
that you needed (don't change the tool: say what is missing).
