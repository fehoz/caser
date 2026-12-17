# caser
Paste a phrase, pick one of seven letter-case styles, and caser hands back the rewritten text ready to copy, whether you need a headline or a variable name.

## What problem it solves

Anyone who writes code and prose in the same afternoon ends up retyping the same phrase in different shapes. A product name goes into a title, then into a CSS class, then into a database column, and each one wants its own convention. caser keeps a window open for exactly that chore. Paste on top, pick a style, copy from the bottom.

## Styles at a glance

| Style | Example output for `the quick-brown fox` |
|---|---|
| UPPER CASE | `THE QUICK-BROWN FOX` |
| lower case | `the quick-brown fox` |
| Title Case | `The Quick-brown Fox` |
| Sentence case | `The quick-brown fox` |
| camelCase | `theQuickBrownFox` |
| snake_case | `the_quick_brown_fox` |
| kebab-case | `the-quick-brown-fox` |

The first four keep your punctuation and line breaks exactly as typed. The last three are identifier styles: they throw away everything that is not a letter or digit, treat it as a word boundary, and join the pieces back together. They also notice existing camel humps, so `parseHttpResponse` turns into `parse_http_response` instead of one long lowercase blob.

### How Title Case behaves

Words such as "a", "an", "and", "of", "the" and "to" stay lowercase unless they open the text. That follows the common headline habit and is not configurable yet. Everything else gets a capital first letter and lowercase remainder, so acronyms are flattened (`NASA` becomes `Nasa`). If that bothers you, fix the one word by hand afterwards.

### How Sentence case behaves

The whole text is lowercased first, then the first letter of the text and the first letter after each `.`, `!` or `?` followed by a space is capitalised. It does not know about abbreviations, so "e.g. this" will get a capital after the dot.

## A typical session

Say you have the phrase "Monthly Revenue Report (final)" and need a file name, a function name and a heading. Paste it, press Alt+7 for `monthly-revenue-report-final`, copy it, press Alt+5 for `monthlyRevenueReportFinal`, copy again, then Alt+4 for "Monthly revenue report (final)". The input never changes between steps, so you can hop between styles as often as you like without re-pasting.

## Features

- Seven conversions, chosen with radio buttons or Alt+1 to Alt+7.
- Live mode: the result updates on every keystroke. Turn it off with the checkbox if you paste very large text and want to convert on demand.
- Copy button that places the result on the system clipboard.
- Paste button that replaces the input with whatever is on the clipboard.
- "Use result as input" to chain conversions, for example Title Case first and kebab-case second.
- Running character and word count in the status line.
- Your last input and chosen style are remembered between sessions.
- Handles empty input, symbols-only input, and non-English letters without raising errors.

## Getting it running

caser runs on any Python from 3.8 up, as long as tkinter came with it. On Debian and Ubuntu the tkinter part is a separate package (`python3-tk`); the installers from python.org for macOS and Windows already include it.

```
python3 app.py
```

If you were given the packaged release instead, run it directly:

```
python3 caser.pyz
```

There is nothing to install and no third-party dependency.

## Keyboard shortcuts

| Keys | Action |
|---|---|
| Ctrl+Enter | Convert now (useful when live mode is off) |
| Ctrl+Shift+C | Copy the result |
| Ctrl+L or Ctrl+Shift+X | Clear the input |
| Ctrl+U | Move the result into the input box |
| Alt+1 ... Alt+7 | Select a style, in the order of the table above |
| Ctrl+Q | Quit and save |

Standard editing keys work inside the input box, including undo.

## Where your data lives

caser writes one small file, `state.json`, holding the style you picked, the live-mode setting and up to 20,000 characters of the last input.

- macOS and Linux: `~/.config/caser/state.json`
- Windows: `%APPDATA%\caser\state.json`

Delete the file to start fresh. The state is written when you close the window with the close button or Ctrl+Q.

## Known limits

- Title Case does not understand proper nouns, hyphenated compounds or acronyms.
- Sentence case cannot tell an abbreviation from the end of a sentence.
- Identifier styles discard punctuation and emoji, which is normally what you want but can surprise you.
- A digit-letter boundary such as `h264` is not split into two words.
- Only the text widget is converted; there is no file or batch mode.
- Locale-specific rules (for instance the Turkish dotted capital I) rely on Python's defaults.

## FAQ

**Why did my line breaks disappear in camelCase?**
Identifier styles produce a single token. Line breaks count as separators and are dropped.

**Can I convert only the selected text?**
Not yet. The whole input box is converted every time.

**Does the copy button work under Wayland or over remote desktop?**
It uses the standard tkinter clipboard, which works in most setups, but some clipboard managers only keep the data while the window remains open. Paste before you quit.

**Why is "Convert as I type" on by default?**
Text this small converts instantly, and seeing the result change while you edit is the quickest way to judge a style.

## Roadmap

- Convert only the current selection.
- CONSTANT_CASE and dot.case.
- A user-editable list of words that Title Case should leave lowercase.
- Optional acronym preservation.
- Remember window size.

## License

MIT, see LICENSE.
