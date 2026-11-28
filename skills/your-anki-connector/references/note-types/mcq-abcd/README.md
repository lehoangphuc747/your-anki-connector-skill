# Note type: (TheFreeKorean) TEMPLATE TOPIK TEST 💯 — multiple choice A/B/C/D

Made by Admin Phúc for TOPIK practice, works for any A–D quiz (exams, medicine, law…). One card (`Card 1`): the
question and four options; the back marks the right one and shows the explanation. Files: `model.json`,
`style.css`, `card.front.html`, `card.back.html`.

## Fields

| Field | Content | Example |
|---|---|---|
| `id` | unique, zero-padded, sort field | `0001` |
| `topik` | exam / subject | `TOPIK II` |
| `test` | exam session or source | `KỲ 60` |
| `format_type` | section | `ĐỌC` |
| `question_type` | question group | `DẠNG 01` |
| `question_form` | the official instruction line | `( )에 들어갈 가장 알맞은 것을 고르십시오.` |
| `question_instruction` | short solving tip for this question type (optional) | `🚀 Mẹo giải nhanh Dạng 1 …` |
| `question` | the stem; `( )` marks the blank | `휴대 전화를 ( ) 내려야 할 역을 지나쳤다.` |
| `question_image` / `question_audio` | `<img src>` / `[sound:…]` (optional, never invented) | |
| `correct` | **one capital letter**: `A`, `B`, `C` or `D` | `B` |
| `answer_a` … `answer_d` | the four options, no letter prefix | `보든지` / `보다가` / `보려면` / `보고서` |
| `explain` | `🔸 Dịch: …` translation, blank line, `💡 Ngữ pháp: …` why the answer is right (and why the traps are wrong) | |
| `tag_1`…`tag_4` | hierarchy: exam, session, section, type | `TOPIK_II`, `KỲ_60`, `ĐỌC`, `DẠNG_01` |

Also tag `tag_1::tag_2::tag_3::tag_4`. Quality: exactly one correct option; distractors plausible (same form and
length), not obviously wrong; spread `correct` across A–D; take questions only from the user's source.

## Create it in another collection

`modelNames` first; reuse it if present. Otherwise (writes, ask the user) stock `createModel` with `modelName` and
`inOrderFields` from `model.json`, `css` = `style.css`, `isCloze: false`,
`cardTemplates: [{"Name": "Card 1", "Front": <card.front.html>, "Back": <card.back.html>}]`, file text sent exactly.
