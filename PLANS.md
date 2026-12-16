# CrowdSet roadmap

Status reviewed 2026-12-10. Legacy source is `legacy/nc2.zip` (read-only); no files under `legacy/` are modified.

## Identidade e escopo do produto (2026-12-16)

- O produto passa a se chamar CrowdSet e será gratuito e voltado a todos os músicos; a identidade visual está em `references/design/crowdset-logo-original.jpg`.
- Os repertórios BOI atualmente empacotados são exemplos de demonstração para validar fluxos com dados reais. Eles não definem o produto e não devem ser publicados como acervo CrowdSet.
- O APK e os dados continuam locais e offline-first. A sincronização entre aparelhos permanece pendente e não deve ser apresentada como funcionalidade disponível.

| Phase | Delivery | Status | Evidence / remaining work |
|---|---|---|---|
| 0 | Audit source and environment | Complete for supplied ZIP | ZIP CRC/path validation; census and exceptions in [MIGRATION_REPORT.md](docs/MIGRATION_REPORT.md). |
| 1 | React/TypeScript/Capacitor Android foundation | Complete for debug | Strict TypeScript, lockfile, dark native system bars and safe-area insets; emulator install. |
| 2 | SQLite schema and offline seed | Complete for read-only corpus | Version 2 schema; 377 songs, 25 setlists, 582 entries, 462 pages embedded in APK; FTS4, foreign keys and seed marker. CRUD/backup remain. |
| 3 | Library, search, setlists and stage reader | Functional for imported corpus | SQLite-backed search, all setlists and ordered songs, preloaded presentation playback, page/song navigation and temporary transpose; editor, sorting/filter controls and user management remain. |
| 4 | Musical parsing/transposition | First usable implementation | Conservative chord-line parser and Tonal.js transposer with legacy spelling and markers. Corpus-wide parity and ambiguous-line review remain. |
| 5 | Design and navigation | Home and core read flows implemented | Home follows supplied reference; stage omits global navigation, fits monospaced pages without scroll, warns below readable size, and holds the display awake. Phone emulator portrait/landscape viewport checks complete; physical tablet/accessibility review remains. |
| 6 | ADM and imports | Pending | Local CRUD, paste/file import, preview/review, conflict handling and revision management. |
| 7 | Synchronized stage | Blocked pending implementation and devices | Nearby discovery, leader-only shared state, reconnect/event ordering need two or more physical Android devices and offline radio tests. |
| 8 | Bluetooth pedal / admin transfer | Pending physical proof | M-VAVE HID, simultaneous pedal and admin communication, interrupted transfer and rollback. |
| 9 | Backup and restore | Pending | Versioned package, validation, review, transactional restore and data-preservation tests. |
| 10 | Homologation / release | Pending | 2 GB device, tablet/orientation, airplane mode, endurance, measured targets and signed release. |

## Current build and implementation notes

- Rebuild the database with `python scripts/import_legacy.py`; run `npm test`; build with `npm.cmd run android:debug`.
- Debug APK: `android/app/build/outputs/apk/debug/app-debug.apk`.
- Emulator screenshots: `home-migration.png`, `search-migration.png`, `stage-migration.png`, `tone-picker-migration.png`.
- APK seed data is local and read-only by default. First launch imports the packaged SQLite database; later launches use the internal database and seed marker. Upgrades do not replace existing data; missing seed records are inserted with conflict-ignore semantics.
- IDs are text keys preserving leading zeroes. Repeated setlist entries are separate rows and remain navigable.
- Only explicit tonalities were imported. The source ZIP has no `tons.txt`; the four explicit `Tom:` values are retained. Presentation changes are temporary in individual and repertory playback. Admin mode is locally PIN-gated; an explicit floppy action saves a song default or a repertory-specific value, and the original key remains intact. SQLite checks a short-lived native capability token before any tone write. Session transport is not implemented; when added, shared tone control must be leader-only.
- Schema v3 adds song default tone offsets and per-setlist/per-song settings; upgrade resets legacy auto-saved setlist shifts because they were not administrator-approved. User edits elsewhere remain untouched.
- Search now uses only normalized original catalog titles; exact title ranks first, then title prefix, complete title-word phrases and partial title. It ignores accents/case/extra spaces and does not search lyrics, chords, FTS content or artist fields. Schema v4 backfills normalized keys without replacing the 377-song catalog. `npm test` passed (6 Vitest + 4 Python full-corpus tests), and the rebuilt APK was installed on `emulator-5554`; `Alegria` returns only `ALEGRIA GERAL`, while lyric-only `abacate` returns “Nenhuma música encontrada”. See current evidence in `docs/MIGRATION_REPORT.md`. Previous broad FTS search captures describe superseded behavior.
- The source ZIP contains no image assets or populated `figs.txt`; no images are fabricated. Runtime image display/lazy loading remains pending source files and UI work.
- `Nearby`, Bluetooth HID, ADM CRUD/import, backup/restore and physical-device performance are not represented as complete.
- Stage playback now batch-loads every distinct song in the chosen setlist from SQLite before starting, preserves original order and repeated positions, and uses one flow from Palco and setlist detail. The reader advances through pages before moving to the next song, hides global navigation, uses no scroll, and keeps the device awake. Phone emulator portrait and landscape evidence and the remaining physical tablet validation are recorded in `docs/TEST_PLAN.md` and `docs/MIGRATION_REPORT.md`.
