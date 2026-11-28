#!/usr/bin/env python3
"""Make a one-file review page for draft notes, so the user can read, edit and approve them before anything
is added to Anki.

    python card_review.py cards.json [-o cards-review.html]
    python card_review.py --diff cards.json cards-reviewed.json   # what the user changed + cards-approved.json

cards.json: a list of notes, or {"notes": [...]}; each note {deckName, modelName, fields: {name: text}, tags: []}
(the shape ankivnAddNotes takes). The page shows each note as cards (front with blanks, back with answers),
lets the user edit every field, deck and tags, drop or duplicate notes, and saves `cards-reviewed.json`:
{"notes": [{... , "keep": true|false}], "savedAt": ...}. Add only notes with keep=true, after showing the user
what changed. Standard library only; the page works offline (no network, no CDN).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        data = json.load(f)
    notes = data.get('notes') if isinstance(data, dict) else data
    if not isinstance(notes, list) or not notes:
        raise SystemExit('no notes in %s (expected a list or {"notes": [...]})' % path)
    for i, n in enumerate(notes):
        if not isinstance(n, dict) or not isinstance(n.get('fields'), dict):
            raise SystemExit('note %d has no "fields" object' % (i + 1))
        n.setdefault('deckName', '')
        n.setdefault('modelName', '')
        n.setdefault('tags', [])
        n.setdefault('keep', True)
    return notes


def build(notes, title):
    with open(os.path.join(HERE, 'card_review.html'), encoding='utf-8') as f:
        page = f.read()
    # </script> inside a field must not close the data block
    blob = json.dumps({'title': title, 'notes': notes}, ensure_ascii=False).replace('</', '<\\/')
    return page.replace('/*__DATA__*/null', blob, 1)


def diff(before_path, after_path):
    """Print what the user changed and write cards-approved.json (kept notes, ready for ankivnAddNotes)."""
    before, after = load(before_path), load(after_path)
    key = lambda n: (n.get('modelName'), json.dumps(n.get('fields'), ensure_ascii=False, sort_keys=True))
    old = {key(n) for n in before}
    kept = [n for n in after if n.get('keep', True) is not False]
    dropped = len(after) - len(kept)
    edited = [i + 1 for i, n in enumerate(after) if key(n) not in old]
    for i, n in enumerate(after):
        if i < len(before) and n.get('fields') != before[i].get('fields'):
            for f, v in n['fields'].items():
                if before[i]['fields'].get(f) != v:
                    print('#%d %s: %r -> %r' % (i + 1, f, before[i]['fields'].get(f, '')[:80], v[:80]))
        if i < len(before) and (n.get('deckName'), n.get('tags')) != (before[i].get('deckName'), before[i].get('tags')):
            print('#%d deck/tags: %s %s' % (i + 1, n.get('deckName'), ' '.join(n.get('tags') or [])))
    out = os.path.join(os.path.dirname(os.path.abspath(after_path)), 'cards-approved.json')
    clean = [{k: v for k, v in n.items() if k != 'keep'} for n in kept]
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'notes': clean}, f, ensure_ascii=False, indent=1)
    print('%d notes kept, %d dropped, %d new/edited (by position or content: %s) -> %s'
          % (len(kept), dropped, len(edited), edited[:20], out))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cards')
    ap.add_argument('reviewed', nargs='?', help='with --diff: the saved cards-reviewed.json')
    ap.add_argument('-o', '--out')
    ap.add_argument('--diff', action='store_true', help='compare cards.json with the saved review')
    a = ap.parse_args(argv)
    if a.diff:
        if not a.reviewed:
            raise SystemExit('--diff needs cards.json and cards-reviewed.json')
        return diff(a.cards, a.reviewed)
    notes = load(a.cards)
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.cards)), 'cards-review.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build(notes, os.path.basename(a.cards)))
    print(out)
    print('%d notes. Open it in a browser, edit, press Save -> cards-reviewed.json' % len(notes))


if __name__ == '__main__':
    sys.exit(main())
