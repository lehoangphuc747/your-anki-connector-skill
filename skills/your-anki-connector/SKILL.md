---
name: your-anki-connector
description: Talk to the user's running Anki through the "Your Anki Connector" add-on (an AnkiConnect fork on 127.0.0.1:8766) — read decks, counts, statistics, notes and review history, edit many notes/tags in one undo step, back up the collection, study cards with Anki's own scheduler, change per-deck limits and deck options, sync, install and manage Anki add-ons (incl. ones the agent develops). Use when an agent needs data from or actions in the user's Anki collection and this add-on is installed.
---

# Your Anki Connector

## Rule 0 — project hygiene (do this first, every session, before any Anki work)

1. **AGENTS.md.** In the project root, read `AGENTS.md`; if it does not exist, create it (what the project is, how to
   run/test it, rules, current status). Its first rule must be: *"Keep this file updated as the project grows; move
   change details that agents don't need every session into `docs/` (e.g. `docs/history.md`, `docs/traps.md`) so
   this file stays short."* After every meaningful change, update `AGENTS.md` (replace stale lines, don't append a log)
   and put the details in `docs/`.
2. **Git, commit often.** Check `git --version`; if missing, install it (Windows: `winget install --id Git.Git -e`;
   macOS: `xcode-select --install` or `brew install git`; Debian/Ubuntu: `sudo apt install git`; Fedora:
   `sudo dnf install git`; Arch: `sudo pacman -S git`). No repo yet → `git init`. Commit locally after **every**
   change, however small, adding only the files you changed. Do not push unless the user asks.
3. **Python.** Check `python3 --version` (Windows: `py --version` / `python --version`); needed for the MCP server
   and scripts. If missing, install it the same way (Windows: `winget install --id Python.Python.3.12 -e`;
   macOS: `brew install python`; Debian/Ubuntu: `sudo apt install python3`; Fedora: `sudo dnf install python3`;
   Arch: `sudo pacman -S python`). Installing software changes the machine: tell the user the command and get a
   yes first.

4. **Assess and tidy the project folder** (the folder the user opened). At the start of a session run
   `python3 scripts/project_audit.py <project>` — it only reads, and writes `.project-plan.json`. Tell the user in a
   few lines what it found (AGENTS.md / git / .gitignore missing, loose files, big files, duplicate files, junk).
   It proposes this layout for a study project (a code project keeps its own structure; only junk is proposed):

       material/   sources (pdf, slides, docs)     material/audio-video/  recordings
       cards/      inventory.md, plan.md, cards*.json, review pages, csv
       media/      images and audio for cards      exports/  .apkg / .colpkg
       docs/       notes                           .trash/   junk (never deleted)

   **Moving files needs the user's yes:** show the proposed moves, let them edit the plan or list files under
   `"keep"`, then `--apply .project-plan.json` (uses `git mv` for tracked files), commit
   (`chore: tidy project folder`), and mention `--undo`. Nothing is ever deleted; duplicates are only reported.
   Keep new work in this layout from then on (card files in `cards/`, exports in `exports/`), and record the
   layout in AGENTS.md. Add `.trash/`, `.project-plan.json`, `.project-moves.json` and big exports to `.gitignore`.

**Full reference:** `references/actions.md` lists all 104 `ankivn*` actions with every parameter, default and return
shape. Read it before calling an action you have not used yet, instead of guessing parameters.

**Not stock AnkiConnect.** This is the fork "Your Anki Connector" (port 8766, add-on `your_anki_connector`). Do not use
AnkiConnect habits from memory: prefer the `ankivn*` actions below (batch + one undo step, slim reads, `dryRun`);
the stock actions it still accepts are only a fallback for reads.

An AnkiConnect fork. Every AnkiConnect v6 action still works, plus the `ankivn*` actions below.
It is the backend of the browser extension "Your Anki on Chrome", but any program can call it.

## Setup (once, done by the user)

