# Translation brief (program text) - for helpers and for reference

Game: *Fever 7: Sankyo Koushiki Pachinko Simulation* (PS2, 2003), a pachinko simulator. In Ranking mode the
player visits three parlours (Parlor Bell, Parlor Earth, Parlor Ohareido), challenges rival players to
contests on the machines (CR Fever Lucky Bell FX/JX/MX/RX, CR Fever Dai Yamato FX/JX) and chats with them and
with the shop clerk. Work folder: this project folder.

**Only write your own `script\en\<tag>.json` file(s).** No git, no emulators, no disc builds, don't edit tools
or other files, and don't touch ../Game 1, ../Game 2 or ../Game 3.

## What to translate
- `python -X utf8 -I tools\todo.py <tag>` lists your lines: KEY, speaker#index (table order = roughly the
  order of a conversation), LIMIT (letters per line x lines), Japanese. In the Japanese, `\n` = new line,
  `\f` = new page (button press), `@` = wait for a button (a ▼ appears).
- Skip `コマンド %X\n` (debug text) if it appears.

## Output format
`script\en\<tag>.json`, UTF-8, a JSON object: `"_note": "who this is"`, then `"KEY": "English"` for every
key todo.py lists. Write line breaks as `\n`, page breaks as `\f` (JSON escapes). Keep **exactly as many
`@` and `\f` as the Japanese, in the same places** (usually `@` at the end of a page/line).

## Fit (check: `python -X utf8 -I tools\entext.py` - fix every problem it lists for your file)
- Plain ASCII only: letters, digits, space and . , ' " ! ? - : ; ( ) & % / + = ~. No curly quotes, no em dash,
  no accents, no "..." character (write `...`). Allowed extra signs: ○ × △ □ ▼ ♪ ～ (count as 2 letters).
- Each line at most the LIMIT letters (chatter window: 48 letters, 3 lines per page). Break lines yourself
  with `\n` at word boundaries (the game would cut words in the middle). Prefer 1-2 short lines.
- Keep it short: about twice as many letters as the Japanese has characters at most. The game's text
  space is fixed; very long lines may not fit even if the window would take them.

## Style
- Natural, lively, conversational English, as in a localised game. Contractions. Don't over-explain.
- Each character has a voice (below); keep it consistent across all their lines.
- Pachinko terms (docs/GLOSSARY.md): 大当り jackpot; リーチ reach (スーパーリーチ super reach); 確変 kakuhen;
  時短 jitan; ハマリ/ハマる dry spell / go dry (大ハマリ big dry spell); 図柄 symbol; 釘 nails (釘を見る check
  the nails); 持ち玉 balls; 出玉 payout; 回転 spins; 台 machine; 連チャン streak; 玉 balls; 発 balls (2500発
  = 2,500 balls). Contests: 確変連続チャレンジ Kakuhen Streak Challenge; タイムアタック Time Attack; ミリオン
  アタック Million Attack; 大ハマリチャレンジ Big Dry Spell Challenge. Parlours: パーラーベル Parlor Bell,
  パーラーアース Parlor Earth, パーラー御晴度 Parlor Ohareido. Machines: Lucky Bell, Dai Yamato.
- Names: ゲージろう Gaugero, くぎみ Kugimi, 安永幹男 Mikio Yasunaga, 東海林マサ江 Masae Shoji, 寺内アリサ
  Arisa Terauchi, 近藤裕太 Yuta Kondo, ロイ・フォックス Roy Fox, 北里沙耶香 Sayaka Kitazato, 店員さん the clerk.
- お客様 (the clerk to the player): "you", or "sir/ma'am"-free phrasing (the player may be male or female).

## Voices
- geji, Gaugero: the male lead. Casual, confident young guy ("オレ").
- kugim, Kugimi: the female lead. Casual, upbeat young woman.
- aris, Arisa Terauchi: puts on upper-class airs ("あたくし ... ですわ"): haughty, prim, "my dear", "I daresay".
- masa, Masae Shoji: a powerful, blunt middle-aged auntie ("あたし", "あんた"): brassy, impatient, warm.
- royf, Roy Fox: a cheerful American who mixes Japanese and English (his Japanese is katakana, his English
  words are hiragana). In English: enthusiastic, slightly broken English with a few romanised Japanese words
  ("Pachinko saiko!", "sugoi", "Me", "You"), never offensive.
- saya, Sayaka Kitazato: former elementary school teacher, polite, thinks in maths and probability.
- yasu, Mikio Yasunaga: "the reaction king" who talks like a gruff old-timer ("ワシ", "お主", "じゃ"): blustery,
  old-fashioned ("Hah!", "you whippersnapper" sparingly).
- yuta, Yuta Kondo: a broke university student, polite and modest ("僕"), a little nervous.
- tena / tenr, the clerk: cheerful young woman working at every parlour; tena = her shop talk (welcome,
  machine advice), tenr = her lines as a rival. Bright and friendly.
