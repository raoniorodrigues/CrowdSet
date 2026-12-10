# NC2 legacy migration report

Generated from the source ZIP without extracting or modifying it.

- Source: `legacy/nc2.zip`
- SHA-256: `9a0fb01aa887fa3bed324e32d04798d156685bb95e30639816324240e1bb209b`
- Imported songs: **377**
- Repertories: **25**
- Ordered song references: **582**
- Non-empty individual pages: **462**
- References with missing song ID: **0**
- Header normalizations in derived content: **20**
- Explicit tonalities preserved: **4**
- Explicit artist fields extracted: **0**
- Images imported: **0**
- Non-empty `figs.txt` references: **0**
- Duplicate setlist positions preserved: **4**

The original full text is stored unchanged in `songs.original_content`; page chunks also retain their exact source substring. Normalized pages and a conservative line AST are separate derived fields.
SQLite schema is v4. It adds accent-insensitive normalized search keys and indexes; the update backfills the existing catalog in place. Search integration tests cover all 377 imported songs, and the installed APK evidence is documented in [TEST_PLAN.md](TEST_PLAN.md).
Images and `figs.txt` references are absent in this archive; image support is present in schema and import code.

| Repertory | Items | Valid refs | Distinct songs | Repeated occurrences | Pages from individual files | Consolidated pages | Exact page matches | Divergent pages |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AXE | 20 | 20 | 19 | 1 | 21 | 21 | 20 | 1 |
| BAR | 40 | 40 | 40 | 0 | 55 | 55 | 52 | 3 |
| BEATLES | 5 | 5 | 5 | 0 | 7 | 7 | 7 | 0 |
| BM | 81 | 81 | 80 | 1 | 87 | 87 | 87 | 0 |
| BOI-1 | 75 | 75 | 75 | 0 | 97 | 97 | 94 | 3 |
| BOI-2 | 9 | 9 | 9 | 0 | 12 | 12 | 12 | 0 |
| BREGAS | 18 | 18 | 18 | 0 | 18 | 18 | 18 | 0 |
| CARNA-DANCE | 26 | 26 | 26 | 0 | 28 | 28 | 28 | 0 |
| CARNA-FORRO | 6 | 6 | 6 | 0 | 6 | 6 | 6 | 0 |
| CARNA-ROCK | 9 | 9 | 9 | 0 | 10 | 10 | 10 | 0 |
| CARNA-SAMBA | 4 | 4 | 4 | 0 | 5 | 5 | 5 | 0 |
| CONVERSA | 11 | 11 | 11 | 0 | 14 | 14 | 13 | 1 |
| ESP | 8 | 8 | 8 | 0 | 8 | 8 | 8 | 0 |
| FORRO | 21 | 21 | 21 | 0 | 24 | 24 | 24 | 0 |
| FUNK | 4 | 4 | 4 | 0 | 4 | 4 | 4 | 0 |
| JGUARDA | 57 | 57 | 55 | 2 | 68 | 68 | 65 | 3 |
| LENTAS | 6 | 6 | 6 | 0 | 11 | 11 | 9 | 2 |
| MARCHN | 21 | 21 | 21 | 0 | 21 | 21 | 21 | 0 |
| MPB | 6 | 6 | 6 | 0 | 9 | 9 | 9 | 0 |
| POP | 54 | 54 | 54 | 0 | 64 | 64 | 61 | 3 |
| RAUL | 26 | 26 | 26 | 0 | 33 | 33 | 33 | 0 |
| RITALEE | 9 | 9 | 9 | 0 | 11 | 11 | 10 | 1 |
| SAMBA | 50 | 50 | 50 | 0 | 63 | 63 | 61 | 2 |
| SERESTA | 7 | 7 | 7 | 0 | 11 | 11 | 11 | 0 |
| SERT | 9 | 9 | 9 | 0 | 12 | 12 | 12 | 0 |
| **TOTAL** | **582** | **582** |  | **4** | **699** | **699** | **680** | **19** |

## Validation

- ZIP CRC and safe member paths validated before reading.
- CSV IDs and file names are stored as text; leading zeroes preserved.
- Setlists are discovered from all root-level directories containing `set.txt`.
- Repeated song IDs remain separate ordered rows; no `(setlist_id, song_id)` uniqueness constraint exists.
- `cifra.txt` is used only for regression comparison, never as an import source.
- Old `cifras/*.txt`, `cifra_.txt`, backup ZIPs/directories, `_RELATORIO_DUPLICADAS.md`, PHP/JavaScript and migration scripts are audit references only; they are not imported as songs or executed.
- Image assets under `_biblioteca/figs/` and non-empty `figs.txt` references were checked; both are absent/empty in this ZIP.
- Runtime starts from the embedded SQLite seed and does not access the legacy ZIP or require internet.

## Tests and device validation (2026-12-10)

- Automated suite: Vitest chord/transposition tests and Python full-ZIP/database integrity tests; see `docs/TEST_PLAN.md` for run results.
- Android emulator `emulator-5554`: installed and opened the APK; Home reported 377/25, BOI-1 opened with 75 ordered entries, and an imported song opened in the stage reader. Earlier broad FTS behavior was superseded by the title-only scope below.
- Stage view omitted the global navigation bar; the tone controls changed the displayed key and chord content. Dark system bars/safe insets were visually inspected.
- The source ZIP and app run offline; airplane-mode device verification is still pending.

## Title-only library search verification (2026-12-10)

