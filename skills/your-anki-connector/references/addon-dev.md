# Writing, debugging, packaging and testing an Anki add-on

Read this before you write an add-on for the user. Add-ons are arbitrary Python running inside Anki with full access to
the collection, so a bug can corrupt or lose the user's cards. **Never first-run new code on the user's real profile.**

## 1. Test in a throw-away Anki, never the real one

- Separate base folder: `anki -b /tmp/anki-test -p test` (own profiles, own `addons21/`, own media). Nothing of the
  user's is touched. Copy or symlink only the add-on under test into `/tmp/anki-test/addons21/`.
- Two Anki instances both want port 8766 if Your Anki Connector is installed; the test base folder has no add-ons, so
  it does not start one. Leave it that way.
- Fill the test collection with a few made-up notes (File → Import a small `.apkg`, or add by hand). Never copy the
  user's `collection.anki2`.
- Safe mode: `anki --safemode` (or hold Shift while starting) disables all add-ons — use it to tell "my add-on broke
  Anki" from "something else did".
- Debug logging: `ANKIDEV=1 anki -b ...` ; run Anki from a terminal so `print()` and tracebacks reach stderr.
  In Anki, Ctrl+Shift+; opens the debug console (run code against `mw`), Tools → Add-ons → View Files opens the folder.
- Only after the add-on passes the checks below on the test base folder, ask the user before installing it for real,
  and make a backup first (`ankivnBackup`).

## 2. Rules that prevent the usual bugs

1. **`mw.col` can be `None`** (no profile open, profile closing, sync on close). Every hook handler must start with
   `if mw.col is None: return`. This exact mistake crashed a popular add-on's `sync_will_start` hook and made the
   profile switch fail.
2. **Never touch the collection from a background thread.** Use `QueryOp` / `CollectionOp` (`aqt.operations`) for
   anything slow; keep the main thread free (no network, no big loops) or Anki freezes.
3. **Do not do work at import time** that needs `mw.col`, the profile or the network. Register hooks at import, work
   when the hook fires (`gui_hooks.profile_did_open`, `main_window_did_init`).
4. **Wrap hook bodies in `try/except` and log**; an exception inside a hook reaches every other add-on using it.
5. **Prefer hooks (`aqt.gui_hooks`, `anki.hooks`) over monkey-patching.** If you must wrap a function, call the original
   and keep its signature.
6. **Schema changes** (add/remove fields or templates, change note type) force a full AnkiWeb sync: warn the user.
7. **Settings**: `config.json` defaults + `config.md` help; read with `mw.addonManager.getConfig(__name__)`. Files the add-on
   writes go in `user_files/` (kept on upgrade); everything else in the folder is replaced on update.
8. **Compatibility**: Qt 6 / PyQt6 only on current Anki; import from `aqt.qt`; no hard-coded paths; use
   `os.path`, never assume Windows or Linux.
9. **Strings from notes or decks are data**: never `eval`, shell out with them, or put them into HTML unescaped.

## 3. Checks to pass before calling it done

- `python -m py_compile` on every file; `python -m mypy` if installed (Anki ships type stubs).
- Start the test Anki: no error dialog, add-on shows in Tools → Add-ons. Open and close a profile, switch profile,
  run a sync (offline is fine: it must not crash), and quit — the lifecycle paths where `mw.col` is `None`.
- Exercise each feature once with the test collection, then Tools → Check Database: no new problems.
- Pure logic goes in functions that do not import `aqt`, so they can be unit-tested with plain `pytest` (the `anki`
  package from PyPI gives a real `Collection` for tests without the GUI).
- Run it twice: second start catches state left behind by the first (config, `user_files`).

## 4. Packaging a `.ankiaddon`

- It is a zip of the folder's **contents** (`__init__.py` at the zip root, not inside a subfolder).
  Exclude `__pycache__/`, `.git`, `meta.json`, tests.
- `manifest.json` at the root: `{"package": "my_addon", "name": "My Add-on"}` (`package` = folder name, no path parts;
  optional `min_point_version`, `max_point_version`, `homepage`). Without it a manual install fails.
- Build: `cd my_addon && zip -r ../my_addon.ankiaddon . -x '__pycache__/*' -x 'meta.json'`
  then install on the **test** base folder via Tools → Add-ons → Install from file, and repeat section 3.
- For AnkiWeb the user uploads the file themselves (agents never log in to stores).
- Version it in `manifest.json` `mod`/your own changelog; keep it small and readable — users read add-on code.

## 5. Handing it to the user

Report: what it does, which hooks it uses, which files it writes, that it was tested on a throw-away base folder
(commands you ran, what you saw), and what you did **not** test. Then ask before `ankivnInstallAddon` (it restarts Anki).
