# Making cards from material: the pipeline

Use this whenever the user hands over material (lecture, slides, PDF, textbook chapter, article, transcript,
word list) and asks for cards. It decides **what deserves a card** (high yield) before any sentence is written.
Adapted for any language and subject from the MIT-licensed method of
[planetjc/anki-process-engine-live](https://github.com/planetjc/anki-process-engine-live) (AnkiEngine).

**Why steps:** writing cards straight from the source makes every card copy the source sentence's shape: the
slide heading becomes the subject of every card, a bullet becomes a fused answer. Decide what each card is
*about* first; write the sentence afterwards.

Each step writes one file into a working folder next to the material (`<folder>/inventory.md`, `plan.md`,
`cards.json`), so the work can stop and resume.

**The user's own rules first:** before step 3, read `cards/card-rules.md` in the project (create it on the first
review). It holds what this user corrected before; it overrides the defaults below when they conflict. Small jobs (a paragraph, 10 words) may keep the three steps in
your head, but still do them in order.

## Step 0 — course brief (once per course, optional): `course.md`

From the syllabus, exam info and the user's words: exam dates and format (multiple choice? images? essays?),
what is **off the exam**, the course's own terms, the user's new cards per day. Never a source of facts; it rules
scope. Language learners: target level (TOPIK 3, IELTS 6.5, JLPT N3), exam skills, textbook series.

- **Past papers, question banks, marking schemes** (ask for them; they beat every other signal): list the topics
  they ask, how often, and **the shape of the question** (name the drug? pick the mechanism? label the diagram?
  calculate?). A fact asked in a past paper is `core`; cards are worded to answer the question the exam asks.
  A marking scheme's keywords are the words the card's answer must use.
- **Who learns:** age/grade or background (a 10-year-old, first-year nursing, a specialist). It sets the words:
  for a child or a beginner, everyday words, short sentences, one new term per card, the term explained in `Back`;
  for an expert, the field's own terms. Plain words are always preferred when they are just as precise.

## Step 1 — extract: `inventory.md`

- **Every fact**, one line each, with a **verbatim quote**, its **source** (file + page/slide/timestamp) and the
  **passage** it sits in (the paragraph/section, kept once per passage and referenced by the facts in it).
  No markup, no card wording yet.
- **Emphasis signals**, recorded next to the fact, not acted on: stated objectives, "you need to know",
  "this is on the exam", "high yield", "often asked", "make sure you", repeated twice, quizzed in class, a long
  time on one slide, **asked in a past paper / question bank** (note which one and how it was asked); in Vietnamese "cần nhớ", "hay thi", "chắc chắn hỏi", "quan trọng"; in Korean "꼭 외우세요",
  "시험에 나와요". For language material: frequency, the unit's target words/grammar, bold words in the book.
- **Exclusions**, with equal care: "won't ask", "not on the exam", "just for interest", "you don't need to
  know", "không thi", "đọc thêm", a value that will be given in the exam.
- **Coverage pass (the step that matters most):** read each source back against the inventory until nothing
  is missing; then list the objectives one by one and mark which facts answer each. An objective nothing
  answers is a gap to report, never to fill from memory.
- **Figures:** list every diagram, table, labelled image, graph or photo that carries testable content (its
  source page and what it shows). A labelled diagram or a "look at this image" exam question is a card that needs
  the image, not a sentence about it.
- End with `## Carried to handover`: anything the user must be told (gaps, unreadable pages, conflicts).

## Step 2 — organize: `plan.md` (where high yield is decided)

One line per planned card, no sentences yet:

```
ENTITY | ASPECT | VALUE | source | tier (signal)
Adrenaline | first-line drug in | anaphylaxis | Slide 4 | core (objective 2)
-다가 | meaning | an action is interrupted / leads to a result | Unit 5 p.82 | core (unit target grammar)
```

- **Entity = what the sentence is about, never the lecture/unit topic.** If one entity is in more than a quarter
  of the lines, the entities are wrong: go back fact by fact. The entity is the **named thing**, its role or
  definition is the value ("Decidua basalis | — | the maternal part of the placenta", not the reverse).
- **ASPECT may be empty.** Don't fill it with the sentence's verb; "what X does" is the whole value.
- **What earns a card:** the bar is "did the teacher/book signal this as need-to-know", not "is it true".
  - **Discrimination first:** a fact true of everything in the course gets no card.
  - **A bullet is not a fact:** a 10-bullet slide is usually 1–3 exam-shaped cards (often a comparison).
  - Cut vague values ("provides support"), anecdotes, slide furniture, restatements, excluded material.
  - **Two independent properties = two cards**, whatever the punctuation; a set is one card only when the set
    itself is recalled (the 3 classes, the 5 zones).
  - **Zero cards for a slide is fine; zero for a taught topic is a failure.**
- **Tier every row**, with the signal named:
  `core` = explicitly signalled (objective, exam list, repeated, "remember");
  `plus` = taught, true, discriminating, never signalled.
- **Width comes from time:** with an exam date and new cards/day (`ankivnTimeToFinish`, `ankivnExamPlan`), add
  `core` first, `plus` if time remains. If even `core` does not fit, cut **whole low-yield sections**, never thin
  every topic evenly; say what was cut.
- **Nothing is dropped silently:** every cut goes under `## Cut` with a **checkable** reason ("covered by row 12",
  "teacher said not on exam, 00:41:10"), not a label.
- **Source precedence:** objectives > slides/book > notes > other books. When the course is wrong, the card face
  says what is true and the back says "the slide says …". Never ship both sides silently.
