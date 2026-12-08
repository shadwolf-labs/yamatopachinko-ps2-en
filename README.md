# Dai Yamato Fever 7 (PlayStation 2) — English Translation

An English fan translation of *Dai Yamato Fever 7* (original title *Fever 7: Sankyo Koushiki Pachinko
Simulation*, フィーバー７ ＳＡＮＫＹＯ公式パチンコシミュレーション, International Card System / SANKYO, 2003,
SLPS-20265) for the Sony PlayStation 2, by **shadwolf-labs**. A pachinko simulator with the *CR Fever Dai
Yamato* machines (Leiji Matsumoto's "Great Galaxy" Yamato) and the *CR Fever Lucky Bell* series: free play,
study modes, and a Ranking mode where you challenge rival players in pachinko parlors.

**Current version: 1.1** (7 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![Machine select](screenshots/machine_select.png)
![A rival in a parlor](screenshots/parlor_chat.png)
![The Dai Yamato machine's screen](screenshots/machine_screen.png)
![A movie with English captions](screenshots/movie_caption.png)

## Translated

- All of the game's text: menus and help lines, the rivals' and the clerk's conversations in Ranking mode,
  character profiles, contests, data and records screens, memory-card messages
- Pictures with Japanese text, redrawn in English: the title screen, menus and button bars, machine select and
  machine descriptions, parlor rules, the play-screen panel, study-mode screens, ranking tables, the extras
- The machines' own screens: the Dai Yamato narration and jitan / kakuhen cards, the Lucky Bell speech bubbles
- English captions on the Dai Yamato movie and the ending credits, and on the Dai Yamato machine's screen
  videos: the opening narration, the story prologue and the twelve crew introductions
- The Dai Yamato machine's voice lines during play, subtitled just under the machine's screen
- Every other bit of Japanese on screen: the copyright lines, the machines' side plates, the parlor's sign, the
  Dai Yamato logo at the end of its movie
- "Translation by shadwolf-labs" on the title screen

The rivals' recorded voices say the lines shown in their speech windows, which are now in English.
Pachinko terms (kakuhen, jitan, reach ...) are kept where English-speaking players use them.

## Patching

The patch applies to the Redump image of the game (a CD image, `.bin` + `.cue`):

| Your copy (Redump) | Patch |
|---|---|
| `Fever 7 - Sankyo Koushiki Pachinko Simulation (Japan).bin` | `Dai.Yamato.Fever.7.English.v1.1.xdelta` |

Apply it to the `.bin` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta
patcher, and keep the `.cue` (if you rename the `.bin`, change the file name inside the `.cue` too). The patch
refuses a file that is not the right image.

Checksums of the `.bin` before patching (Redump):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 531,265,056 | CA6C2758 | 33e2b39321d5c3783c73d2441d6fb66f | 1d1e4c275652aff29b681a8cc0d158735ecf4a19 |

After patching: see the release's `README.txt` for the checksums of the patched `.bin`.

The patched game is meant to run on a real PlayStation 2 (burned disc or the usual loaders); it was tested in
PCSX2. Every changed sector carries its correct error-correction data, so the image burns like the original.

## Known limitations

- The Japanese burned into the movies and machine-screen videos stays in the picture; the English is shown
  over it or next to it. The hiragana / katakana grids of the name entry stay: they are the letters you type.
- Crew and place names on the Dai Yamato screens are read from the Japanese katakana.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow,
numpy). No game data is included in this repository. Put the Redump `.bin` + `.cue` in the project folder
under the name given in [`tools/game.py`](tools/game.py), extract the disc files to `work/disc`
(`python tools/ps2/disc_extract.py IMAGE.bin work/disc`), then `python -X utf8 tools/release.py v1.1`
builds the translated disc and makes the patch in `work/release/`. [`NOTES.md`](NOTES.md) lists this game's
formats and addresses.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: DejaVu (see `tools/from_ps1/fonts/LICENSE_DEJAVU`).
*Fever 7* © 2003 International Card System / SANKYO; *Dai Yamato* © 2002 Leiji Matsumoto / Venture Soft. This is
an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.1** (2026-12-07): Dai Yamato voice subtitles; the last Japanese on screen translated (copyright
  lines, cabinet side plates, parlor sign, movie logo, a few small labels); fixed: the Lucky Bell machine
  screen's speech bubbles were still shown in Japanese in 1.0.
- **1.0** (2026-12-07): first release.
