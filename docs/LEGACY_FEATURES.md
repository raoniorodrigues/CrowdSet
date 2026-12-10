# Legacy parity matrix

Source audited read-only from `legacy/nc2.zip` (SHA-256 in [MIGRATION_REPORT.md](MIGRATION_REPORT.md)). Legacy PHP and JavaScript are references; they are not executed by the APK.

| Feature | Legacy evidence | New app evidence | Status / limits |
|---|---|---|---|
| Catalog IDs and titles | `nc2/biblioteca.csv` | `songs.id` / `legacy_id`, native search/list and report | **Implemented**; IDs preserved as strings, including leading zeroes. |
| Individual lyrics/chords/pages | `nc2/_biblioteca/<filename>`; header/page handling in `nc2/monta.php` | `songs.original_content`, `song_pages`, AST parser and stage reader | **Imported and readable**; all 462 nonempty pages preserved. Corpus-wide visual/parser parity still needs manual review. |
| Setlists and order | `nc2/<directory>/set.txt` | `setlists`, `setlist_items`, SQLite order, list/detail/stage | **Implemented for read/play**; 25 repertories and 582 positions, including repeats. CRUD is pending. |
| Consolidated content | `nc2/<directory>/cifra.txt` | Importer compares page sequence; `docs/MIGRATION_REPORT.md` lists mismatches | **Audit only**; individual files remain canonical. 19 page-level differences need review. |
| Transposition and explicit key | `nc2/transpor_core.js`, `nc2/tom.php`; no `tons.txt` in ZIP | `src/domain/music/transposer.ts`, Tonal.js, stage in-memory shifts; SQLite schema v3 song default / setlist override | **Temporary presentation shifts implemented; persistent defaults require local ADM PIN and native capability.** Original key is retained. Sync leader-only authority awaits session implementation. |
| Images / page figures | `nc2/_biblioteca/figs/`, `figs.txt` | `attachments` schema and importer | **No image source files or filled references in supplied ZIP**; render/lazy loading remains pending. |
| Home and search | `biblioteca.csv` original titles; product-approved `references/design/prototipo.html` and `screens/01-home.png`; `nc2/busca_cifras.php` | `src/App.tsx`, native SQLite title lookup + normalized keys, full-corpus regression tests, installed APK captures | **Search implemented and regression-verified**: title only, partial and case/accent/space-insensitive, exact title ranked first, then title prefix and other partial matches. Lyrics, chords, FTS contents and artist fields are not searched. Clearing restores the library; no-match message is explicit. Legacy PHP scans consolidated repertory files and returns up to three repertory hits; the new app uses the 377 original catalog titles. |
| Individual stage view | `nc2/monta.php`, `transpor_core.js`; visual reference screenshots | Compact reader, pages, back, key controls, previous/next; no global nav | **Implemented for read/navigation**; layout needs tablet/orientation/accessibility validation. |
| Session leader/follower | `nc2/on.html`, `off.html`, `esc.html` are examined only as legacy references | No session transport or authority state in app | **Pending**; no Nearby or Bluetooth parity claimed. Shared tone authority remains leader-only by requirement. |
| ADM, imports, management | `nc2/adm/index.php` and scripts in archive | ADM currently declares pending state | **Pending**; no CRUD, smart import, file import, upload or revision workflow. |
| Backup/restore | No new implementation | No UI/service | **Pending**; needs reviewed transactional restore. |
| Pedal and admin Bluetooth transfer | No validated implementation | No HID/transfer service | **Blocked on physical-device proof and implementation.** |

The archive contained no nonempty `figs.txt` maps or tone override file; those absences are source facts, not migration failures. Counts and per-repertory divergence evidence are maintained in the migration report. Mockups do not count as functional parity.
