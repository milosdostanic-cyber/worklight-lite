"""Print the database document that reports work on one card, so the open Worklight Lite page updates by itself.

    python3 -I card.py done <id> "<one line: what proves it>"
    python3 -I card.py open <id> "<one line: what is still left>"
    python3 -I card.py step <id> <number>           ticks one step
    python3 -I card.py step <id> <number> open      opens it again

Add --by check when "check" decides. The document is only printed. Claude writes it with the artifact tool.

These change the files in ~/.worklight-lite. Run build.py after them:

    python3 -I card.py add <file.json> <list>       puts one card in top, week, decisions, checks or later
    python3 -I card.py notes "<meeting>" <date>     the notes of this meeting are in, so stop asking for them
    python3 -I card.py added                        shows the cards the user added
    python3 -I card.py drop <id>                    forgets an added card, when it is finished
"""
import datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LISTS = ('top', 'week', 'decisions', 'checks', 'later')
args = sys.argv[1:]
by = 'claude'
if '--by' in args:
    i = args.index('--by')
    by = args[i + 1]
    del args[i:i + 2]
if not args or len(args) < {'added': 1, 'add': 3, 'notes': 3}.get(args[0], 2) or args[0] not in ('done', 'open', 'step', 'add', 'notes', 'added', 'drop') or by not in ('claude', 'check'):
    sys.exit(__doc__)
home = os.path.expanduser(os.environ.get('WORKLIGHT_LITE_HOME', '~/.worklight-lite'))
with open(os.path.join(home, 'data.json'), encoding='utf-8') as f:
    data = json.load(f)


def save(name, value):
    path = os.path.join(home, name)
    with open(path + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=1)
    os.replace(path + '.tmp', path)


if args[0] in ('add', 'notes', 'added', 'drop'):
    sys.dont_write_bytecode = True
    sys.path.insert(0, HERE)
    from build import check, same_meeting
    store = {'cards': [], 'meetings': []}
    if os.path.exists(os.path.join(home, 'added.json')):
        with open(os.path.join(home, 'added.json'), encoding='utf-8') as f:
            store.update(json.load(f))
    if args[0] == 'added':
        print('\n'.join(f'{x["card"]["id"]} | {x["list"]} | {x["card"]["title"]}' for x in store['cards']) or 'No added cards.')
    elif args[0] == 'drop':
        left = [x for x in store['cards'] if x['card']['id'] != args[1]]
        if len(left) == len(store['cards']):
            sys.exit(f'No added card "{args[1]}".')
        store['cards'] = left
        save('added.json', store)
        print(f'Forgot {args[1]}.')
    elif args[0] == 'notes':
        meeting = {'title': args[1], 'date': args[2]}
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', args[2]):
            sys.exit('The date must look like 2026-01-15.')
        if not any(same_meeting(m, meeting) for m in store['meetings']):
            store['meetings'].append(meeting)
        data['noNotes'] = [m for m in data.get('noNotes', []) if not same_meeting(m, meeting)]
        save('added.json', store)
        save('data.json', data)
        print(f'The notes of "{args[1]}" are in.')
    else:
        if args[2] not in LISTS:
            sys.exit('Pick one list: ' + ', '.join(LISTS) + '.')
        with open(args[1], encoding='utf-8') as f:
            new = {**json.load(f), 'added': True}
        data[args[2]].append(new)
        problems = check(data)
        if problems:
            sys.exit('The card needs work:\n' + '\n'.join(problems))
        store['cards'].append({'list': args[2], 'date': data['iso'], 'card': new})
        save('added.json', store)
        save('data.json', data)
        print(f'Added {new["id"]} to {args[2]}. Run build.py and publish the page.')
    sys.exit()

mode, cid = args[:2]
tabs = {'dec': 'decisions', 'chk': 'checks', 'lat': 'later'}
tab = next((k for k, v in tabs.items() if any(x['id'] == cid for x in data.get(v, []))), None)
card = next((x for x in data['top'] + data['week'] + (data[tabs[tab]] if tab else []) if x['id'] == cid), None)
if not card:
    sys.exit(f'No card "{cid}" in today\'s data ({data["iso"]}).')
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')


def show(path, doc):
    print(json.dumps({'path': path, 'data': doc}, ensure_ascii=False, indent=2))


def step_key(text):
    """The same short hash as in template.html, so the tick lands on the right step."""
    h = 5381
    for ch in text:
        h = ((h * 33) ^ ord(ch)) & 0xffffffff
    out = ''
    while True:
        h, r = divmod(h, 36)
        out = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + out
        if not h:
            return out


if mode == 'step':
    steps = card.get('next') or card.get('steps') or []
    if len(args) < 3 or not args[2].isdigit() or not 1 <= int(args[2]) <= len(steps):
        sys.exit(f'"{cid}" has {len(steps)} steps. Give a number from 1.')
    item = steps[int(args[2]) - 1]
    text = item if isinstance(item, str) else item['text']
    show(f'steps/{cid}--{step_key(text)}', {'card': cid, 'text': text, 'done': args[3:4] != ['open'], 'by': by, 'at': now})
else:
    short = args[2] if len(args) > 2 else ''
    key = f'{data["iso"]}-{cid}'
    refs = sorted(set(re.findall(r'\b[A-Z][A-Z0-9]{1,9}-\d+\b', json.dumps([card.get(k) for k in ('title', 'why', 'detail', 'what', 'basis', 'link')]))))
    doc = {'key': key, 'task': cid, 'title': card['title'], 'refs': refs, 'done': mode == 'done', 'by': by, 'at': now, 'short': short, 'note': short}
    if tab:
        doc.update(kind='context', tab=tab, item={k: card[k] for k in ('title', 'what', 'you', 'more', 'when', 'who', 'link') if k in card})
    show('done/' + key, doc)