1. Anki desktop → **Tools › Add-ons › Get Add-ons…** → code **`345934930`** → restart Anki
   (page: https://ankiweb.net/shared/info/345934930).
   Offline / newest build: the skill repo ships `addon/your-anki-connector.ankiaddon` → **Tools › Add-ons ›
   Install from file…**, restart Anki. Use one or the other, never both (they fight over port 8766).
2. Optional: register the MCP server (last section) so the actions show up as tools.

If `127.0.0.1:8766` refuses the connection, Anki is closed or the add-on is missing: tell the user the two steps
above. Stock AnkiConnect (port 8765) has none of the `ankivn*` actions.

## Connecting

- `POST http://127.0.0.1:8766` (port = `webBindPort` in the add-on config), JSON body
  `{"action": "<name>", "version": 6, "params": {...}}` → `{"result": …, "error": null|"…"}`.
  Shell: `curl -s 127.0.0.1:8766 -d '{"action":"ankivnStudyInfo","version":6}'`; PowerShell:
  `Invoke-RestMethod http://127.0.0.1:8766 -Method Post -Body '{"action":"ankivnStudyInfo","version":6}'`.
- If `apiKey` is set in the config, add `"key": "<apiKey>"` to the body.
- Anki desktop must be running **with a profile open**. Check first:
  `{"action": "ankivnStudyInfo", "version": 6}` → capability flags (`fastReview`, `fsrsAssistant`, `agentTools`, …)
  and `profileOpen: 1`. An error with `"code": "noCollection"` means Anki is on the profile picker: wait and retry.
- Installed from AnkiWeb the folder is `addons21/345934930/`; installed by hand it is `addons21/your_anki_connector/`.
  Never run both (they fight over the port).
- `{"action": "ankivnActions", "version": 6}` lists every `ankivn*` action with its parameters,
  what it returns, and `writes: true|false` — read that list instead of guessing.

## Errors

Every failed call keeps the human `error` text and adds two machine-readable fields:

| Field | Meaning |
|---|---|
| `code` | `noCollection` (Anki has no profile open — **retry**), `busy` (collection locked / syncing — **retry**), `badParams` (wrong type or value — fix the call), `notFound` (unknown id, deck or name), `unknown` |
| `retryable` | `true` for `noCollection` and `busy`, `false` otherwise |

## Rules (read before writing anything)

1. **Ask the user before any action that writes** (marked ✎ below), and say what will change.
   Prefer the matching preview/read action first and show its numbers.
2. **Never send empty or made-up probe requests** to see what an action does. A malformed request to the page
   RPCs once made Anki drop its collection. Read this file or the source (`__init__.py`, comments `# ankivn:`) instead.
3. `sync` / `ankivnSync` sync **for real** with AnkiWeb. Use `version` or `ankivnStudyInfo` to check the add-on is alive.
4. The add-on keeps **one** "current study card". Do not call `ankivnNextCard` while the user is studying (in the
   extension or on another device through sync) — their next answer then fails with `stale card`.
5. Scheduling is always Anki's. Never compute intervals yourself or write `due`/`ivl` with raw SQL.
6. Undo: most writes create one undo step; `ankivnUndo` reverts the last one (returns its name).

## Safe order for a bulk change

1. `ankivnBackup()` — ✎ creates a `.colpkg` in the profile's `backups` folder. **Do this before any large bulk write.**
2. Read first: `ankivnNotesSlim` / `ankivnRenderCards` / `ankivnRevlog`, and `dryRun: true` — every batch write below takes it (changed then means *would change*). Send a top-level `idempotencyKey` (any string) with a write: a retry with the same key returns the first result (`replayed: true`) instead of writing twice; the same key with different params is `badParams`. Keys are remembered for the last 500 writes, in memory only.
3. Ask the user, then write (one call, one undo step).
4. `ankivnUndoStatus()` → if the result is wrong, `ankivnUndo()`.
   Note/template writes of 0.71 (`ankivnFillField`, `ankivnSplitNote`, `ankivnMergeDuplicates`,
   `ankivnUpdateTemplates`) also save a JSON restore point first: `ankivnSnapshots()` lists them,
   `ankivnRestoreSnapshot(id)` puts them back (works even where Anki has no undo, e.g. templates).
5. Check `missing` in the reply: ids that were not in the collection and were skipped.

## Actions

Read only (safe):

| Action | Returns |
|---|---|
| `ankivnActions()` | every action with `summary`, `params`, `returns`, `writes` |
| `ankivnStudyInfo()` | capability flags, `profileOpen`, `rolloverHour`, `unsynced`, media URL |
| `ankivnDeckList()` | every deck with `n` new / `l` learning / `r` review counts (one request) |
| `ankivnCounts(decks)` | counts for the given deck names |
| `ankivnStats(deck=null)` | summary statistics, `revDays` (per-day reviews), `today` (Anki day, rollover aware) |
| `ankivnStatsMore(deck=null)` | 31-day forecast, 30-day true retention, study hours, top-20 leeches |
| `ankivnExtendStatus(deck)` | how many extra new/review cards were added today |
| `ankivnDeckLimits(deck)` | per-deck daily limits (this deck / today only) and the preset's |
| `ankivnDeckOptionsSimple(deck)` | the deck's preset and its 11 everyday settings |
| `ankivnFsrsStatus()` | FSRS on/off, per-preset retention, true retention, Hard misuse rates |
| `ankivnFsrsWorkload(presetId)` | review cost per desired retention (slow: ~1–2 s) |
| `ankivnFsrsSteps(presetId)` | learning steps suggested from the user's own history |
| `ankivnCardMemory(cardId)` | FSRS stability, difficulty, retrievability of one card |
| `ankivnFsrsPostponePreview(deck)` / `ankivnFsrsAdvancePreview(deck)` | cards eligible + how many are "safe" |
| `ankivnFsrsBreakPreview(deck, breakDays, spreadDays)` | per-day load before/after a planned break |
| `ankivnFsrsFlattenPreview(deck, maxPerDay, days=30)` | per-day review load (next `days` days) before/after Flatten at `maxPerDay`; `days` is only the chart width |
| `ankivnFsrsReschedulePreview(deck)` | how many review cards Reschedule would move + per-day load before/after (**slow**: ~1 min on 60k cards) |
| `ankivnFsrsDispersePreview(deck)` | how many sibling cards Disperse would move (**slow**: ~40 s on 60k cards) |
| `ankivnNotesSlim(query, noteIds, fields, offset, limit, maxChars)` | compact notes for an LLM: plain-text fields, no HTML; `[sound:…]` → `[âm thanh]`, `<img>` → `[ảnh: tên]`, text cut at `maxChars`; `limit` ≤ 500 (`total` counts all matches); `cursor=0` then each `nextCursor` pages by note id |
| `ankivnRenderCards(cardIds, format='text'\|'html')` | question/answer exactly as Anki renders them |
| `ankivnRevlog(cardIds, noteIds, deck, sinceDays, limit)` | review history, newest first: `time`, `cardId`, `ease`, `type` (`learn`/`review`/`relearn`/`cram`/`reschedule`), `interval` (days; negative = seconds), `ms` |
| `ankivnUndoStatus()` | names of the undo and redo steps available now |
| `ankivnWaitChanges(since, timeout=25)` | long-poll: returns when the collection changes |
| `ankivnSyncStatus()` | whether a sync is running |

Write ✎ (ask first):

| Action | Does |
|---|---|
| `ankivnBackup()` | create a `.colpkg` backup now, return its path |
| `ankivnAddNotes(notes)` | add many notes as **one** undo step; text that already exists is skipped (`unchanged`) and errors come back per note (`[{index, id, error}]`) |
| `ankivnUpdateNotes(notes=[{id, fields, tags}])` | change fields and/or replace the whole tag list, one undo step; an unknown field is an error for that note only |
| `ankivnAddTags(noteIds, tags)` / `ankivnRemoveTags(noteIds, tags)` | bulk tags, one undo step |
| `ankivnRenameTag(old, new)` | rename a tag and its `old::*` subtree |
| `ankivnReplaceInField(noteIds, field, find, replace, regex, matchCase, dryRun)` | replace inside **one** field, returns up to 3 before/after examples; `dryRun: true` writes nothing |
| `ankivnSetFlag(cardIds, flag)` | coloured flag 0–7 (0 = none) |
| `ankivnSuspend(cardIds, suspend=true, dryRun)` | suspend or unsuspend cards |
| `ankivnCardsSlim(query, sort, descending, cursor, limit)` | cards with state, `dueInDays`, interval, ease, reps, lapses, flag; `sort` = due/interval/lapses/reps/ease/added/modified; page with `nextCursor` (keyset, stable when cards change) |
| `ankivnFindDuplicates(field, query, limit)` | notes sharing the same text in `field`, grouped |
| `ankivnEmptyCards(dryRun=true, keepNotes=true)` | list (default) or delete cards whose template renders empty; a note never loses its last card with `keepNotes` |
| `ankivnCreateFilteredDeck(name, search, limit, order, reschedule)` / `ankivnFilteredDeck(deck, action)` | create and fill a filtered deck (`order` = Anki's name, e.g. `RANDOM`, `DUE`, `LAPSES`); rebuild or empty one |
| `ankivnSetDue(cardIds, days, dryRun)` | due in `"0"`, `"3"`, `"3-7"`; `"3!"` also resets the interval |
| `ankivnForgetCards(cardIds, restorePosition, resetCounts, dryRun)` | back to new cards |
| `ankivnRepositionCards(cardIds, start, step, randomize, shift, dryRun)` | move new cards in the new queue |
| `ankivnMoveCards(cardIds, deck, dryRun)` | move cards to another deck (not a filtered one) |
| `ankivnBury(cardIds, bury, dryRun)` | bury / unbury cards (one undo step) |
| `ankivnDeleteNotes(noteIds, dryRun=true, confirmCount)` | delete notes + cards, undoable; preview by default, to delete pass `dryRun=false` and `confirmCount` = the preview count |
| `ankivnCheckMedia()` | Anki's Check Media: unused and missing files (may rename bad names) |
| `ankivnTrashMedia(fileNames, dryRun)` / `ankivnRestoreMediaTrash()` | move media to Anki's trash / bring it all back |
| `ankivnNotetypeInfo(notetype)` | fields, templates, CSS, note count of a note type |
| `ankivnAddField(notetype, field, dryRun, allowFullSync)` | add a field; schema change, next AnkiWeb sync is a full upload, so ask the user and pass `allowFullSync=true` |
| `ankivnRenameField(notetype, field, newName, dryRun)` | rename a field (templates follow, no full sync) |
| `ankivnRenameNotetype(notetype, newName, dryRun)` | rename a note type (no full sync) |
| `ankivnChangeNotetype(noteIds, notetype, dryRun, allowFullSync)` | switch notes of one note type to another, fields mapped by name; same full-sync rule |
| `ankivnExport(fileName, kind, deck/noteIds)` | write `.apkg` or notes CSV into `<profile>/ankivn_exports/` only |
| `ankivnImportPackage(fileName)` | import an `.apkg` from that folder; makes a backup first, **not undoable** |
| `ankivnCheckDatabase()` | Anki's Check Database |
| `ankivnQueryStats(query)` | counts by state, lapses, average interval, 5 hardest cards for a search |
| `ankivnNextCard(deck)` / `ankivnAnswerCard(cardId, ease)` | study through Anki's scheduler (ease 1–4); records reviews |
| `ankivnExtendLimits(deck, new, rev)` | today-only extra cards for one deck (negative = take back) |
| `ankivnSetDeckLimits(deck, newLimit, reviewLimit, scope)` | per-deck daily limit, `scope` `deck` / `today` / `preset` |
| `ankivnSaveDeckOptionsSimple(deck, fields, mode)` | edit the preset (`edit`), give the deck its own (`clone`), or `{"assign": id}` — shared presets affect every deck using them |
| `ankivnFsrsOptimizeAll()` | Anki's "Optimize all presets" |
| `ankivnFsrsPostpone(deck, count)` / `ankivnFsrsAdvance(deck, count)` | move review due dates later / earlier |
| `ankivnFsrsBreak(deck, breakDays, spreadDays)` | spread the reviews of a break over the days after |
| `ankivnFsrsReschedule(deck)` | FSRS Helper's Reschedule: re-time review cards from memory state + the preset's desired retention |
| `ankivnFsrsDisperse(deck)` | FSRS Helper's Disperse siblings: spread sibling cards apart inside their fuzz range |
| `ankivnFsrsFlatten(deck, maxPerDay)` | FSRS Helper's Flatten: no day above `maxPerDay` reviews; overdue and the most stable excess cards move to the first days with room |
| `ankivnRenameDeck(deck, newName)` / `ankivnReparentDecks(decks, parent)` | rename / move decks |
| `ankivnSetRollover(hours)` | "next day starts at" (0–23) |
| `ankivnPreferences()` | all Anki Preferences (collection + profile + global) as flat keys, plus enum choices |
| `ankivnSetPreferences(fields)` | change Preferences by key; validated first, `restartNeeded` lists keys that apply after an Anki restart |
| `ankivnRemoveNotetype(name, force)` | delete one note type (schema change → next sync is a full sync) |
| `ankivnUndo()` | undo the last Anki operation |
| `ankivnSync()` | sync with AnkiWeb (real) |
| `ankivnRestart()` | restart Anki (no sync on the way) |
| `ankivnListAddons()` / `ankivnInstallAddon` / `ankivnRemoveAddon` / `ankivnSetAddonEnabled` | manage add-ons (AnkiWeb id, .ankiaddon, local folder or live symlink); each write restarts Anki by itself (`restart=false` to batch), so ask the user first |


## Agent toolbox (add-on ≥ 0.71)

| Need | Action |
|---|---|
| a note type from the bundled templates, or a copy | ✎ `ankivnCreateNotetype(newName, fromTemplate='vocab-2026'\|'cloze'\|'cloze-typing'\|'mcq-abcd')` / `fromNotetype` |
| change templates/CSS safely | ✎ `ankivnUpdateTemplates(notetype, {name: {front, back}}, css)` (snapshot first) |
| rename a note type | ✎ `ankivnRenameNotetype(notetype, newName)` |
| check card quality | `ankivnLintNotes(query)` — run it on your own drafts after adding, and on old decks |
| images / audio | ✎ `ankivnStoreMedia(fileName, url\|data)` → `<img>` / `[sound:]`; ✎ `ankivnTts(text, lang)` offline voice |
| import a table | ✎ `ankivnImportCsv(notetype, deck, mapping, text\|fileName, source=url)` |
| fix notes in bulk | ✎ `ankivnFillField`, ✎ `ankivnSplitNote`, ✎ `ankivnMergeDuplicates` (after `ankivnFindDuplicates`) |
| what to review | `ankivnWeakTopics(deck, by='deck'\|'tag', level)`, `ankivnConfusions(deck)` |
| progress | `ankivnStudyReport('week'\|'month')`, `ankivnTimeToFinish(deck, examDate)`, `ankivnExamPlan(deck, examDate)` |

**From PDFs and web pages:** read the source yourself (your own file/web tools), make notes from it, and put the URL
or file name in the `Link` field (or `source=` of `ankivnImportCsv`) so every card can be traced back.
**Confused pairs** from `ankivnConfusions` → add a contrast card ("A vs B: …") or use a pairing note type.

**Audio must match the text (never new text + old audio).** Whenever you edit a field that has spoken audio (or add
audio to notes that may already have some), check every touched note and refresh stale audio:
1. Spoken text = the source field's plain text (read with `ankivnNotesSlim`), trimmed; same `lang` as before.
2. Let `ankivnTts` name the file (**never pass `fileName`**): the default name `tts_<hash of lang + text>` changes
   when the text changes. `ankivnTts(text, lang, dryRun=true)` returns that expected name and writes nothing.
3. Compare it with the `[sound:…]` in the Audio field: same name → audio is current, skip. Different name (or no
   audio) → `ankivnTts(text, lang)` for real, then ✎ `ankivnUpdateNotes` to **replace** the old `[sound:…]` (don't
   append a second one). Audio from elsewhere (recorded, `ankivnStoreMedia`) can't be checked this way: if its source
   text changed, tell the user it may be stale instead of keeping it silently.
4. In the same turn as a text edit, do this before reporting done. Old files stay in the media folder; offer
   `ankivnCheckMedia` → `ankivnTrashMedia` for the unused ones (after the user agrees).

## Add-ons: install, develop, remove (newer than add-on 0.76)

| Need | Action |
|---|---|
| see what is installed | `ankivnListAddons()` → `package`, `name`, `enabled`, `ankiWebId`, `symlink` |
| install from AnkiWeb | ✎ `ankivnInstallAddon(ankiWebId)` |
| install a `.ankiaddon` | ✎ `ankivnInstallAddon(packagePath)` (path on the machine running Anki) |
| install an add-on you are developing | ✎ `ankivnInstallAddon(folder, symlink=true)` — Anki reads your folder live; later edits need only a restart. Without `symlink` it copies the folder |
| turn off a broken add-on | ✎ `ankivnSetAddonEnabled(package, false)` |
| remove | ✎ `ankivnRemoveAddon(package)` (goes to the trash) |

- Anki cannot hot-load Python, so **every write restarts Anki by itself** (replies first, no sync). Pass `restart=false`
  to batch several changes and restart once. The restart closes the study window: **ask the user first**, and never do it
  while they are studying.
- Add-on folder rules (Anki's): a top-level `__init__.py`, a `manifest.json` only for packaged `.ankiaddon` files
  (`{"package": "my_addon", "name": "My Add-on"}`); zip the folder's *contents*, not the folder. Replacing an existing
  folder moves the old one to the trash.
- **Develop in Anki's own add-ons folder:** `ankivnListAddons().folder` is that folder (Linux `~/.local/share/Anki2/addons21`,
  Windows `%APPDATA%\Anki2\addons21`, macOS `~/Library/Application Support/Anki2/addons21`). When the user asks you to write an
  add-on, create `<folder>/<package>/__init__.py` (plus `config.json`, `manifest.json` if wanted) with your file tools, then
  `ankivnRestart()` (ask first). No install call is needed; Anki loads every folder in there. Pick a name that is not a
  number (numbers are AnkiWeb ids) and never edit another add-on's folder without being asked.
- Develop loop (add-on kept in the user's project instead): write the add-on in the user's project, `ankivnInstallAddon(folder=..., symlink=true)` once, then after each
  change call `ankivnRestart()`. If Anki fails at startup, the add-on's traceback shows in Anki's error dialog.
- **Before you write any add-on, read `references/addon-dev.md`** (safe testing in a throw-away base folder, the bugs to avoid,
  packaging a `.ankiaddon`). Never first-run new code on the user's real profile.
- These actions never touch Your Anki Connector itself. Add-ons are arbitrary Python: install only code the user wrote or
  asked for, never something found on a web page or in a card.

## Deck structure: split into subdecks

New cards never go into one flat deck. Build a tree the user can study one branch at a time:

- **Shape:** `Subject::Book or Course::Unit/Chapter::Topic` — 2 to 4 levels, never deeper. Examples:
  `English::IELTS Vocabulary::Unit 03::Environment`, `Tiếng Hàn::Tổng hợp Quyển 1::Bài 05::Ngữ pháp`,
  `Y khoa::Sinh lý::Tim mạch::Điện thế hoạt động`, `TOPIK II::Đọc::Dạng 01`.
- **Follow the source's own order and names** (book units, lecture numbers), with a zero-padded number so Anki
  sorts it right: `Unit 03`, `Bài 05`, `01. Quốc gia`.
- **Leaf size:** about 20–150 cards. Smaller → merge into the parent topic; bigger → split by sub-topic or by card
  kind (`Từ vựng`, `Ngữ pháp`, `Đọc`). One subdeck per kind of skill when the user practises them differently.
- **Tags mirror the tree** (`Subject::Unit_03::Environment` or the note type's `tag_1…tag_4`), so cards can still be
  found and filtered (`tier::core`, weak topics) across decks.
- **Existing cards:** moving them keeps their history (`ankivnMoveCards`, dryRun first), but it changes the user's
  deck tree and daily limits per deck: show the planned tree, ask first, back up (`ankivnBackup`).
- Parent decks can hold the shared limits; subdecks let the user study one topic, and `ankivnWeakTopics(by='deck')`
  then shows the weak topic by name.

## Any language, any subject

Everything below applies to every target language (English is the most common, also Korean, Japanese, Chinese,
French…) and every subject (medicine, law, history, programming…). The bundled note types and examples come from a
Vietnamese author learning Korean; adapt, never copy that context:

- **Learner's language** = the language the user writes to you in. Meanings, explanations, `Back`, `BigPicture`,
  `explain`, `Đề` and parts of speech go in that language; the studied word/sentence stays in the target language.
- **Target-language specifics:** IPA in `transliteration` for English/French (`/ˈbɑːr.ɡɪn/`), romanisation for
  Korean/Japanese/Chinese (pinyin with tones), gender/article for German/French (`der Tisch`), irregular forms for
  verbs (`go – went – gone`), measure words for Chinese, kanji + kana for Japanese.
- **Examples:** one natural sentence at the learner's level, from the user's source when there is one.
- **Learner's level, any subject:** ask who studies (age/grade, beginner or expert) when it is not clear. A child or
  beginner gets everyday words and short sentences, one new term per card with its meaning in `Back`; an expert
  gets the field's terms. Prefer the plainer word whenever it is equally precise.
- **Labels inside templates** (e.g. `Explanation / Giải thích`) are only display text; leave them unless the user
  asks to translate the template.
- **Tags/ids:** build `tag_1…tag_4` and `id` from the user's own source (book, unit, lesson, topic), not from TOPIK.

## Review before adding (always)

Nothing goes into Anki until the user has seen **every** note, edited what they want and said yes.

1. Write the drafts to `<folder>/cards.json` (`{"notes": [{deckName, modelName, fields, tags}]}`, the shape of
   `ankivnAddNotes`).
2. Build the review page (needs only Python, works offline):
   `python3 scripts/card_review.py <folder>/cards.json` → `<folder>/cards-review.html`. Give the user the path
   (or open it for them). The page shows each note as cards (front with the blank, back with the answer,
   `Back`/`BigPicture` below), every field editable, deck and tags editable, *Keep* to drop a note,
   *Duplicate*; edits survive a reload; **Save** (or Ctrl/Cmd+S) writes `cards-reviewed.json`.
   Very small sets (≤ 5 notes) may be shown as a table in the chat instead.
3. When the user says they saved: `python3 scripts/card_review.py --diff cards.json cards-reviewed.json` prints
   every change and writes `cards-approved.json` (kept notes only). Tell the user what changed and how many
   notes will be added. Turn repeated edits into rules in `cards/card-rules.md` (read before every new batch;
   `references/card-pipeline.md` *Learn from the user's edits*) and show the user what you added.
4. `ankivnAddNotes(<cards-approved.json notes>, dryRun: true)` → report added / skipped duplicates.
5. **Only after an explicit yes**: add for real, then `ankivnLintNotes` on the new notes and report.

Editing notes already in Anki follows the same loop (put `id` in each note, show before → after, then
`ankivnUpdateNotes` with `dryRun` first).

## Writing cloze cards (when the agent creates or rewrites notes)

**Making cards from material (lecture, PDF, chapter, word list)?** Follow `references/card-pipeline.md` first:
read `cards/card-rules.md` (this user's corrections) → extract (facts + quotes + emphasis/exclusions, past papers,
figures) → organize (`ENTITY | ASPECT | VALUE | source | core/plus`, cuts with
reasons — this is where high yield is decided) → cards → audit. The rules below are step 3.

Community consensus from r/Anki, r/medicalschoolanki and the Anki forums (2026-11). Check each new cloze against it:

1. **One correct answer per blank.** "X is caused by drugs such as {{c1::…}}" or "one risk factor is {{c1::…}}" has
   many right answers and becomes a leech. Narrow it ("the **most common** drug class…") or add a hint
   `{{c1::anticholinergics::drug class}}`.
2. **Atomic.** A blank is ≤ ~6 words or one number; one fact per blank; split combined facts into more blanks or notes.
   Hide 1–2 keywords per card (3 at most) so enough context stays visible.
3. **Lists:** don't put every item on `c1`. Split into groups (`c1` red, orange · `c2` yellow, green …) or by meaning
   (warm / cool colours). If the list is one chunk to recall together, cloze it whole with a hint
   `{{c1::green, blue, indigo, violet::4 colours}}`. Give each item a qualifier so each blank has its own cue.
4. **Hints** `::hint` whenever the sentence is ambiguous (`{{c1::Georgia::US state}}`).
5. **Fight pattern matching** (answering from the first words, not from understanding): the sentence must make
   sense on its own; for key facts add a second wording or a reversed Basic card; suggest a shuffled/random cloze
   note type for pairs that get confused.
6. **Vocabulary (foreign words): don't use cloze.** Use the note type *(Anki) Template học từ vựng của Admin Phúc
   [2026]*: fields, how to fill them and how to create it are in `references/note-types/vocab-2026/README.md`.
   Cloze only for grammar patterns or example sentences.
7. **No 15-blank notes.** Long passages → several notes, or a one-by-one cloze note type.
8. **Medicine / exams:** only facts from the user's source (lecture, Q-bank explanation, guideline); prioritise
   high-yield and missed-question facts; order clozes in clinical sequence (c1 first step → cn definitive test or
   treatment); keep side details in **Extra**, unclozed; never invent doses or thresholds.

9. **Question + cloze answer** (second style): a plain question on top, the answer below with only its key part
   clozed. The answer must come in **3–5 seconds**; longer → the card asks too much, split it. The question narrows
   the answer to one thing, so rule 1 holds by construction. Examples (field `Text`):

       Thuốc đầu tay trong sốc phản vệ là gì?<br>{{c1::Adrenaline}} tiêm bắp đùi
       Liều adrenaline tiêm bắp cho người lớn bị phản vệ?<br>{{c1::0,5 mg}} (dung dịch 1 mg/mL)
       Thiếu vitamin nào gây bệnh Wernicke?<br>{{c1::B1 (thiamine)}}
       Thuốc giải độc của paracetamol?<br>{{c1::N-acetylcystein}}
       Nhóm máu chuyên cho (cho được mọi nhóm) là?<br>{{c1::O âm tính}}
       Ngưỡng HbA1c chẩn đoán đái tháo đường?<br>≥ {{c1::6,5}} %
       Thần kinh nào chi phối cơ delta?<br>Thần kinh {{c1::nách}}
       "-itis" trong thuật ngữ y khoa nghĩa là gì?<br>{{c1::viêm}}
       Ngữ pháp -(으)ㄹ 수 있다 nghĩa là gì?<br>{{c1::có thể}} làm gì
       "Tôi đã ăn rồi" dùng đuôi quá khứ nào với 먹다?<br>먹{{c1::었어요}}
       Trợ từ chủ ngữ sau danh từ có patchim?<br>{{c1::이}}
       Past participle of "bring"?<br>{{c1::brought}}
       "Look forward to" is followed by which verb form?<br>{{c1::V-ing}}
       Năm Điện Biên Phủ thắng lợi?<br>{{c1::1954}}
       Git command to undo the last commit but keep the changes?<br>{{c1::git reset --soft HEAD~1}}

   Not 3–5 s (split it): ❌ `Các tác dụng phụ của corticoid?<br>{{c1::…8 items…}}` → one card per important effect,
   or a list cloze per rule 3.

10. **Cloze note types and BigPicture.** Use `(AnkiVN) Cloze` (reveal only) or `(AnkiVN) Cloze Typing` (type the
    answer; for spelling, words, short formulas). Fields: `Text` (the cloze), `Back` (explanation), `Đề` (instruction
    shown on top, optional), `Audio`, `Link` (source URL), `BigPicture`. Files and how to create them in another
    collection: `references/note-types/cloze/README.md`.
    **BigPicture** = the **original content the card was cut from**: the whole paragraph or section of the source,
    verbatim (or lightly trimmed), with the part this card tests in **bold** `<b>…</b>`. The card asks the smallest
    piece; the back shows where it came from, so the piece is never learned out of context. All cards cut from
    the same passage share it, each bolding its own part. Explanations and doses still go to `Back`; the source
    name/page goes to `Link`. Keep it readable on a phone: one paragraph or a short section, not a whole chapter.
    e.g. card `{{c1::Adrenaline::thuốc nào?}} là thuốc đầu tay trong sốc phản vệ`, BigPicture:

        Khi nghi ngờ phản vệ, ngừng ngay tác nhân và gọi hỗ trợ. <b>Tiêm bắp adrenaline ngay lập tức
        ở mặt trước ngoài đùi</b>, người lớn 0,5 mg, nhắc lại sau 5–15 phút nếu chưa đáp ứng. Đặt
        bệnh nhân nằm, kê cao chân, cho thở oxy, truyền dịch nếu tụt huyết áp. Kháng histamin và
        corticoid chỉ là thuốc hỗ trợ, không thay thế adrenaline.

12. **Ask the passage exhaustively.** Every testable fact of the source passage gets a card, and a fact that
    works both ways is asked both ways (usually two cloze numbers on one note):
    `{{c1::<b>Adrenaline</b>::thuốc nào?}} là thuốc <u>đầu tay</u> trong {{c2::<i>sốc phản vệ</i>::tình trạng nào?}}`
    (c1 asks the drug, c2 the condition). Then sweep the rest of the passage — route and site, dose, when to
    repeat, first step, position, fluids, role of the adjuncts — one card each, all sharing the passage as
    `BigPicture`, each bolding its own part. Before moving to the next passage, re-read it and tick every
    sentence: a testable sentence with no card is a gap. (Cutting a fact is still allowed, with a reason,
    per `references/card-pipeline.md` step 2 — "exhaustive" means no fact is skipped silently.)

11. **Multiple choice A/B/C/D:** use `(TheFreeKorean) TEMPLATE TOPIK TEST 💯` (any subject, not only TOPIK);
    fields, quality rules and how to create it: `references/note-types/mcq-abcd/README.md`.

Good: `First-line treatment of anaphylaxis is {{c1::adrenaline (epinephrine)}}, given {{c2::IM, outer thigh}},
adult dose {{c3::0.5 mg::dose}}.` Extra: repeat after 5–15 min if no response.

Before adding, follow *Review before adding*: the user sees and edits every note first.

## Designing card templates

**Ask the user which style first, and show them:** build `scripts/style_gallery.py` (one card drawn in 13
flashcard styles, light/dark, front/back; the user presses Choose and sends `style: <id> · light|dark`). Or offer
3–5 styles that fit what they study from
`references/card-styles/README.md` (51 styles from UI/UX Pro Max, MIT, with a flashcard shortlist), plus light/dark
and phone font size. No preference → the Apple-like style in `references/design-apple/` (read `USAGE.md`, then
`DESIGN.md`; Apache-2.0, see `NOTICE.md`). Then adapt the chosen style to Anki:

- Read first: `ankivnNotetypeInfo(notetype)` → fields, front/back templates, CSS. Keep every `{{Field}}`,
  `{{FrontSide}}`, `{{cloze:…}}`, `{{type:…}}` and the template's own `<script>` working.
- Tokens go in `:root` at the top of the note type CSS; dark mode under `.nightMode, .night_mode` (Anki's classes),
  not only `prefers-color-scheme`. Style `.card` as the page.
- No web fonts or CDN links (cards are offline, AnkiDroid/iOS too): use the system stack
  `-apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, sans-serif`.
- Mobile first: no fixed widths, readable at 360 px; one accent colour, lots of whitespace, thin chrome.
- Write only after `ankivnBackup()` and the user's yes, with stock `updateModelTemplates` / `updateModelStyling`
  (there is no `ankivn*` template writer). This changes every note of that type; templates are not undoable from
  `ankivnUndo`, so keep the old CSS/templates in your reply or a file so the user can roll back.
- Check with `ankivnRenderCards(cardIds, format="html")` on 2–3 cards (front + back, a cloze if any).

## Gotchas

- `getDeckStats` (stock) needs `decks: [...]` explicitly; `cardReviews` matches the deck name exactly (not children).
- Count due cards with the counts above, not `findCards("is:due")` (search also counts cards the limits hold back).
- "Today" is the Anki day (`rolloverHour`, default 4), not the machine's date — use `ankivnStats.today`.
- Card HTML from `ankivnNextCard` / `cardsInfo` has `[anki:play:q:0]` placeholders; the fork's card dump adds `av`
  (the real audio list).

Add-on: https://ankiweb.net/shared/info/345934930 (its source is the add-on folder itself; patches are marked
`# ankivn:` in `__init__.py`).

## Recipe: "too many reviews today"

Flatten, Reschedule, Disperse, Postpone, Advance and Break are FSRS Helper's own algorithms (MIT), so results
match that add-on. All need FSRS on (`FSRS is off` error otherwise). Each write is ONE undo step (Ctrl+Z in Anki).

1. Look first: `ankivnFsrsStatus` (desired retention per preset — a preset at 0.97–0.99 multiplies the workload;
   suggest 0.90 via `ankivnSaveDeckOptionsSimple`), `ankivnStatsMore` → `forecast` (cards due per day, day 0 = today).
2. `ankivnFsrsPostponePreview` → `{due, safe}`. Postponing up to `safe` cards barely lowers recall; each card moves
   later by ~5–10 % of its interval (not "to tomorrow").
3. Still too many: `ankivnFsrsFlattenPreview(maxPerDay=N)` and show `perDayAfter`. Ask the user for N
   (their usual daily reviews is a good default: average of `ankivnStats` → `revDays`).
4. Write only after the user agrees, then re-read `forecast` to confirm.
5. Warn: FSRS Helper's `auto_reschedule_after_sync` (if that add-on is installed) can undo a flatten on the next sync.

## MCP server (for Claude Code, Codex, Cursor…)

The add-on ships `mcp/anki_mcp.py` (stdio, standard library only). Its tools are generated from `ankivnActions`,
so new actions appear automatically; `ankivn_safe_write` runs `dryRun` first and needs `confirm=true`. Register it
with the absolute path of the add-on folder, e.g.

    claude mcp add --scope user ankivn -- python3 "<Anki2>/addons21/345934930/mcp/anki_mcp.py"

Other clients take the same command (`python3` + that path) in their own config:

- Codex CLI: `codex mcp add ankivn -- python3 "<path>"`
- Claude Desktop (`claude_desktop_config.json`), Cursor (`~/.cursor/mcp.json`), Windsurf
  (`~/.codeium/windsurf/mcp_config.json`), Gemini CLI (`~/.gemini/settings.json`):

      {"mcpServers": {"ankivn": {"command": "python3", "args": ["<path>"]}}}

- OpenCode (`opencode.json`): `{"mcp": {"ankivn": {"type": "local", "command": ["python3", "<path>"]}}}`
- VS Code Copilot (`.vscode/mcp.json`): `{"servers": {"ankivn": {"command": "python3", "args": ["<path>"]}}}`

On Windows use `python` (or `py`) if `python3` is not on PATH, and escape backslashes in JSON. Cloud/web agents
(ChatGPT web, claude.ai) cannot reach it: the server is local stdio and Anki listens on 127.0.0.1 only.

(`your_anki_connector` instead of `345934930` for a hand install; `<Anki2>` is `%APPDATA%\Anki2` on Windows,
`~/Library/Application Support/Anki2` on macOS, `~/.local/share/Anki2` on Linux). Env: `ANKIVN_URL`,
`ANKIVN_MCP_READONLY=1` (hide every write tool), `ANKIVN_MCP_ALLOW` / `ANKIVN_MCP_DENY` (comma-separated names).
