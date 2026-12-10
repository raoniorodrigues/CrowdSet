# Test plan and current evidence

Run the automated suite with `npm test` (Vitest and Python `unittest`). Build/install with `npm.cmd run android:debug` and `android run --apks=android/app/build/outputs/apk/debug/app-debug.apk --device=emulator-5554`.

## Implemented automated coverage

- Full source ZIP validation and catalog/setlist census.
- 377 songs, 25 setlists, 582 relationships, 462 pages, no broken foreign keys, no empty song records.
- Leading zero preservation; order and repeated entries; three-page song; FTS title/content lookup; exact full raw text preservation and schema version 4, with no tone overrides seeded.
- Search integration over all 377 imported songs: title-only lookup; `Alegria` and exact `Alegria Geral` rank `ALEGRIA GERAL` first; partial `Alegria Ge` matches; `Nago` and `Nagô` are equivalent; a term verified to exist in lyrics but not any title (`abacate`) returns no songs; nonexistent terms return none; empty query restores the paged library. Normalization also collapses whitespace and strips accents/case.
- Tonal transposition fixtures for suffixes, inversions, flat/sharp spelling, lyric preservation, explicit bracket chords, legacy section labels, `2|` markers, `Tom:` metadata and zero-offset restoration.
- Presentation preload/integrity over all 25 repertories: every ordered entry resolves to a song with nonempty pages; repeated IDs remain separate positions; corpus contains one-, two- and three-page songs.
- Native tone write methods require an authenticated ephemeral ADM capability. Song default and repertory override are separate; `original_key` is not mutated.
- Automated test run on 2026-12-10 after title-only search change: Vitest 6 passed; Python migration/search tests 4 passed over the full real archive.

## Emulator validation performed

- Installed and launched the debug APK on `emulator-5554`; Home displayed 377/25 from the native SQLite database.
- Opened the full repertory list; BOI-1 showed 75 songs in source order; opened its first song and read source content.
- Changed tone by semitone on the installed APK; the display changed in memory. In ADM mode the save icon appeared only while dirty; saving the song default closed the dialog, hid the icon and restored the saved offset when reopening. The restore-original and repertory-specific choices compile and are visible in the final APK; those two branches still need manual confirmation.
- The reader has no global navigation bar and native system bars are dark; tone controls were compacted to reserve space for the ADM-only save icon.
- Stage flow tested in the installed APK from the Palco selector: BOI-1 opened at position 1/page 1; Next opened AINDA E CEDO at position 2/page 1; another Next advanced to page 2/2; the following Next opened position 3. Screen capture confirmed compact reader, monospaced raw alignment, no global nav and `KEEP_SCREEN_ON` on the activity window. See `stage-final-select.png`, `stage-final-first.png`, `stage-final-second.png`, `stage-final-page2-fit.png` and `stage-final-third-song.png`.
- SERT playback reached EVIDENCIAS at position 7/9 and displayed page 1/3. Landscape viewport (`adb shell wm size 2400x1080`) displayed the same 3-page content and raised the explicit readability warning at 5.1 CSS px rather than silently scrolling/clipping; restore display size to `1080x2400` after the check. Captures: `stage-final-3pages.png`, `stage-final-landscape.png`.
- Installed title-only APK evidence on `emulator-5554`: `search-title-alegria.png` returns only `ALEGRIA GERAL` for `Alegria`; `search-title-no-lyrics.png` returns the exact message “Nenhuma música encontrada” for `abacate`, which exists in lyric content but not in any catalog title. Existing `search-fixed-*` captures document the previous broader scope and are historical only.
- Extracted the installed runtime SQLite database read-only: schema version 4, 377 songs, 462 pages, `0001` normalized to `alegria geral`, zero foreign-key violations. The update retained the existing local database; no corpus rows were removed or changed.
- Latest policy captures are `tone-final-home.png`, `tone-final-stage-dirty.png` and `tone-final-save-dialog.png`; earlier corpus captures are `home-migration.png`, `search-migration.png`, `stage-migration.png` and `tone-picker-migration.png`.

## Still required before release

- Add parser fixtures and automated comparisons for every chord/marker ambiguity in the full corpus; investigate all consolidated page differences listed in the migration report.
- Validate setlist navigation across every repertoire, repeated entries, every page, and tone persistence after process restart.
- Verify first-launch seed and upgrade preservation from a true clean install and a populated v1 database; current emulator update retained its DB and the seed marker.
- Measure cold start, search, open, next-song and transposition on target Android devices, including 2 GB RAM; current timings are not claimed as measured.
- Airplane-mode launch and search, physical tablet, physical portrait/landscape, screen readers, font scaling and API-level coverage. A 2560x1600 tablet-sized viewport was simulated; a physical 10-inch device was not available in this run.
- Nearby two-device/offline reconnection, leader/participant authorization, Bluetooth HID/pedal, admin transfer, backup/restore and 6-hour endurance require physical Android devices.
- Release signing and package-size review are still required.
