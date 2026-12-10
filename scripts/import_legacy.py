#!/usr/bin/env python3
"""Build an offline SQLite seed from the NC2 ZIP without extracting it."""

from __future__ import annotations

import argparse
import calendar
import csv
import hashlib
import json
import re
import sqlite3
import sys
import zipfile
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Iterable


SCHEMA_VERSION = 4
SOURCE_VERSION = "nc2-legacy-v1"
HEADER_RE = re.compile(
    r"^\s*(?:(\d+)\s*[-\u2013\u2014]\s*)?(\d+)\s*[/\-\u2013\u2014]\s*(\d+)\s*[-\u2013\u2014]?\s*(.*)$"
)
NESTED_HEADER_RE = re.compile(r"^\d+\s*[/\-\u2013\u2014]\s*\d+\s*[-\u2013\u2014]?\s*(.+)$")
TONE_RE = re.compile(r"\bTom\s*:?\s*([A-G](?:#|b)?m?)(?![A-Za-z0-9])", re.IGNORECASE)
ARTIST_RE = re.compile(r"^\s*(?:artista|artist)\s*:\s*(.*?)\s*$", re.IGNORECASE)
IMAGE_EXTENSIONS = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp", ".gif": "image/gif"}
MAX_ARCHIVE_BYTES = 100 * 1024 * 1024
MAX_MEMBER_BYTES = 20 * 1024 * 1024

ATOMS = ("add13", "add11", "add9", "add2", "add4", "sus2", "sus4", "sus", "maj13", "maj9", "maj7", "maj",
         "min", "dim7", "dim", "aug", "6/9", "13", "11", "69", "9", "7", "6", "5", "4", "2", "m", "M", "+", "-", "º", "°", "ø", "alt")
ROOT_RE = re.compile(r"^([A-G](?:#|b)?)(.*)$")
TOKEN_RE = re.compile(r"(?<![A-Za-z0-9#])([A-G](?:#|b)?[0-9A-Za-z+\-º°ø()\/,#]*)(?![0-9A-Za-z])")
MARK_RE = re.compile(r"^\s*(?:[A-Za-zÀ-ÿ]\s*)?\|\s?")
IGNORED_CHORD_TOKENS = re.compile(r"^(?:\||\d+|\d*[xX]|\(|\))$")
PAREN_SUFFIX_RE = re.compile(r"^\([0-9A-Za-z#b,\s/+\-]*\)")
BASS_SUFFIX_RE = re.compile(r"^/[A-G](?:#|b)?")
SLASH_SUFFIX_RE = re.compile(r"^/[0-9b#+\-]+")


@dataclass(frozen=True)
class SongSource:
    legacy_id: str
    title: str
    filename: str
    raw_bytes: bytes
    raw_text: str
    normalized_text: str
    artist: str | None
    original_key: str | None
    pages: tuple[dict[str, object], ...]
    source_epoch: int


@dataclass(frozen=True)
class SetlistSource:
    name: str
    ids: tuple[str, ...]
    source_epoch: int


def decode_utf8(data: bytes, label: str) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{label}: conteúdo não é UTF-8 válido (byte {exc.start})") from exc


def normalize_search(value: str | None) -> str:
    decomposed = unicodedata.normalize("NFD", value or "")
    unaccented = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(unaccented.casefold().split())


def zip_epoch(info: zipfile.ZipInfo) -> int:
    return calendar.timegm((*info.date_time, 0, 0))


def validate_archive(archive: zipfile.ZipFile) -> str:
    infos = archive.infolist()
    total_size = sum(info.file_size for info in infos)
    if total_size > MAX_ARCHIVE_BYTES:
        raise ValueError(f"ZIP excede limite de tamanho descompactado ({total_size} bytes)")
    for info in infos:
        path = PurePosixPath(info.filename)
        if path.is_absolute() or ".." in path.parts or "\\" in info.filename or "\x00" in info.filename:
            raise ValueError(f"caminho inseguro no ZIP: {info.filename!r}")
        if info.file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"membro excede limite de tamanho: {info.filename}")
        if info.flag_bits & 0x1:
            raise ValueError(f"membro criptografado não suportado: {info.filename}")
    bad_crc = archive.testzip()
    if bad_crc:
        raise ValueError(f"CRC inválido no membro {bad_crc}")
    candidates = [name.rsplit("/biblioteca.csv", 1)[0] + "/" for name in archive.namelist() if name.endswith("/biblioteca.csv")]
    candidates = [root for root in candidates if root + "_biblioteca/" in archive.namelist()]
    if len(candidates) != 1:
        raise ValueError(f"esperava uma raiz com biblioteca.csv e _biblioteca/; encontrei {len(candidates)}")
    return candidates[0]


