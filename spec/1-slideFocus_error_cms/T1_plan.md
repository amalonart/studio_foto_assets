---
name: T1 fix slideFocus.ts CMS "could not be read"
spec: 1-slideFocus_error_cms
task: T1
status: implemented
branch: bug/spec-1-slidefocus-cms-cache
base: 5cabbf1
---
## Steps
1. Confirm root cause (user, browser): DevTools IndexedDB `file-cache` → `assets/slideFocus.ts` has no `text`. If it has text, stop and revisit spec (H2/H3).
2. Read `scripts/apply_names.py` slideFocus handling; pick a comment change it ignores.
3. Edit `assets/slideFocus.ts`: comment only (add line: edited in CMS Ustawienia / via name.md). Entries untouched.
4. README: add CMS cache note ("could not be read" → clear /admin site data or change the file).
5. Commit; after merge to main, user verifies in CMS.

## Tests
- test_AC1_cms_opens_slidefocus (manual): before = error from input.md (already observed); after push to main, same browser, no cache clear → editor opens.
- test_AC2_entries_unchanged (script): compare non-comment lines of `git show 5cabbf1:assets/slideFocus.ts` vs working file → identical; fails before the fix only in the sense that the sha is the same (`git hash-object` must differ from 5cabbf1's blob).
- test_AC3_alttext_still_opens (manual): CMS → altText.ts opens.
- test_AC4_readme_note (script): `grep -q "could not be read" README.md` → fails before, passes after.
- test_AC5_apply_names_slidefocus (script): temp copy of assets, start/name.md with a 4th column row → run `python3 scripts/apply_names.py <tmp>` → new entry is present and the comment is intact.

## Files
- assets/slideFocus.ts
- README.md

## Outcome
- Step 1 confirmed by user (2026-12-02): IndexedDB `file-cache` → `assets/slideFocus.ts` had `meta` and no `text`. Root cause confirmed.
- Delivered: comment line added to `assets/slideFocus.ts` (blob sha 207e8e5 → 1320b70, entries unchanged); README §7 note on "could not be read"; tests in `tests/test_spec_1_slidefocus.py`.
- Deviations: added `.gitignore` (`__pycache__/`) after a .pyc was committed by mistake (review finding, user-approved); AC5 test also checks existing entries survive.
- Verified: `python3 -m unittest discover -s tests -v` → 3 tests OK (AC2, AC4 failed before fix as expected; AC5 is a keep-working guard, passed before and after); `tsc --strict --noEmit` on slideFocus.ts → OK; fresh-context review: no correctness bugs.
- Not verified: AC1, AC3 (manual CMS checks; possible only after merge to remote main). MAIN = cached origin/main 5cabbf1, `git fetch` had no access, remote may be ahead.
- Follow-ups: `scripts/__pycache__/apply_names.cpython-311.pyc` is tracked on main (pre-existing, out of scope); optional upstream Sveltia report (cache record of an asset reused after the file becomes an entry); no spec/app_description.md impact.
