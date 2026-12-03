#!/usr/bin/env python3
"""Build a local-only inventory of PDF and audio files on Android shared storage.

Reads filesystem metadata only. It does not open contents, copy, hash, transcribe,
or upload media.
"""
from __future__ import annotations
import argparse, os, sqlite3, stat, time
from pathlib import Path

PDF_EXTS = {".pdf"}
AUDIO_EXTS = {".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".opus",
              ".amr", ".3gp", ".wma", ".aiff", ".aif", ".alac", ".caf",
              ".mid", ".midi"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS media_files (
 path TEXT PRIMARY KEY, kind TEXT NOT NULL, extension TEXT NOT NULL,
 size_bytes INTEGER NOT NULL, mtime_ns INTEGER NOT NULL, discovered_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_media_kind ON media_files(kind);
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", default=[], help="Extra folder to scan; repeatable")
    parser.add_argument("--database", default=str(Path.home()/".skynet_private"/"media_catalog.sqlite3"))
    args = parser.parse_args()
    candidates = [Path("/storage/emulated/0")] + [Path(p).expanduser() for p in args.root]
    roots = list(dict.fromkeys(p.resolve() for p in candidates if p.exists()))
    if not roots:
        parser.error("No scan root found. Check Android storage permission.")
    db = Path(args.database).expanduser()
    db.parent.mkdir(parents=True, exist_ok=True)
    try: os.chmod(db.parent, 0o700)
    except OSError: pass
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    now, found, skipped = int(time.time()), {"pdf": 0, "audio": 0}, 0
    stack = list(roots)
    try:
        while stack:
            folder = stack.pop()
            try:
                with os.scandir(folder) as entries:
                    for e in entries:
                        try:
                            if e.is_dir(follow_symlinks=False):
                                stack.append(Path(e.path)); continue
                            if not e.is_file(follow_symlinks=False): continue
                            ext = Path(e.name).suffix.lower()
                            kind = "pdf" if ext in PDF_EXTS else ("audio" if ext in AUDIO_EXTS else None)
                            if not kind: continue
                            st = e.stat(follow_symlinks=False)
                            con.execute(
                              """INSERT INTO media_files VALUES(?,?,?,?,?,?)
                                 ON CONFLICT(path) DO UPDATE SET kind=excluded.kind,
                                 extension=excluded.extension,size_bytes=excluded.size_bytes,
                                 mtime_ns=excluded.mtime_ns,discovered_at=excluded.discovered_at""",
                              (e.path, kind, ext, st.st_size, st.st_mtime_ns, now))
                            found[kind] += 1
                        except OSError: skipped += 1
            except OSError: skipped += 1
        con.commit()
    finally: con.close()
    try: os.chmod(db, stat.S_IRUSR | stat.S_IWUSR)
    except OSError: pass
    print("SKYNET MEDIA CATALOG — LOCAL ONLY")
    print(f"Roots scanned: {len(roots)}")
    for root in roots: print(f"  - {root}")
    print(f"PDF files discovered: {found['pdf']}")
    print(f"Audio files discovered: {found['audio']}")
    print(f"Folders/files skipped (permissions or I/O): {skipped}")
    print(f"Private catalog: {db}")
    print("No media contents were read, copied, transcribed, or uploaded.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