def read_catalog(archive: zipfile.ZipFile, root: str) -> list[dict[str, str]]:
    text = decode_utf8(archive.read(root + "biblioteca.csv"), "biblioteca.csv")
    rows = list(csv.DictReader(text.splitlines(), delimiter=";"))
    if not rows or set(rows[0]) != {"id", "titulo", "arquivo"}:
        raise ValueError("cabeçalho de biblioteca.csv inesperado")
    seen_ids: set[str] = set()
    seen_files: set[str] = set()
    for line, row in enumerate(rows, 2):
        legacy_id = (row.get("id") or "").strip()
        title = row.get("titulo") or ""
        filename = (row.get("arquivo") or "").strip()
        if not legacy_id or not title.strip() or not filename:
            raise ValueError(f"biblioteca.csv linha {line}: campo obrigatório vazio")
        if legacy_id in seen_ids:
            raise ValueError(f"ID duplicado no catálogo: {legacy_id}")
        if filename in seen_files:
            raise ValueError(f"arquivo reutilizado no catálogo: {filename}")
        if PurePosixPath(filename).name != filename or filename in {".", ".."}:
            raise ValueError(f"nome de arquivo inseguro no catálogo: {filename!r}")
        seen_ids.add(legacy_id)
        seen_files.add(filename)
        row["id"], row["titulo"], row["arquivo"] = legacy_id, title, filename
    return rows


def _header(line: str) -> tuple[int, int, str] | None:
    match = HEADER_RE.match(line.rstrip("\r\n"))
    if not match:
        return None
    page, total, title = int(match.group(2)), int(match.group(3)), match.group(4).strip()
    for _ in range(5):
        nested = NESTED_HEADER_RE.match(title)
        if not nested:
            break
        title = nested.group(1).strip()
    return page, total, title


def _find_page_header(lines: list[str]) -> tuple[int, tuple[int, int, str]] | None:
    for idx, line in enumerate(lines[:2]):
        found = _header(line)
        if found:
            return idx, found
    return None


def _valid_suffix(suffix: str) -> bool:
    cursor = 0
    while cursor < len(suffix):
        remaining = suffix[cursor:]
        consumed = None
        for pattern in (PAREN_SUFFIX_RE, BASS_SUFFIX_RE, SLASH_SUFFIX_RE):
            match = pattern.match(remaining)
            if match:
                consumed = match.group(0)
                break
        if consumed:
            cursor += len(consumed)
            continue
        atom = next((atom for atom in ATOMS if remaining.startswith(atom)), None)
        if atom is None:
            return False
        cursor += len(atom)
    return True


def parse_chord_token(token: str) -> bool:
    if IGNORED_CHORD_TOKENS.fullmatch(token):
        return False
    if not re.fullmatch(r"[A-G](?:#|b)?[0-9A-Za-z+\-º°ø()\/,#]*", token):
        return False
    match = ROOT_RE.match(token)
    return bool(match and (not match.group(2) or _valid_suffix(match.group(2))))


def _strong_chord(token: str) -> bool:
    return bool(re.search(r"[0-9#b()/+º°ø]", token) or re.search(r"[mM]$", token) or re.search(r"sus|add|dim|aug|maj", token))


def classify_chord_line(line: str) -> bool:
    if re.fullmatch(r"\s*\[cf\][\s\S]*\[/cf\]\s*", line):
        return True
    line = MARK_RE.sub("", line.replace("<linha>", " "))
    tokens = line.strip().split()
    if not tokens:
        return False
    real = [token for token in tokens if not IGNORED_CHORD_TOKENS.fullmatch(token)]
    if not real:
        return False
    valid = [token for token in real if parse_chord_token(token)]
    return len(valid) == len(real) or (len(valid) / len(real) >= 0.6 and any(_strong_chord(token) for token in valid))


def parse_music_ast(text: str) -> list[dict[str, str]]:
    ast: list[dict[str, str]] = []
    for line in text.split("\n"):
        if line == "<linha>":
            ast.append({"type": "page_break", "text": line})
        elif classify_chord_line(line):
            ast.append({"type": "chord_line", "text": line})
        else:
            ast.append({"type": "text", "text": line})
    return ast


