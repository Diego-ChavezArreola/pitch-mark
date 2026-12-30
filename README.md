# pitch-mark

Draws Tokyo-style pitch accent marks over Japanese readings, ready to paste or import into Anki cards. A line sits over the high morae, and a tick shows where the pitch drops.

You supply the accent number from your dictionary; the tool does not look it up.

## Install

Needs Python 3.9 or newer. No extra packages.

```
git clone https://github.com/Diego-ChavezArreola/pitch-mark.git
cd pitch-mark
```

## Usage

The accent number is the mora after which the pitch drops. `0` means it never drops.

```
python pitch_mark.py word あめ 1
```

```
あめ  HL(L)  頭高
```

The letter in brackets is the pitch of a following particle. Add `--html` to get the markup instead:

```
python pitch_mark.py word あめ 1 --html
```

```html
<span style="border-top:2px solid currentColor;border-right:2px solid currentColor">あ</span><span>め</span>
```

### Whole word lists

Give it a CSV with `reading` and `accent` columns and it adds a `pitch` column:

```
python pitch_mark.py csv examples/words.csv words-pitch.csv
```

```
Wrote 4 rows to words-pitch.csv
```

Other column names work with `--reading-column` and `--accent-column`. When importing into Anki, turn on "Allow HTML in fields" and map `pitch` to a field on your note type. The marks use the card's text colour, so they also show in night mode.

## Tests

```
python -m unittest
```

## License

MIT
