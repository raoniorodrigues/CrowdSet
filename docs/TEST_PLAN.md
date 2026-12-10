# Test plan and current evidence

Run the automated suite with `npm test` (Vitest and Python `unittest`). Build/install with `npm.cmd run android:debug` and `android run --apks=android/app/build/outputs/apk/debug/app-debug.apk --device=emulator-5554`.

## Implemented automated coverage

- Full source ZIP validation and catalog/setlist census.
- 377 songs, 25 setlists, 582 relationships, 462 pages, no broken foreign keys, no empty song records.
- Leading zero preservation; order and repeated entries; three-page song; FTS title/content lookup; exact full raw text preservation and schema version 2.
- Tonal transposition fixtures for suffixes, inversions, flat/sharp spelling, lyric preservation, explicit bracket chords, legacy section labels, `2|` markers, `Tom:` metadata and zero-offset restoration.
- Automated test run on 2026-12-10: Vitest 6 passed; Python migration tests 3 passed.

## Emulator validation performed

- Installed and launched the debug APK on `emulator-5554`; Home displayed 377/25 from the native SQLite database.
- Opened the full repertory list; BOI-1 showed 75 songs in source order; opened its first song and read source content.
- Changed tone by semitone and direct key selection; displayed key/content changed. A setlist item retained its selection after leaving and reloading the repertory. The reader has no global navigation bar and native system bars are dark.
- Searched `ALEGRIA` in the library; results returned across catalog content.
- Captures are `home-migration.png`, `search-migration.png`, `stage-migration.png` and `tone-picker-migration.png` in the workspace.

## Still required before release

- Add parser fixtures and automated comparisons for every chord/marker ambiguity in the full corpus; investigate all consolidated page differences listed in the migration report.
- Validate setlist navigation across every repertoire, repeated entries, every page, and tone persistence after process restart.
- Verify first-launch seed and upgrade preservation from a true clean install and a populated v1 database; current emulator update retained its DB and the seed marker.
- Measure cold start, search, open, next-song and transposition on target Android devices, including 2 GB RAM; current timings are not claimed as measured.
- Airplane-mode launch and search, tablet, portrait/landscape, screen readers, font scaling and API-level coverage.
- Nearby two-device/offline reconnection, leader/participant authorization, Bluetooth HID/pedal, admin transfer, backup/restore and 6-hour endurance require physical Android devices.
- Release signing and package-size review are still required.