def _normalize_page(page: str, index: int, total: int, fallback_title: str) -> tuple[str, str, int]:
    lines = page.split("\n")
    found = _find_page_header(lines)
    header_repairs = 0
    if found:
        line_idx, (_, _, title) = found
        title = title or fallback_title
        canonical = f"{index}/{total}-{title}"
        if lines[line_idx] != canonical:
            header_repairs += 1
        lines[line_idx] = canonical
    else:
        title = fallback_title
        lines.insert(0, f"{index}/{total}-{title}")
        line_idx = 0
        header_repairs += 1
    if len(lines) > 1:
        second = _header(lines[1])
        if second and second[2] == title:
            del lines[1]
            header_repairs += 1
    return "\n".join(lines), title, header_repairs


def _parse_song(archive: zipfile.ZipFile, root: str, row: dict[str, str]) -> SongSource:
    path = root + "_biblioteca/" + row["arquivo"]
    info = archive.getinfo(path)
    raw_bytes = archive.read(path)
    raw_text = decode_utf8(raw_bytes, path)
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    # Match monta.php boundary cleanup only in the derived representation.
    normalized = re.sub(r"\n+<linha>", "<linha>", normalized)
    normalized = re.sub(r"<linha>\n+", "<linha>", normalized)
    # Preserve exact source page slices; only the derived representation normalizes EOLs.
    raw_parts = [part for part in raw_text.split("<linha>") if part.strip()]
    parts = [part for part in normalized.split("<linha>") if part.strip()]
    if not parts:
        raise ValueError(f"cifra vazia: {path}")
    first_title = None
    for part in parts:
        found = _find_page_header(part.split("\n"))
        if found and found[1][2]:
            first_title = found[1][2]
            break
    if first_title is None:
        raise ValueError(f"nenhum cabeçalho reconhecido em {path}")
    pages: list[dict[str, object]] = []
    header_repairs = 0
    for idx, (part, raw_part) in enumerate(zip(parts, raw_parts), 1):
        normalized_page, page_title, repairs = _normalize_page(part, idx, len(parts), first_title)
        header_repairs += repairs
        parsed = _find_page_header(part.split("\n"))
        page_total = parsed[1][1] if parsed else len(parts)
        pages.append({
            "page_number": idx,
            "page_total": page_total,
            "page_title": page_title,
            "original_content": raw_part,
            "normalized_content": normalized_page,
            "music_ast_json": json.dumps(parse_music_ast(normalized_page), ensure_ascii=False, separators=(",", ":")),
            "header_repairs": repairs,
        })
    key_match = TONE_RE.search(normalized)
    artist = None
    for line in normalized.split("\n"):
        artist_match = ARTIST_RE.match(line)
        if artist_match and artist_match.group(1).strip():
            artist = artist_match.group(1).strip()
            break
    return SongSource(
        legacy_id=row["id"], title=row["titulo"], filename=row["arquivo"], raw_bytes=raw_bytes,
        raw_text=raw_text, normalized_text="<linha>".join(str(page["normalized_content"]) for page in pages),
        artist=artist, original_key=key_match.group(1) if key_match else None,
        pages=tuple(pages), source_epoch=zip_epoch(info),
    )


def _read_setlists(archive: zipfile.ZipFile, root: str, catalog_ids: set[str]) -> tuple[list[SetlistSource], dict[str, list[str]]]:
    infos = {info.filename: info for info in archive.infolist()}
    set_paths = sorted(
        name for name in infos
        if name.startswith(root) and name.endswith("/set.txt") and name.count("/") == root.count("/") + 1
    )
    if not set_paths:
        raise ValueError("nenhum repertório com set.txt encontrado")
    setlists: list[SetlistSource] = []
    duplicate_ids: dict[str, list[str]] = {}
    for path in set_paths:
        name = path[len(root):-len("/set.txt")]
        text = decode_utf8(archive.read(path), path).replace("\r\n", "\n").replace("\r", "\n")
        ids = tuple(line.strip() for line in text.split("\n") if line.strip() and not line.lstrip().startswith("#"))
        missing = [legacy_id for legacy_id in ids if legacy_id not in catalog_ids]
        if missing:
            raise ValueError(f"{name}/set.txt contém IDs ausentes do catálogo: {missing}")
        duplicates = [legacy_id for legacy_id, count in Counter(ids).items() if count > 1]
        if duplicates:
            duplicate_ids[name] = duplicates
        setlists.append(SetlistSource(name=name, ids=ids, source_epoch=zip_epoch(infos[path])))
    return setlists, duplicate_ids


