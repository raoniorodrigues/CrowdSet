# SQLite local database

## Runtime and seeding

The app uses Android's native SQLite through the Capacitor `CatalogStorage` plugin. `android/app/src/main/assets/databases/nc2-seed.db` is built from `legacy/nc2.zip` by `scripts/import_legacy.py`; the archive is never extracted or edited. The APK works offline and does not connect to a remote database.

On a new install, the native plugin copies the bundled SQLite seed into private app storage. On later opens it checks the `seed_imports` marker. It never replaces the existing database. On an upgrade, schema migrations run before missing seed records are inserted with `INSERT OR IGNORE`, preserving local values and content. Schema version is 4 (`PRAGMA user_version=4`). Version 4 adds normalized accent-insensitive title/artist search fields and indexes; existing records are backfilled transactionally without reseeding or overwriting user data.

## Tables

- `songs`: central song record; `id` and `legacy_id` are text, preserving original identifiers and leading zeroes. `title_search` and `artist_search` are lowercase, accent-free and whitespace-normalized lookup keys. `original_content` is the raw full source; normalized content, optional explicit artist/key, source filename, hash and revision are separate fields.
- `song_pages`: source slice, normalized page, page number/total and conservative line AST. One song remains one song regardless of page count.
- `song_versions`: immutable imported revision snapshot; later editing should append revisions.
- `setlists`: discovered repertory directory and display name, plus local last-opened time.
- `setlist_items`: ordered references to central songs. The retained `transpose_semitones` column is not used for new presentation changes. Unique only by setlist and position; repeated songs are valid.
- `songs.default_tone_offset`: administrator-persisted song default. `original_key` stays immutable and is the restoration reference.
- `setlist_song_tones`: administrator-persisted override keyed by repertory and song; it applies to every repeated occurrence. An absent override falls back to song default, then zero semitones.
- `attachments`: local path, MIME type and checksum. No image assets were present in the supplied archive.
- `songs_fts`: FTS4 index over ID/title/artist/content, used for offline title/artist token-prefix and lyric lookup. Native search combines it with bound normalized substring matches and ranks exact title, title prefix, title word, title substring, artist, then lyric matches. Query tokens are sanitized before FTS parsing; SQL values remain bound parameters.
- `seed_imports`, `schema_migrations`, `preferences`: import marker, migration history, local settings and salted PBKDF2 PIN verifier. A short-lived native capability is required again at every tone write; PIN and capability are not stored in clear text.

Indexes cover title, normalized title/artist, page order and setlist position. Foreign keys are enabled in the Android plugin and validated by the importer. Seed insertion is transaction-protected and idempotent. Presentation transposition is memory-only; only native admin-authorized methods can persist tone values.

## Imported corpus evidence

The current seed contains **377 songs, 25 setlists, 582 ordered entries and 462 nonempty pages**. The report records per-set counts, duplicate positions and comparisons against consolidated files. No image or tone override file exists in the archive; explicit `Tom:` metadata is preserved without inferring keys from chord progressions.

## Planned schema work

Add transactional user editing, conflict/revision behavior, attachment storage and checks, per-user preferences, backup/restore, and session/event tables when those features are implemented. Do not overwrite imported or user-edited content during app upgrades. See [MIGRATION_REPORT.md](MIGRATION_REPORT.md) and [ARCHITECTURE.md](ARCHITECTURE.md).
