---
spec-id: 1-slideFocus_error_cms
type: bug
status: done
branch: bug/spec-1-slidefocus-cms-cache
related-spec: none
---
## Observed vs expected
- Observed: Sveltia CMS (FE `/admin/`, `@sveltia/cms` 5.1.0 from unpkg) → Ustawienia → "Kadrowanie slajdów (slideFocus.ts)" → console `Error: assets/slideFocus.ts could not be read.`; editor unusable.
- Expected: raw text editor opens with the current slideFocus.ts content, same as "Teksty alternatywne (altText.ts)" (which works, per user).

## Reproduction
- Steps: log into /admin/ in the browser used before the Ustawienia collection was added (FE commit c194357) → Ustawienia → slideFocus.ts.
- Not reproduced locally (needs a browser session, a GitHub PAT and the existing IndexedDB cache). Evidence = input.md stack trace + static reading of the sveltia-cms.js 5.1.0 bundle (below).
- Config: `studio-foto-fe/public/admin/config.yml`, collection `settings`, `format: raw`, files `assets/altText.ts`, `assets/slideFocus.ts`, `media_folder: assets`.

## Root cause
Confidence: high on the mechanism (code read), medium-high on the trigger (fits "altText OK, slideFocus fails"; not observed in IndexedDB yet).
1. Throw: `Y9e` (entry parse) → `if (e.text === void 0) throw Error(\`${r} could not be read.\`)`.
2. Content fetch (GitHub backend): `fOe` requests `Blob { text }` only for non-`asset` files; assets get no text.
3. Cache restore: `aOe` → `JDe` copies the cached record (text, meta) onto any file whose cached sha equals the repo sha; files with `meta` are not refetched (`l = c.filter(... !e.meta ...)` only covers files without meta).
4. Before FE c194357, `assets/slideFocus.ts` was only an asset under `media_folder: assets` → cached with meta and no text (`ZDe`/`bR` save assets too).
5. After the collection was added, slideFocus.ts became an entry, but its sha has not changed since (local history: only `cae15c6 assets added`) → stale record reused → `text` undefined → throw.
- [ASSUMPTION] altText.ts works because its sha changed after the collection was added (CI `apply_names.py` / CMS commits on remote main), which forced a fresh fetch. Not verified: fetch failed.
- Ranked alternatives (less likely): H2 GitHub returns `text: null` for the blob as binary (.ts = video/mp2t). Against: `null !== undefined` would not hit this throw, and altText.ts (also .ts) works. H3 the file is missing on remote main. Against: it exists in origin/main; a missing file would not get a cache/entry record.
- Quick confirm: DevTools → Application → IndexedDB → Sveltia DB for `amalonart/studio_foto_assets` → `file-cache` → key `assets/slideFocus.ts` has `meta` and no `text`. Clearing site data for /admin then reloading should make the editor open.

## Fix approach
- Change bytes of `assets/slideFocus.ts`, comment only (e.g. add a doc comment line that the file is edited in CMS Ustawienia). The map entries stay identical. The new sha makes every browser fetch the text again.
- README (this repo): short note: if the CMS shows "<file> could not be read", clear site data for the /admin page (Sveltia cache), or commit any change to that file.
- Out of scope: altText.ts, CMS config (FE repo), an upstream Sveltia report (optional, user's choice).

## Acceptance criteria
- AC1: After the fix commit is on remote `main`, opening Ustawienia → "Kadrowanie slajdów (slideFocus.ts)" in Sveltia CMS, in the same browser that showed the error and without clearing its site data, shows the raw editor with the file content and logs no "could not be read" error.
- AC2: The key/value entries of `slideFocus.ts` (start file name → object-position) are byte-identical before and after the fix; only comment lines differ, and the file still has `export default slideFocus`.
- AC3: After the fix, Ustawienia → "Teksty alternatywne (altText.ts)" still opens in the CMS without errors.
- AC4: README contains a note telling the user to clear the /admin site data (or change the file) when Sveltia shows "<file> could not be read".
- AC5: `scripts/apply_names.py` still updates slideFocus.ts correctly after the comment change: a test `name.md` start row adds the slideFocus entry and leaves the comment intact.

## Affected data / risks
- No data lost; the file content on GitHub was correct the whole time.
- Risk: apply_names.py edits slideFocus.ts by text, so a changed comment must not break its parsing (AC5).
- Risk: the same stale cache can hit any file that later moves from asset to entry. Covered only by the README note.

## Changelog
- 2026-12-02: created (bug, approved).
- 2026-12-02: T1 implemented; status done.