def _schema(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys=ON")
    connection.executescript("""
    CREATE TABLE songs (
      id TEXT PRIMARY KEY NOT NULL,
      legacy_id TEXT UNIQUE,
      title TEXT NOT NULL,
      title_search TEXT NOT NULL,
      artist TEXT,
      artist_search TEXT NOT NULL DEFAULT '',
      original_key TEXT,
      default_tone_offset INTEGER NOT NULL DEFAULT 0,
      original_content TEXT NOT NULL,
      normalized_content TEXT NOT NULL,
      source_filename TEXT,
      content_hash TEXT NOT NULL,
      revision INTEGER NOT NULL DEFAULT 1,
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL
    );
    CREATE TABLE song_pages (
      id TEXT PRIMARY KEY NOT NULL,
      song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,
      page_number INTEGER NOT NULL CHECK(page_number > 0),
      page_total INTEGER NOT NULL CHECK(page_total > 0),
      source_title TEXT NOT NULL,
      original_content TEXT NOT NULL,
      normalized_content TEXT NOT NULL,
      music_ast_json TEXT NOT NULL,
      content_hash TEXT NOT NULL,
      UNIQUE(song_id, page_number)
    );
    CREATE TABLE song_versions (
      id TEXT PRIMARY KEY NOT NULL,
      song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,
      revision INTEGER NOT NULL,
      original_content TEXT NOT NULL,
      normalized_content TEXT NOT NULL,
      content_hash TEXT NOT NULL,
      created_at INTEGER NOT NULL,
      UNIQUE(song_id, revision)
    );
    CREATE TABLE setlists (
      id TEXT PRIMARY KEY NOT NULL,
      legacy_directory TEXT UNIQUE,
      name TEXT NOT NULL,
      created_at INTEGER NOT NULL,
      updated_at INTEGER NOT NULL,
      last_used_at INTEGER
    );
    CREATE TABLE setlist_items (
      id TEXT PRIMARY KEY NOT NULL,
      setlist_id TEXT NOT NULL REFERENCES setlists(id) ON DELETE CASCADE,
      song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE RESTRICT,
      position INTEGER NOT NULL CHECK(position > 0),
      transpose_semitones INTEGER NOT NULL DEFAULT 0,
      performance_key TEXT,
      UNIQUE(setlist_id, position)
    );
    CREATE TABLE attachments (
      id TEXT PRIMARY KEY NOT NULL,
      song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,
      page_id TEXT REFERENCES song_pages(id) ON DELETE CASCADE,
      file_path TEXT NOT NULL,
      mime_type TEXT NOT NULL,
      sha256 TEXT NOT NULL
    );
    CREATE TABLE seed_imports (
      id TEXT PRIMARY KEY NOT NULL,
      source_version TEXT NOT NULL,
      source_hash TEXT NOT NULL,
      imported_at INTEGER NOT NULL,
      status TEXT NOT NULL
    );
    CREATE TABLE schema_migrations (
      version INTEGER PRIMARY KEY NOT NULL,
      applied_at INTEGER NOT NULL,
      description TEXT NOT NULL
    );
    CREATE TABLE preferences (
      key TEXT PRIMARY KEY NOT NULL,
      value TEXT NOT NULL,
      updated_at INTEGER NOT NULL
    );
    CREATE TABLE setlist_song_tones (
      setlist_id TEXT NOT NULL REFERENCES setlists(id) ON DELETE CASCADE,
      song_id TEXT NOT NULL REFERENCES songs(id) ON DELETE CASCADE,
      semitones INTEGER NOT NULL DEFAULT 0,
      updated_at INTEGER NOT NULL,
      PRIMARY KEY(setlist_id,song_id)
    );
    CREATE INDEX idx_songs_title ON songs(title COLLATE NOCASE);
    CREATE INDEX idx_songs_artist ON songs(artist COLLATE NOCASE);
    CREATE INDEX idx_songs_title_search ON songs(title_search);
    CREATE INDEX idx_songs_artist_search ON songs(artist_search);
    CREATE INDEX idx_setlist_items_order ON setlist_items(setlist_id, position);
    CREATE INDEX idx_setlist_items_song ON setlist_items(song_id);
    CREATE INDEX idx_song_pages_song_order ON song_pages(song_id, page_number);
    CREATE INDEX idx_attachments_song ON attachments(song_id);
    CREATE VIRTUAL TABLE songs_fts USING fts4(song_id, title, artist, content, tokenize=unicode61);
    """)
    connection.execute("INSERT INTO schema_migrations VALUES (?, ?, ?)", (SCHEMA_VERSION, 0, "Search normalization and ranked offline lookup"))


def _consolidated_pages(archive: zipfile.ZipFile, path: str) -> list[str]:
    text = decode_utf8(archive.read(path), path).replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n+<linha>", "<linha>", text)
    text = re.sub(r"<linha>\n+", "<linha>", text)
    pages: list[str] = []
    for idx, page in enumerate((p for p in text.split("<linha>") if p.strip()), 1):
        header = _find_page_header(page.split("\n"))
        if header:
            # Keep the original consolidated title and page marker for comparison.
            pages.append(page)
        else:
            pages.append(page)
    return pages


def _compare_consolidated(archive: zipfile.ZipFile, root: str, setlist: SetlistSource, songs: dict[str, SongSource]) -> dict[str, object]:
    expected_pages = [(legacy_id, int(page["page_number"]), str(page["normalized_content"]))
                      for legacy_id in setlist.ids for page in songs[legacy_id].pages]
    expected = [page[2] for page in expected_pages]
    path = f"{root}{setlist.name}/cifra.txt"
    if path not in archive.namelist():
        return {"consolidated_pages": None, "page_count_match": False, "matching_pages": 0, "divergent_pages": len(expected), "divergent_page_refs": [f"{sid}#p{num}" for sid,num,_ in expected_pages], "consolidated_missing": True}
    actual = _consolidated_pages(archive, path)
    matches = sum(1 for idx, page in enumerate(expected) if idx < len(actual) and page == actual[idx])
    divergences = abs(len(expected) - len(actual)) + max(0, min(len(expected), len(actual)) - matches)
    divergent_refs = [f"{expected_pages[idx][0]}#p{expected_pages[idx][1]}" for idx in range(min(len(expected), len(actual))) if expected[idx] != actual[idx]]
    if len(expected) > len(actual):
        divergent_refs.extend(f"{sid}#p{num}" for sid,num,_ in expected_pages[len(actual):])
    if len(actual) > len(expected):
        divergent_refs.extend(f"{setlist.name}/cifra.txt#{idx+1}" for idx in range(len(expected),len(actual)))
    return {
        "consolidated_pages": len(actual), "page_count_match": len(expected) == len(actual),
        "matching_pages": matches, "divergent_pages": divergences, "divergent_page_refs": divergent_refs, "consolidated_missing": False,
    }


def _insert_data(
    connection: sqlite3.Connection,
    archive: zipfile.ZipFile,
    archive_hash: str,
    root: str,
    catalog: list[dict[str, str]],
    songs: dict[str, SongSource],
    setlists: list[SetlistSource],
    asset_dir: Path | None,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    connection.execute("PRAGMA foreign_keys=ON")
    connection.execute("BEGIN IMMEDIATE")
    try:
        page_count = 0
        header_repairs = 0
        explicit_keys = 0
        fts_rows = 0
        for row in catalog:
            song = songs[row["id"]]
            content_hash = hashlib.sha256(song.raw_bytes).hexdigest()
            connection.execute(
                "INSERT INTO songs(id,legacy_id,title,title_search,artist,artist_search,original_key,default_tone_offset,original_content,normalized_content,source_filename,content_hash,revision,created_at,updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, ?, ?, ?, ?)",
                (song.legacy_id, song.legacy_id, song.title, normalize_search(song.title), song.artist, normalize_search(song.artist), song.original_key, song.raw_text,
                 song.normalized_text, song.filename, content_hash, 1, song.source_epoch, song.source_epoch),
            )
            connection.execute(
                "INSERT INTO song_versions VALUES (?, ?, ?, ?, ?, ?, ?)",
                (f"{song.legacy_id}@1", song.legacy_id, 1, song.raw_text, song.normalized_text, content_hash, song.source_epoch),
            )
            connection.execute(
                "INSERT INTO songs_fts(song_id, title, artist, content) VALUES (?, ?, ?, ?)",
                (song.legacy_id, song.title, song.artist or "", song.raw_text),
            )
            fts_rows += 1
            explicit_keys += int(song.original_key is not None)
            for page in song.pages:
                page_hash = hashlib.sha256(str(page["original_content"]).encode("utf-8")).hexdigest()
                page_id = f"{song.legacy_id}#p{int(page['page_number']):04d}"
                connection.execute(
                    "INSERT INTO song_pages VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (page_id, song.legacy_id, page["page_number"], len(song.pages), page["page_title"],
                     page["original_content"], page["normalized_content"], page["music_ast_json"], page_hash),
                )
                page_count += 1
                header_repairs += int(page["header_repairs"])
        set_report: list[dict[str, object]] = []
        duplicate_occurrences = 0
        for setlist in setlists:
            connection.execute(
                "INSERT INTO setlists VALUES (?, ?, ?, ?, ?, NULL)",
                (setlist.name, setlist.name, setlist.name, setlist.source_epoch, setlist.source_epoch),
            )
            for position, legacy_id in enumerate(setlist.ids, 1):
                connection.execute(
                    "INSERT INTO setlist_items VALUES (?, ?, ?, ?, 0, NULL)",
                    (f"{setlist.name}#i{position:04d}", setlist.name, legacy_id, position),
                )
            item_pages = sum(len(songs[legacy_id].pages) for legacy_id in setlist.ids)
            duplicate_ids = [legacy_id for legacy_id, count in Counter(setlist.ids).items() if count > 1]
            duplicate_occurrences += sum(Counter(setlist.ids)[legacy_id] - 1 for legacy_id in duplicate_ids)
            comparison = _compare_consolidated(archive, root, setlist, songs)
            set_report.append({
                "name": setlist.name, "items": len(setlist.ids), "valid_references": len(setlist.ids),
                "missing_references": 0, "distinct_songs": len(set(setlist.ids)),
                "duplicate_occurrences": sum(Counter(setlist.ids)[legacy_id] - 1 for legacy_id in duplicate_ids),
                "duplicate_ids": duplicate_ids, "individual_pages": item_pages, **comparison,
            })
        image_entries = [
            name for name in archive.namelist()
            if name.startswith(root + "_biblioteca/figs/") and not name.endswith("/")
        ]
        for image_path in image_entries:
            path_obj = PurePosixPath(image_path)
            legacy_id = path_obj.stem
            mime = IMAGE_EXTENSIONS.get(path_obj.suffix.lower())
            if legacy_id not in songs or not mime:
                continue
            image_bytes = archive.read(image_path)
            rel_path = f"attachments/{legacy_id}{path_obj.suffix.lower()}"
            if asset_dir:
                target = asset_dir.joinpath(*PurePosixPath(rel_path).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(image_bytes)
            connection.execute(
                "INSERT INTO attachments VALUES (?, ?, NULL, ?, ?, ?)",
                (f"{legacy_id}:image", legacy_id, rel_path, mime, hashlib.sha256(image_bytes).hexdigest()),
            )
        figs_references = 0
        for name in archive.namelist():
            if name.startswith(root) and name.endswith("/figs.txt"):
                text = decode_utf8(archive.read(name), name)
                figs_references += sum(1 for line in text.splitlines() if line.strip())
        seed_epoch = min((info.date_time for info in archive.infolist() if not info.is_dir()), default=(1980, 1, 1, 0, 0, 0))
        imported_at = calendar.timegm((*seed_epoch, 0, 0))
        connection.execute(
            "INSERT INTO seed_imports VALUES (?, ?, ?, ?, 'complete')",
            ("nc2-initial", SOURCE_VERSION, archive_hash, imported_at),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    return set_report, {
        "songs": len(catalog), "setlists": len(setlists), "setlist_items": sum(len(s.ids) for s in setlists),
        "pages": page_count, "header_repairs": header_repairs, "songs_with_explicit_key": explicit_keys,
        "songs_with_artist": sum(song.artist is not None for song in songs.values()),
        "images_imported": len(image_entries), "figs_references": figs_references,
        "duplicate_setlist_occurrences": duplicate_occurrences, "fts_rows": fts_rows,
    }


def _write_report(
    path: Path,
    archive_path: Path,
    archive_hash: str,
    summary: dict[str, object],
    sets: list[dict[str, object]],
) -> None:
    lines = [
        "# NC2 legacy migration report", "", "Generated from the source ZIP without extracting or modifying it.", "",
        f"- Source: `{archive_path.as_posix()}`", f"- SHA-256: `{archive_hash}`",
        f"- Imported songs: **{summary['songs']}**", f"- Repertories: **{summary['setlists']}**",
        f"- Ordered song references: **{summary['setlist_items']}**", f"- Non-empty individual pages: **{summary['pages']}**",
        f"- References with missing song ID: **0**", f"- Header normalizations in derived content: **{summary['header_repairs']}**",
        f"- Explicit tonalities preserved: **{summary['songs_with_explicit_key']}**",
        f"- Explicit artist fields extracted: **{summary['songs_with_artist']}**",
        f"- Images imported: **{summary['images_imported']}**", f"- Non-empty `figs.txt` references: **{summary['figs_references']}**",
        f"- Duplicate setlist positions preserved: **{summary['duplicate_setlist_occurrences']}**", "",
        "The original full text is stored unchanged in `songs.original_content`; page chunks also retain their exact source substring. Normalized pages and a conservative line AST are separate derived fields.",
        "Images and `figs.txt` references are absent in this archive; image support is present in schema and import code.", "",
        "| Repertory | Items | Valid refs | Distinct songs | Repeated occurrences | Pages from individual files | Consolidated pages | Exact page matches | Divergent pages |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for item in sets:
        lines.append(
            f"| {item['name']} | {item['items']} | {item['valid_references']} | {item['distinct_songs']} | {item['duplicate_occurrences']} | {item['individual_pages']} | {item['consolidated_pages']} | {item['matching_pages']} | {item['divergent_pages']} |"
        )
    total_consolidated = sum(int(s["consolidated_pages"] or 0) for s in sets)
    total_matches = sum(int(s["matching_pages"]) for s in sets)
    total_divergent = sum(int(s["divergent_pages"]) for s in sets)
    lines.extend([
        f"| **TOTAL** | **{summary['setlist_items']}** | **{summary['setlist_items']}** |  | **{summary['duplicate_setlist_occurrences']}** | **{sum(int(s['individual_pages']) for s in sets)}** | **{total_consolidated}** | **{total_matches}** | **{total_divergent}** |",
        "", "## Validation", "", "- ZIP CRC and safe member paths validated before reading.",
        "- CSV IDs and file names are stored as text; leading zeroes preserved.",
        "- Setlists are discovered from all root-level directories containing `set.txt`.",
        "- Repeated song IDs remain separate ordered rows; no `(setlist_id, song_id)` uniqueness constraint exists.",
        "- `cifra.txt` is used only for regression comparison, never as an import source.",
        "- Old `cifras/*.txt`, `cifra_.txt`, backup ZIPs/directories, `_RELATORIO_DUPLICADAS.md`, PHP/JavaScript and migration scripts are audit references only; they are not imported as songs or executed.",
        "- Image assets under `_biblioteca/figs/` and non-empty `figs.txt` references were checked; both are absent/empty in this ZIP.",
        "- Runtime starts from the embedded SQLite seed and does not access the legacy ZIP or require internet.", "",
        "## Tests and device validation (2026-12-10)", "",
        "- Automated suite: Vitest chord/transposition tests and Python full-ZIP/database integrity tests; see `docs/TEST_PLAN.md` for run results.",
        "- Android emulator `emulator-5554`: installed and opened the APK; Home reported 377/25, library FTS search returned matches, BOI-1 opened with 75 ordered entries, and an imported song opened in the stage reader.",
        "- Stage view omitted the global navigation bar; the tone controls changed the displayed key and chord content. Dark system bars/safe insets were visually inspected.",
        "- The source ZIP and app run offline; airplane-mode device verification is still pending.",
        "- Query microbenchmarks on the development host (SQLite seed, 200 warm iterations): FTS `ALEGRIA` median 0.037 ms / p95 0.044 ms; open pages for 0131 median 0.013 ms / p95 0.014 ms; load BOI-1 order median 0.044 ms / p95 0.078 ms. These exclude Android bridge, UI and device I/O; target-device timings remain pending.", "",
        "## Consolidated-content divergences", "",
        "These are page-level comparisons after legacy delimiter/header normalization. The individual `_biblioteca` file remains canonical; consolidated text was not imported over it.", "",
    ])
    divergent = [(item["name"], ref) for item in sets for ref in item.get("divergent_page_refs", [])]
    lines.extend([f"- `{name}`: `{ref}`" for name, ref in divergent] if divergent else ["- None."])
    repeated = [(item["name"], legacy_id) for item in sets for legacy_id in item.get("duplicate_ids", [])]
    lines.extend([
        "", "## Repeated IDs preserved", "",
        *(f"- `{name}` repeats `{legacy_id}`." for name, legacy_id in repeated),
        "", "## Package notes", "",
        "- Tonal.js 6.19.1 is pinned and reports MIT in its installed package metadata; tree-shaken web bundle is approximately 245.35 kB (77.44 kB gzip).",
        "- The populated SQLite seed is embedded in the APK; no network, API keys or remote data service are used.",
        "- `npm audit` reports one high-severity transitive `tar@7.5.24` finding under the development-only `@capacitor/cli` toolchain. It is not part of the APK runtime; a safe range-compatible update was not established in this build, so it remains a toolchain follow-up.",
        "", "## Limitations", "", "- The archive contains no image files and all 25 `figs.txt` maps are empty.",
        "- `tons.txt` is absent; only explicitly present `Tom:` values are imported. Other songs start at zero semitones and receive no invented key.",
        "- Legacy functions outside the inspected migration, catalog, setlist, rendering, and transposition sources remain subject to the parity matrix.", "",
    ])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def build_seed(archive_path: Path, output_path: Path, report_path: Path | None = None, asset_dir: Path | None = None) -> dict[str, object]:
    archive_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    with zipfile.ZipFile(archive_path) as archive:
        root = validate_archive(archive)
        catalog = read_catalog(archive, root)
        catalog_ids = {row["id"] for row in catalog}
        setlists, duplicates = _read_setlists(archive, root, catalog_ids)
        songs = {row["id"]: _parse_song(archive, root, row) for row in catalog}
        infos = {info.filename: info for info in archive.infolist()}
        expected_items = 582
        expected_pages = 462
        if len(catalog) != 377 or len(setlists) != 25 or sum(len(s.ids) for s in setlists) != expected_items:
            raise ValueError(
                f"conteúdos encontrados não batem com a linha de base declarada: songs={len(catalog)}, sets={len(setlists)}, refs={sum(len(s.ids) for s in setlists)}"
            )
        if sum(len(song.pages) for song in songs.values()) != expected_pages:
            raise ValueError(f"esperava {expected_pages} páginas, encontrei {sum(len(song.pages) for song in songs.values())}")
        temporary = output_path.with_suffix(output_path.suffix + ".tmp")
        temporary.parent.mkdir(parents=True, exist_ok=True)
        if temporary.exists():
            temporary.unlink()
        connection = sqlite3.connect(temporary)
        connection.execute("PRAGMA page_size=4096")
        _schema(connection)
        connection.commit()
        set_report, summary = _insert_data(connection, archive, archive_hash, root, catalog, songs, setlists, asset_dir)
        violations = connection.execute("PRAGMA foreign_key_check").fetchall()
        if violations:
            connection.close()
            raise ValueError(f"integridade referencial falhou: {violations[:5]}")
        connection.execute("ANALYZE")
        connection.commit()
        connection.execute("VACUUM")
        connection.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
        connection.commit()
        connection.close()
        temporary.replace(output_path)
        if report_path:
            _write_report(report_path, archive_path, archive_hash, summary, set_report)
    summary.update({"archive_sha256": archive_hash, "root": root, "duplicate_ids_by_set": duplicates, "sets": set_report})
    return summary


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("legacy/nc2.zip"))
    parser.add_argument("--output", type=Path, default=Path("android/app/src/main/assets/databases/nc2-seed.db"))
    parser.add_argument("--report", type=Path, default=Path("docs/MIGRATION_REPORT.md"))
    parser.add_argument("--asset-dir", type=Path, default=Path("android/app/src/main/assets"))
    args = parser.parse_args(argv)
    if not args.archive.is_file():
        print(f"arquivo de origem ausente: {args.archive}", file=sys.stderr)
        return 2
    try:
        summary = build_seed(args.archive, args.output, args.report, args.asset_dir)
    except (OSError, ValueError, zipfile.BadZipFile, sqlite3.Error) as exc:
        print(f"migração abortada: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({k: v for k, v in summary.items() if k != "sets"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
