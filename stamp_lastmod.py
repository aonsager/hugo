#!/usr/bin/env python3
"""
Stamp `lastmod` into the front matter of notes, from each file's mtime.

Run locally right after the vault rsync (which preserves mtimes): CI builds
from a git checkout, where mtimes are meaningless, so the value has to be
committed in the front matter.
"""

import os
import re
from datetime import date, datetime
from pathlib import Path

NOTES_DIR = Path("content/notes")
# Vault files were bulk-touched during the import; mtimes up to here aren't real edits.
CUTOFF = date(2026, 1, 28)

FRONT_MATTER = re.compile(r'\A---\n(.*?\n)---\n', re.DOTALL)
LASTMOD_LINE = re.compile(r'^lastmod:.*\n', re.MULTILINE)


def stamp(path):
    st = path.stat()
    mtime = datetime.fromtimestamp(st.st_mtime).astimezone()
    text = path.read_text(encoding='utf-8')
    match = FRONT_MATTER.match(text)
    # Undated notes are left alone: Hugo would fall back to lastmod as their date.
    if not match or not re.search(r'^date:', match.group(1), re.MULTILINE):
        return False

    body = LASTMOD_LINE.sub('', match.group(1))
    if mtime.date() > CUTOFF:
        offset = mtime.strftime('%z')
        body += f"lastmod: {mtime:%Y-%m-%d %H:%M:%S} {offset[:3]}:{offset[3:]}\n"
    new_text = f"---\n{body}---\n{text[match.end():]}"
    if new_text == text:
        return False

    path.write_text(new_text, encoding='utf-8')
    os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))  # keep the vault's mtime
    return True


def main():
    changed = sum(stamp(p) for p in sorted(NOTES_DIR.rglob('*.md')))
    print(f"  Stamped lastmod on {changed} notes")


if __name__ == '__main__':
    main()
