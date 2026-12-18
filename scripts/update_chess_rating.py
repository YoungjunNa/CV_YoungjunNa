#!/usr/bin/env python3
"""Synchronize the README Chess.com rapid rating with the public Chess.com API."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

CHESS_API = "https://api.chess.com/pub/player"
START_MARKER = "<!-- CHESS_RATING:START -->"
END_MARKER = "<!-- CHESS_RATING:END -->"


def fetch_stats(username: str) -> dict:
    url = f"{CHESS_API}/{quote(username)}/stats"
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "chess-readme-rating/1.0 (https://github.com/YoungjunNa/CV_YoungjunNa)",
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Unable to retrieve valid data from {url}: {error}") from error


def rapid_rating(username: str, stats: dict) -> int:
    rapid = stats.get("chess_rapid")
    rating = (rapid or {}).get("last", {}).get("rating")
    if type(rating) is not int:
        raise ValueError(f"No rapid rating found for Chess.com user '{username}'")
    return rating


def update_readme(readme: str, username: str, rating: int) -> str:
    if readme.count(START_MARKER) != 1 or readme.count(END_MARKER) != 1:
        raise ValueError("README.md must contain exactly one pair of chess rating markers")
    start = readme.index(START_MARKER) + len(START_MARKER)
    end = readme.index(END_MARKER)
    if start > end:
        raise ValueError("README.md chess rating markers are out of order")
    section = readme[start:end]
    pattern = re.compile(
        rf"(\[Rating\]\(https://www\.chess\.com/member/{re.escape(username)}\): \*\*)"
        r"[0-9]+(\*\*)",
        re.IGNORECASE,
    )
    updated, count = pattern.subn(lambda match: f"{match.group(1)}{rating}{match.group(2)}", section)
    if count != 1:
        raise ValueError("README.md must contain exactly one matching Chess.com rating")
    return f"{readme[:start]}{updated}{readme[end:]}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", required=True, help="Chess.com username")
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.username):
        parser.error("--username must be a valid Chess.com username")

    try:
        rating = rapid_rating(args.username, fetch_stats(args.username.lower()))
        original = args.readme.read_text(encoding="utf-8")
        updated = update_readme(original, args.username, rating)
        if updated != original:
            args.readme.write_text(updated, encoding="utf-8")
            print(f"Updated {args.readme} from Chess.com.")
        else:
            print(f"{args.readme} is already up to date.")
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Chess.com rating sync failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
