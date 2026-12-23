"""Print the database document that reports work on one card, so the open Worklight Lite page updates by itself.

    python3 -I card.py done <id> "<one line: what proves it>"
    python3 -I card.py open <id> "<one line: what is still left>"
    python3 -I card.py step <id> <number>           ticks one step
    python3 -I card.py step <id> <number> open      opens it again

Add --by check when "check" decides. The document is only printed. Claude writes it with the artifact tool.
"""
import datetime, json, os, re, sys

args = sys.argv[1:]
by = 'claude'
if '--by' in args:
    i = args.index('--by')
    by = args[i + 1]
    del args[i:i + 2]
if len(args) < 2 or args[0] not in ('done', 'open', 'step') or by not in ('claude', 'check'):
    sys.exit(__doc__)
home = os.path.expanduser(os.environ.get('WORKLIGHT_LITE_HOME', '~/.worklight-lite'))
with open(os.path.join(home, 'data.json'), encoding='utf-8') as f:
    data = json.load(f)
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
