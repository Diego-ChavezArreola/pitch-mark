#!/usr/bin/env python3
"""Draw Tokyo-style pitch accent marks over Japanese readings."""

from __future__ import annotations

import argparse
import csv
import html
import sys

SMALL_KANA = set("ぁぃぅぇぉゃゅょゎァィゥェォャュョヮ")
LINE = "2px solid currentColor"


def split_morae(reading: str) -> list[str]:
    """Split a kana reading into morae (きょ is one mora; っ, ん, ー are their own)."""
    morae: list[str] = []
    for char in reading:
        if not ("ぁ" <= char <= "ゖ" or "ァ" <= char <= "ヺ" or char == "ー"):
            raise ValueError(f"reading must be kana only, found {char!r} in {reading!r}")
        if char in SMALL_KANA and morae:
            morae[-1] += char
        else:
            morae.append(char)
    if not morae:
        raise ValueError("reading is empty")
    return morae


def pitch_pattern(length: int, accent: int) -> tuple[list[bool], bool]:
    """Return the high/low value of each mora and of a following particle.

    accent is the mora after which the pitch drops; 0 means it never drops.
    """
    if not 0 <= accent <= length:
        raise ValueError(f"accent must be between 0 and {length}, got {accent}")
    if accent == 1:
        highs = [True] + [False] * (length - 1)
    else:
        last_high = accent or length
        highs = [0 < i < last_high for i in range(length)]
    return highs, accent == 0


def accent_name(length: int, accent: int) -> str:
    """Name the accent class in Japanese."""
    if accent == 0:
        return "平板"
    if accent == 1:
        return "頭高"
    return "尾高" if accent == length else "中高"


def to_html(reading: str, accent: int) -> str:
    """Mark a reading with inline-styled spans that work inside an Anki field."""
    morae = split_morae(reading)
    highs, particle_high = pitch_pattern(len(morae), accent)
    following = highs[1:] + [particle_high]
    spans = []
    for mora, high, next_high in zip(morae, highs, following):
        styles = []
        if high:
            styles.append(f"border-top:{LINE}")
        if high and not next_high:
            styles.append(f"border-right:{LINE}")
        style = f' style="{";".join(styles)}"' if styles else ""
        spans.append(f"<span{style}>{html.escape(mora)}</span>")
    return "".join(spans)


def to_text(reading: str, accent: int) -> str:
    """Show the pattern in plain text, for example 'あめ  HL(L)  頭高'."""
    morae = split_morae(reading)
    highs, particle_high = pitch_pattern(len(morae), accent)
    levels = "".join("H" if high else "L" for high in highs)
    particle = "H" if particle_high else "L"
    return f"{reading}  {levels}({particle})  {accent_name(len(morae), accent)}"


def add_pitch_column(source: str, target: str, reading_column: str, accent_column: str) -> int:
    """Copy a CSV file, adding a 'pitch' column of HTML. Return the row count."""
    with open(source, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        missing = [name for name in (reading_column, accent_column) if name not in fields]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        rows = list(reader)

    for number, row in enumerate(rows, start=2):
        try:
            row["pitch"] = to_html(row[reading_column].strip(), int(row[accent_column]))
        except (ValueError, TypeError, AttributeError) as error:
            raise ValueError(f"row {number}: {error}") from error

    if "pitch" not in fields:
        fields.append("pitch")
    with open(target, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    word = commands.add_parser("word", help="mark a single reading")
    word.add_argument("reading", help="kana reading, for example あめ")
    word.add_argument("accent", type=int, help="drop position (0 = no drop)")
    word.add_argument("--html", action="store_true", help="print HTML instead of H/L letters")

    table = commands.add_parser("csv", help="add a pitch column to a CSV file")
    table.add_argument("source", help="input CSV with a header row")
    table.add_argument("target", help="output CSV")
    table.add_argument("--reading-column", default="reading", help="default: %(default)s")
    table.add_argument("--accent-column", default="accent", help="default: %(default)s")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        if args.command == "word":
            render = to_html if args.html else to_text
            print(render(args.reading, args.accent))
        else:
            count = add_pitch_column(
                args.source, args.target, args.reading_column, args.accent_column
            )
            print(f"Wrote {count} rows to {args.target}")
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
