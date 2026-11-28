#!/usr/bin/env python3
"""Assess the user's project folder and propose a tidy layout; move files only from a plan the user approved.

    python project_audit.py [DIR]                    # report + writes DIR/.project-plan.json (reads only otherwise)
    python project_audit.py [DIR] --apply PLAN.json  # do the moves in the plan (git mv when DIR is a git repo)
    python project_audit.py [DIR] --undo             # put back the last applied plan

Never deletes anything: junk goes to `.trash/`, every move is logged in `.project-moves.json` for --undo.
Never moves: hidden files and folders (except known junk such as .DS_Store, which goes to .trash/), AGENTS.md / README* / LICENSE* / .gitignore, files inside `.git`, files
already in the layout, or anything listed under "keep" in the plan. Standard library only.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

# layout for a study / card-making project; code projects keep their own structure (see is_code_project)
LAYOUT = {
    'material': ('sources to make cards from', ['*.pdf', '*.pptx', '*.ppt', '*.key', '*.docx', '*.doc', '*.epub',
                                                '*.odp', '*.rtf', '*.vtt', '*.srt']),
    'material/audio-video': ('lecture recordings', ['*.mp3', '*.m4a', '*.wav', '*.mp4', '*.mov', '*.mkv', '*.webm']),
    'media': ('images and audio for cards', ['*.png', '*.jpg', '*.jpeg', '*.webp', '*.gif', '*.svg', '*.ogg']),
    'cards': ('card work: inventory, plan, drafts, reviews', ['inventory*.md', 'plan*.md', 'course*.md',
                                                               'cards*.json', 'cards-review*.html',
                                                               'style-gallery*.html', '*.csv', '*.tsv']),
    'exports': ('Anki packages', ['*.apkg', '*.colpkg', '*.ankiaddon']),
    'docs': ('notes and documents', ['*.md', '*.txt']),
}
JUNK = ['.DS_Store', 'Thumbs.db', 'desktop.ini', '~$*', '*.tmp', '*.bak', '*.swp', '*~']
NEVER = ['AGENTS.md', 'CLAUDE.md', 'GEMINI.md', 'README*', 'LICENSE*', 'CHANGELOG*', 'CONTRIBUTING*', '.gitignore',
         '.gitattributes', '.project-plan.json', '.project-moves.json']
CODE_MARKERS = ['package.json', 'pyproject.toml', 'setup.py', 'Cargo.toml', 'go.mod', 'pom.xml', 'build.gradle',
                'manifest.json', 'Makefile', 'CMakeLists.txt', '*.sln', 'Gemfile', 'composer.json']
SKIP_DIRS = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', '.trash', 'dist', 'build', '.idea', '.vscode'}
BIG = 50 * 1024 * 1024


def match(name, pats):
    return any(fnmatch.fnmatch(name.lower(), p.lower()) for p in pats)


def is_git(d):
    return os.path.isdir(os.path.join(d, '.git'))


def is_code_project(d):
    names = os.listdir(d)
    return any(match(n, CODE_MARKERS) for n in names)


def walk(d):
    for root, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith('.')]
        for f in files:
            yield os.path.relpath(os.path.join(root, f), d)


def sha(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def target_for(rel):
    """Layout folder for a root-level file, or None to leave it."""
    name = os.path.basename(rel)
    if match(name, NEVER):
        return None
    for folder, (_, pats) in LAYOUT.items():
        if match(name, pats):
            return folder
    return None


def assess(d):
    files = list(walk(d))
    code = is_code_project(d)
    report = {'dir': os.path.abspath(d), 'files': len(files), 'git': is_git(d), 'codeProject': code,
              'agentsMd': os.path.isfile(os.path.join(d, 'AGENTS.md')),
              'gitignore': os.path.isfile(os.path.join(d, '.gitignore')),
              'rootFiles': [f for f in files if os.sep not in f], 'big': [], 'duplicates': [], 'junk': [],
              'moves': [], 'keep': []}
    sizes = {}
    for f in files:
        p = os.path.join(d, f)
        try:
            n = os.path.getsize(p)
        except OSError:
            continue
        if n >= BIG:
            report['big'].append({'file': f, 'mb': round(n / 1048576, 1)})
        if match(os.path.basename(f), JUNK):
            report['junk'].append(f)
        elif n > 0:
            sizes.setdefault(n, []).append(f)
    by_hash = {}
    for same in (v for v in sizes.values() if len(v) > 1):
        for f in same:
            by_hash.setdefault(sha(os.path.join(d, f)), []).append(f)
    report['duplicates'] = [sorted(v) for v in by_hash.values() if len(v) > 1]
    if not code:  # a code project keeps its structure; only junk is proposed
        for f in report['rootFiles']:
            t = target_for(f)
            if t and not f.startswith('.') and f not in report['junk']:
                report['moves'].append({'from': f, 'to': t + '/' + os.path.basename(f)})
    for f in report['junk']:
        report['moves'].append({'from': f, 'to': '.trash/' + f})
    return report


def print_report(r):
    print('Project: %s  (%d files, %s, %s)' % (r['dir'], r['files'], 'git' if r['git'] else 'NO git',
                                               'code project' if r['codeProject'] else 'study project'))
    for k, ok, fix in (('agentsMd', r['agentsMd'], 'create AGENTS.md (SKILL.md Rule 0)'),
                       ('git', r['git'], 'git init, then commit'),
                       ('gitignore', r['gitignore'], 'add .gitignore (exports/, media/ if large, .trash/)')):
        print('  %s %s%s' % ('ok ' if ok else 'MISSING', k, '' if ok else ' -> ' + fix))
    print('  loose files at the top: %d' % len(r['rootFiles']))
    for b in r['big']:
        print('  big file: %s (%s MB) -> keep out of git (.gitignore) or move to exports/' % (b['file'], b['mb']))
    for g in r['duplicates']:
        print('  same content: %s -> keep one (nothing is deleted automatically)' % ', '.join(g))
    if r['moves']:
        print('Proposed moves (%d):' % len(r['moves']))
        for m in r['moves']:
            print('  %s  ->  %s' % (m['from'], m['to']))
    else:
        print('No moves proposed.')


def apply(d, plan_path):
    with open(plan_path, encoding='utf-8') as f:
        plan = json.load(f)
    keep = set(plan.get('keep') or [])
    git = is_git(d)
    done = []
    for m in plan.get('moves') or []:
        src, dst = m['from'], m['to']
        if src in keep:
            continue
        for p in (src, dst):  # stay inside the project
            full = os.path.realpath(os.path.join(d, p))
            if not full.startswith(os.path.realpath(d) + os.sep):
                raise SystemExit('refused, outside the project: ' + p)
        s, t = os.path.join(d, src), os.path.join(d, dst)
        if not os.path.exists(s):
            print('skip (gone): ' + src)
            continue
        if os.path.exists(t):
            print('skip (target exists): ' + dst)
            continue
        os.makedirs(os.path.dirname(t), exist_ok=True)
        tracked = git and subprocess.run(['git', '-C', d, 'ls-files', '--error-unmatch', src],
                                         capture_output=True).returncode == 0
        if tracked:
            subprocess.run(['git', '-C', d, 'mv', src, dst], check=True)
        else:
            shutil.move(s, t)
        done.append({'from': src, 'to': dst})
    log = os.path.join(d, '.project-moves.json')
    hist = json.load(open(log, encoding='utf-8')) if os.path.isfile(log) else []
    hist.append({'time': int(time.time()), 'moves': done})
    with open(log, 'w', encoding='utf-8') as f:
        json.dump(hist, f, ensure_ascii=False, indent=1)
    print('moved %d files; undo with --undo' % len(done))
    return done


def undo(d):
    log = os.path.join(d, '.project-moves.json')
    hist = json.load(open(log, encoding='utf-8')) if os.path.isfile(log) else []
    if not hist:
        raise SystemExit('nothing to undo')
    last = hist.pop()
    git = is_git(d)
    for m in reversed(last['moves']):
        s, t = os.path.join(d, m['to']), os.path.join(d, m['from'])
        if not os.path.exists(s) or os.path.exists(t):
            print('skip: ' + m['to'])
            continue
        os.makedirs(os.path.dirname(t) or d, exist_ok=True)
        tracked = git and subprocess.run(['git', '-C', d, 'ls-files', '--error-unmatch', m['to']],
                                         capture_output=True).returncode == 0
        if tracked:
            subprocess.run(['git', '-C', d, 'mv', m['to'], m['from']], check=True)
        else:
            shutil.move(s, t)
    for m in last['moves']:  # drop folders the plan created and that are empty again
        p = os.path.dirname(os.path.join(d, m['to']))
        while os.path.realpath(p) != os.path.realpath(d) and os.path.isdir(p) and not os.listdir(p):
            os.rmdir(p)
            p = os.path.dirname(p)
    with open(log, 'w', encoding='utf-8') as f:
        json.dump(hist, f, ensure_ascii=False, indent=1)
    print('put back %d files' % len(last['moves']))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('dir', nargs='?', default='.')
    ap.add_argument('--apply', metavar='PLAN')
    ap.add_argument('--undo', action='store_true')
    ap.add_argument('--json', action='store_true', help='print the report as JSON')
    a = ap.parse_args(argv)
    if a.undo:
        undo(a.dir)
        return 0
    if a.apply:
        apply(a.dir, a.apply)
        return 0
    r = assess(a.dir)
    with open(os.path.join(a.dir, '.project-plan.json'), 'w', encoding='utf-8') as f:
        json.dump({'moves': r['moves'], 'keep': []}, f, ensure_ascii=False, indent=1)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print_report(r)
        print('Plan written to .project-plan.json — show it to the user; they may edit it or list files under "keep".')


if __name__ == '__main__':
    sys.exit(main())
