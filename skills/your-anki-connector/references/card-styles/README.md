# Card styles: ask, then design

`styles.csv` here is the active style catalog of **UI/UX Pro Max**
([nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), MIT, © 2024 Next
Level Builder), trimmed to the columns a card needs: keywords, colours, effects, best for / do not use for, light and
dark support, accessibility risk, CSS keywords, design variables, implementation checklist. 51 styles.

## Ask the user first — show them

Build the style gallery and give the user the path (or open it):
`python3 scripts/style_gallery.py [<folder>/cards.json] -o <folder>/style-gallery.html`. It draws one card (the
user's first draft note if `cards.json` is given, else a sample) in each of the 13 shortlist styles below, with
light/dark and front/back switches. The user presses **Choose** and sends back a line like
`style: e-ink-paper · light`. Then read that style's row in `styles.csv` and design from it.

Without a browser (or as a quicker first step):

Before writing any template or CSS, ask which style they want. Offer **3–5** that fit what they study, from the
shortlist below, each as *name — one line — good for*. Also ask, in the same message: light, dark or both (Anki's
night mode), font size on the phone (default 18–20 px), and whether a picture/audio area is needed. Let them pick
"something else" and search the catalog for it (`styles.csv`: match `Keywords` / `Best For`; or, if the user has
the full UI/UX Pro Max skill, `python3 <its dir>/scripts/search.py "<words>" --domain style`). No answer → the
Apple style of `../design-apple/`.

## Shortlist for flashcards

| Style (`Style ID`) | Feel | Good for |
|---|---|---|
| Apple Native Experience (`apple-native-experience`) — or `../design-apple/` | calm, system font, one blue accent, soft cards | default for every subject |
| Minimalism & Swiss Style (`minimalism-and-swiss-style`) | white space, strict grid, black type, one accent | dense facts, medicine, law, exams |
| E-Ink / Paper (`e-ink-paper`) | warm paper, serif, no shadows; light only | long reading, BigPicture passages, literature, history |
| Editorial Grid / Magazine (`editorial-grid-magazine`) | headline + body hierarchy, rules between sections | language reading cards, example sentences |
| Flat Design (`flat-design`) | flat colour blocks, clear icons | vocabulary, beginners, quick reviews |
| Soft UI Evolution (`soft-ui-evolution`) | soft shadows with real contrast | everyday decks, wellness, calm study |
| Accessible & Ethical (`accessible-and-ethical`) | large type, high contrast, no reliance on colour | older learners, low vision, dyslexia |
| Dark Mode (OLED) (`dark-mode-oled`) | true black, bright accents; dark only | night study, phones with OLED |
| Organic Biophilic / Nature Distilled (`organic-biophilic`, `nature-distilled`) | greens, earth tones, rounded | biology, geography, relaxed decks |
| Claymorphism (`claymorphism`) | puffy rounded shapes, playful | kids, beginners, gamified decks |
| Neubrutalism (`neubrutalism`) | thick borders, bold colour, loud type | young learners who like bold, fun quizzes |
| Pixel Art (`pixel-art`) | retro game look | game-like vocab decks for fans |
| Material 3 Expressive (`material-you-md3-mobile`) / Fluent 2 (`fluent-2`) | Android / Windows native look | users who study mostly on AnkiDroid / Windows |

Avoid for cards unless the user insists: high-motion or high-risk styles (`kinetic-typography`,
`parallax-storytelling`, `motion-driven`, `3d-and-hyperrealism`, `dimensional-layering`, `hud-sci-fi-fui`,
`gen-z-chaos-maximalism`, `retro-futurism`): they distract from recall and are hard to read on a phone.
Neumorphism (`neumorphism`) is accessibility-risk "high": use only with the contrast fixes in its checklist.

## Turning a style into an Anki template

Read its row in `styles.csv` (`Primary Colors`, `Secondary Colors`, `CSS/Technical Keywords`,
`Design System Variables`, `Implementation Checklist`), then apply the rules of SKILL.md *Designing card templates*:

- Colours and sizes as variables on `:root`; night mode under `.nightMode, .night_mode` (Anki's classes). A style
  marked `not-recommended` for one mode still needs a readable version of it (the user may switch).
- No web fonts or CDN links; use the system stack, or a font the user already has in `collection.media`.
- Effects (blur, gradients, shadows) only where they do not lower text contrast below 4.5:1; no animation on the
  answer.
- Same visual role every time: prompt / answer / `Back` / `BigPicture` / source each have one consistent look.
- Show it first: `ankivnUpdateTemplates(..., dryRun: true)`, then render 2–3 real cards (`ankivnRenderCards`) or the
  review page (`scripts/card_review.py`), and write only after the user approves. A snapshot is saved before the
  write; `ankivnRestoreSnapshot` undoes it.
