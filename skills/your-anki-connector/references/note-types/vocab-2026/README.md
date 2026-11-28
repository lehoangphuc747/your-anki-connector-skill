# Note type: (Anki) Template học từ vựng của Admin Phúc [2026]

Two-sided vocabulary note by Admin Phúc (any language; used for Korean and English). Cards:
`1_review_word` (front: word, example, image, audio → recall the meaning) and `2_typing_word` (front: meaning, translated example, image → type the word). Files: `model.json` (name,
fields in order), `style.css`, `<card>.front.html` / `<card>.back.html`.

## Fields (fill in this order)

| Field | Content | Example |
|---|---|---|
| `id` | unique id, sort field: `<SOURCE>-<book>-<5 digits>` | `THTH-01-00002` |
| `word` | the word, dictionary form | `기본` |
| `meaning` | short meaning in the learner's language, comma-separated senses | `cơ bản` |
| `pos` | part of speech in the learner's language | `Danh từ` |
| `transliteration` | IPA / romanisation (optional) | |
| `explain` | short usage note or nuance (optional) | |
| `image` | `<img src="file.webp">` stored with `storeMediaFile` (optional) | |
| `example` | one natural sentence using `word` | `이것은 기본이에요.` |
| `example_translated` | translation of `example` | `Đây là cái cơ bản.` |
| `collocation`, `synonym`, `antonym` | optional, comma-separated | |
| `audio_word`, `audio_meaning`, `audio_example` | `[sound:file.mp3]` (optional) | |
| `tag_1`…`tag_4` | hierarchy shown on the card: source, book, lesson, topic | `THTH`, `Quyển_01`, `Bài_01`, `1_Quốc_gia` |

Also tag the note `tag_1::tag_2::tag_3::tag_4`. Leave unknown optional fields empty; never invent audio or images.

## Create it in another collection

Check first: `modelNames` — if the name exists, reuse it, don't create a second copy. Otherwise (writes, ask the user)
stock AnkiConnect `createModel` with `modelName`, `inOrderFields` from `model.json`, `css` = `style.css`,
`isCloze: false`, `cardTemplates: [{"Name": "1_review_word", "Front": <front.html>, "Back": <back.html>}, {… 2_typing_word …}]`.
Read the files and send their text exactly; build the JSON with a script, not by hand.
