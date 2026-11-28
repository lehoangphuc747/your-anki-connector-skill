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
| `BigPicture` | 1–3 sentences placing the fact in the whole topic (SKILL.md rule 10) |

## Create them in another collection

`modelNames` first; reuse existing ones. Otherwise (writes, ask the user) stock `createModel` once per note type:
`modelName`, `inOrderFields` = `fields` from `model.json`, `css` = `style.css`, `isCloze: true`,
`cardTemplates: [{"Name": "Cloze", "Front": <front.html>, "Back": <back.html>}]`, file text sent exactly.