- Your own knowledge **selects, structures and finds gaps**; every fact on a card must still come from a source.
- **Subdecks:** group the rows into sections and give each a subdeck, written at the top of each section of
  the plan (see *Deck structure* in SKILL.md): `Course::Unit/Chapter::Topic`, one subdeck per topic the
  teacher taught as a block, so the user can study or review one topic at a time.
- Copy `## Carried to handover` forward and add conflicts and cuts.

## Step 3 — cards

**Write each sentence fresh** from the plan row: the fewest words that are fully precise, full names, no wording
copied from the slide; the face belongs to the writer. The source passage from the inventory (the whole
paragraph/section, not only the one-line quote) goes to `BigPicture` verbatim, with the part this card tests in
`<b>`. Then apply SKILL.md's card rules (cloze rules 1–11, note types). Extra rules from this method:

- **Cloze the subject too** (about 9 cards in 10), so the card is asked both ways. Leaving it visible needs a
  reason: name two other terms that would answer the reverse question; if you cannot, cloze it.
- **The hint is a slot, not a sentence:** `what?`, `which enzyme?`, `does what?`, `why?`, `how many?`, 1–3 words,
  no commas; never `what is it?` / `what happens?`. It tells the answer's **shape**: `which three?`,
  `raise or lower?`, `which two?`. Hint every cloze except an image cloze and list items sharing one number.
- **One recall per blank.** Facts welded with commas → a chain: subject → visible `<u>` link → clozed `<i>` payoff.
- **A negative is asked as yes/no:** `{{c2::do not::do or do not?}} contain introns`, not "contain no [what?]".
- **A range is one answer** (`{{c1::from 2 to 4 weeks}}`), a sequence is one answer written `A → B → C`.
- **In a parallel set, the term that differs is clozed** (that contrast is why the set exists).
- **1–3 cloze numbers per card, never 4** (lists that share one number are fine).
- Suggested marks: `<b>` entity, `<u>` aspect/link (shown), `<i>` value. Tag rows `tier::core` / `tier::plus` so
  `core` can be studied first (`ankivnCreateFilteredDeck` with `tag:tier::core`).
- **Passage sweep:** after writing a passage's cards, re-read the passage sentence by sentence; every testable
  sentence must be on a card (or under `## Cut` with a reason), and two-way facts get both directions.
- **Images:** cut each figure from the plan out of the source (PDF page → PNG, e.g. `pdftoppm -png -r 150 -f N -l N`,
  then crop; a slide → export the slide; never redraw it), save it under `media/` with a clear name
  (`course-topic-figure.png`), store it with `ankivnStoreMedia` and put `<img src="…">` in the field. Asking the
  image ("which structure is arrow 3?", "what does this ECG show?") → the image on the front, the answer clozed;
  labels on the image that give the answer away are covered first (crop or a blank box). An image that only
  helps understanding goes to `BigPicture`/`Back`. Image Occlusion (Anki's own note type) for a diagram with many
  labels: one card per label, made by the user in Anki's editor unless they ask you to build the masks.
- Each note goes to its section's subdeck (`deckName` per note in `ankivnAddNotes`; missing decks are created).
- **Review loop (SKILL.md *Review before adding*):** `scripts/card_review.py` page: the user edits and saves,
  `--diff` shows the changes and writes `cards-approved.json`; **turn the edits into rules** (below); only then add with `ankivnAddNotes` (`dryRun` first), put the source in `Link`, then run
  `ankivnLintNotes` on what was added.

## Step 4 — audit (someone who wrote none of it; nothing is edited)

Read the finished deck from four angles and report findings, ranked:

1. **Truth:** does each card say exactly what its quote supports? Overstated, extra qualifier, invented
   comparison, wrong slide? A card that copies a wrong slide is flagged as a course error.
2. **Fluency:** read every cloze with its hint in place: does the front read as a normal sentence? Flag a hint
   that repeats a visible word, a bare `what?` with three other true answers, an absence clozed as its object,
   a set without its count, a sibling cloze giving the answer away, two cards with the same front.
3. **Coverage:** every objective answerable from the cards? Search the transcript/notes for emphasis phrases with
   no card, and for cards built on excluded material.
4. **Style:** each card beside its model: verb swallowed by the aspect, subject not opening the sentence, a
   contrast ("not Y", "unlike") inside the blank, a second property tacked on after the answer.

Report to the user: what was made (`core`/`plus` counts), what was cut and why, gaps, conflicts, audit findings.

## Learn from the user's edits: `cards/card-rules.md`

Every card the user rewrites is a rule you broke. After each `--diff` (and when the user complains about cards
already in Anki, or `ankivnWeakTopics` / `ankivnConfusions` show cards that keep failing):

1. Look for **patterns**, not single edits: the same kind of change on 2+ cards (shortened answers, a removed
   hint, a word swapped for a plainer one, a fact moved to `Back`, a deleted card type, a reordered sentence).
2. Write each as one short rule with a before → after example and the date, e.g.
   `- Answers ≤ 3 words; the rest goes to Back. (cloze "…" → "…", 2026-12-03)`. Update a rule instead of adding a
   near-duplicate; delete one the user later contradicts.
3. Show the user the new/changed rules in a few lines; they can edit the file directly.
4. Read the file before writing the next batch (any course: rules about the user, not the subject, apply
   everywhere; tag subject-only rules with the course name).

Cards that keep failing after review are rewritten through the same loop (show before → after, `ankivnUpdateNotes`
with `dryRun` first), and the reason becomes a rule.
