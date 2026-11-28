# Note types: (AnkiVN) Cloze Typing and (AnkiVN) Cloze

Both by Admin Phúc, cloze kind, same fields and CSS (`style.css`), one template each (name `Cloze`):

- **(AnkiVN) Cloze Typing** (`typing.*.html`): the user types the hidden text; hint button `?`, settings menu
  (hint, auto-flip, alignment, position of `Đề`), the back compares what was typed.
- **(AnkiVN) Cloze** (`cloze.*.html`): reveal only, no typing.

## Fields

| Field | Content |
|---|---|
| `Text` | the cloze sentence, or *question*`<br>`*clozed answer* (SKILL.md rule 9) |
| `Back` | explanation shown on the back |
| `Đề` | instruction above the card (optional), e.g. `Điền ngữ pháp thích hợp` |
| `Audio` | `[sound:…]` (optional, never invented) |
| `Link` | source URL; the back makes it clickable |
| `BigPicture` | the topic's map (steps, outline, timeline) with `← this card` at this card; shared by every card of the topic (SKILL.md rule 10) |

## Create it in another collection

`modelNames` first; reuse an existing one. Otherwise (writes, ask the user):
`ankivnCreateNotetype(newName, fromTemplate='cloze' / 'cloze-typing', dryRun=true)`, then again without dryRun
(add-on ≥ 0.71). Older add-on: stock `createModel` with the files here, text sent exactly.