- Search uses `songs.title_search`, derived from the original `biblioteca.csv` title column. The SQL does not query `songs_fts`, lyrics, chords, content or artist fields.
- Full-corpus integration tests confirm exact and prefix ranking, partial title lookup, accent/case/whitespace normalization, and that `abacate` (present in an actual lyric but absent from every title) yields no result.
- Installed APK captures: [Alegria title result](../search-title-alegria.png) and [lyric-only term yields no song](../search-title-no-lyrics.png). The latter shows the user-facing “Nenhuma música encontrada” message.
- `npm test`: 6 Vitest and 4 Python tests passed. Debug APK rebuilt and installed on `emulator-5554`; the runtime catalog remains unchanged.
- Query microbenchmarks on the development host (SQLite seed, 200 warm iterations): FTS `ALEGRIA` median 0.037 ms / p95 0.044 ms; open pages for 0131 median 0.013 ms / p95 0.014 ms; load BOI-1 order median 0.044 ms / p95 0.078 ms. These exclude Android bridge, UI and device I/O; target-device timings remain pending.

## Consolidated-content divergences

These are page-level comparisons after legacy delimiter/header normalization. The individual `_biblioteca` file remains canonical; consolidated text was not imported over it.

- `AXE`: `0013#p2`
- `BAR`: `0038#p2`
- `BAR`: `0039#p2`
- `BAR`: `0054#p2`
- `BOI-1`: `0169#p2`
- `BOI-1`: `0039#p2`
- `BOI-1`: `0184#p2`
- `CONVERSA`: `0220#p2`
- `JGUARDA`: `0038#p2`
- `JGUARDA`: `0220#p2`
- `JGUARDA`: `0038#p2`
- `LENTAS`: `0284#p2`
- `LENTAS`: `0285#p2`
- `POP`: `0039#p2`
- `POP`: `0323#p2`
- `POP`: `0324#p2`
- `RITALEE`: `0347#p2`
- `SAMBA`: `0389#p2`
- `SAMBA`: `0393#p2`

## Repeated IDs preserved

- `AXE` repeats `0003`.
- `BM` repeats `0073`.
- `JGUARDA` repeats `0038`.
- `JGUARDA` repeats `0252`.

## Package notes

- Tonal.js 6.19.1 is pinned and reports MIT in its installed package metadata; tree-shaken web bundle is approximately 245.35 kB (77.44 kB gzip).
- The populated SQLite seed is embedded in the APK; no network, API keys or remote data service are used.
- `npm audit` reports one high-severity transitive `tar@7.5.24` finding under the development-only `@capacitor/cli` toolchain. It is not part of the APK runtime; a safe range-compatible update was not established in this build, so it remains a toolchain follow-up.

## Limitations

- The archive contains no image files and all 25 `figs.txt` maps are empty.
- `tons.txt` is absent; only explicitly present `Tom:` values are imported. Other songs start at zero semitones and receive no invented key.
- Legacy functions outside the inspected migration, catalog, setlist, rendering, and transposition sources remain subject to the parity matrix.

## Stage presentation and layout verification (2026-12-10)

- Source renderer review: `legacy/nc2/monta.php` emits the content in `<pre>` to retain whitespace and line alignment; page delimiters and page numbering are retained by the SQLite import. The app keeps the individual page as preformatted text and transposes it without rearranging sections.
- Presentation entry points: Palco list and setlist detail call the same offline preload flow. Native SQLite loads all distinct song IDs for the setlist in one batch; setlist item positions remain in original order, including repeats. The reader starts at the selected song's page 1, shows position/page counters, advances within pages and then to the next song, and returns with the back arrow.
- Runtime behavior: the reader uses monospace text, `white-space: pre`, hidden overflow, no global menu, and a font fit computed from the longest transposed line and line count. A page requiring less than 9 CSS px shows a visible warning instead of adding scroll. ADM receives a compact header/footer adjustment. Native `KEEP_SCREEN_ON` is set while playback is open and cleared on exit.
- Corpus coverage: automated tests passed for all 25 repertories, 582 ordered references, nonempty page resolution, duplicate positions, and real one-, two-, and three-page examples. Full counts remain 377 songs and 462 nonempty pages.
- Emulator evidence on `emulator-5554`: BOI-1 started at `1/75 · 1/1`; Next displayed AINDA E CEDO at `2/75 · 1/2`, next page displayed `2/75 · 2/2`, and next song displayed at `3/75 · 1/1`. SERT reached EVIDENCIAS at `7/9 · 1/3`. `dumpsys window` showed `KEEP_SCREEN_ON` during playback. See `stage-final-select.png`, `stage-final-first.png`, `stage-final-second.png`, `stage-final-page2-fit.png`, `stage-final-third-song.png` and `stage-final-3pages.png`.
- Landscape viewport check: using `adb shell wm size 2400x1080`, the EVIDENCIAS 3-page view was replaced by the explicit incompatibility notice because available height forced 5.1 CSS px; no partial lyric page or scroll was shown. `stage-final-landscape.png` records this constraint. A 2560x1600 tablet-sized viewport displayed the same page completely (`stage-final-tablet-viewport.png`). Both simulated display sizes were restored to `1080x2400` after each check; this is not physical tablet validation.
- Build and test: `npm test` passed 6 Vitest tests and 5 Python migration/integrity tests; `npm.cmd run android:debug` succeeded; the resulting debug APK was installed and exercised on the emulator. APK path: `android/app/build/outputs/apk/debug/app-debug.apk`.
- Performance metrics: no startup/search/navigation latency benchmarks were collected in this run. No physical tablet or low-memory Android device was available; those remain homologation work, along with physical orientation, accessibility/font scaling and multi-device features.
