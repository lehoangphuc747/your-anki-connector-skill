#!/usr/bin/env python3
"""Make a one-file gallery that shows one card in each flashcard style, so the user can pick a style.

    python style_gallery.py [cards.json] [-o style-gallery.html]

Without cards.json a sample card is used; with it, the first note becomes the sample (cloze: blanks on the front,
answers on the back; Back, BigPicture and Link shown under it). The user switches light/dark and front/back,
presses Choose and sends the shown line (`style: <id> · light|dark`) to the agent. Ids match
references/card-styles/styles.csv. Standard library only; the page works offline.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLOZE = re.compile(r'\{\{c(\d+)::(.*?)(?:::(.*?))?\}\}', re.S)


def sample(path):
    with open(path, encoding='utf-8-sig') as f:
        data = json.load(f)
    notes = data.get('notes') if isinstance(data, dict) else data
    if not notes:
        raise SystemExit('no notes in %s' % path)
    fields = notes[0].get('fields') or {}
    low = {k.lower(): k for k in fields}
    get = lambda *names: next((fields[low[n]] for n in names if n in low and fields[low[n]]), '')
    text = get('text') or next(iter(fields.values()), '')
    if CLOZE.search(text):
        first = int(CLOZE.search(text).group(1))
        front = CLOZE.sub(lambda m: '<span class="bl">[%s]</span>' % (m.group(3) or '...') if int(m.group(1)) == first else m.group(2), text)
        answer = ', '.join(m.group(2) for m in CLOZE.finditer(text) if int(m.group(1)) == first)
        revealed = CLOZE.sub(lambda m: '<span class="bl">%s</span>' % m.group(2) if int(m.group(1)) == first else m.group(2), text)
    else:
        vals = [v for v in fields.values() if v]
        front, answer = (vals + ['', ''])[:2]
        revealed = None
    return {'front': front, 'answer': answer, 'revealed': revealed, 'back': get('back', 'extra', 'meaning'),
            'big': get('bigpicture'), 'source': re.sub(r'<[^>]+>', '', get('link')), 'blank': False}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cards', nargs='?')
    ap.add_argument('-o', '--out')
    a = ap.parse_args(argv)
    card = sample(a.cards) if a.cards else None
    with open(os.path.join(HERE, 'style_gallery.html'), encoding='utf-8') as f:
        page = f.read()
    blob = json.dumps({'card': card}, ensure_ascii=False).replace('</', '<\\/')
    out = a.out or os.path.join(os.path.dirname(os.path.abspath(a.cards)) if a.cards else os.getcwd(), 'style-gallery.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page.replace('/*__DATA__*/null', blob, 1))
    print(out)
    print('Open it, pick a style, send the agent the line shown at the bottom.')


if __name__ == '__main__':
    sys.exit(main())
