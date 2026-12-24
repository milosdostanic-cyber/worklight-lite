"""The setup page and what happens with the answers.

    python3 -I onboard.py page                 ~/.worklight-lite/discovery.json -> out/onboarding.html
    python3 -I onboard.py save <answers file>  the text the user pasted -> config.json (setupDone stays false)
    python3 -I onboard.py finish [--skipped "Discord, Figma"]
                                               after the test: setupDone true, and prints the closing message
    python3 -I onboard.py page --discovery sample/discovery.json --home /tmp/demo      a page with made-up data

The answers name people, channels and repositories by the short ids of this page. Links always come from
discovery.json on this computer, never from the pasted text. Only the standard library is used.
"""
import argparse, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROLES = {'designer', 'pm', 'developer', 'qa', 'lead'}
WHO = ('developer', 'designer')
MUST = {'atlassian': 'Jira and Confluence', 'calendar': 'Google Calendar'}  # no brief without these
DISCORD = re.compile(r'https://discord\.com/channels/\d+/\d+/?')
FIGMA = re.compile(r'https://(www\.)?figma\.com/\S+')
GITHUB = re.compile(r'https://github\.com/[\w.-]+/[\w.-]+/?')


def stop(message):
    sys.exit(message)


def read(path, hint=''):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        stop(f'Missing {path}. {hint}')
    except ValueError as err:
        stop(f'{path} is not valid JSON: {err}')


def write(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
    os.replace(path + '.tmp', path)


def saved_picks(d, c):
    """A second setup starts from the saved answers."""
    for key in ('name', 'role', 'project', 'workDir'):
        d[key] = c.get(key) or d.get(key, '')
    src = c.get('sources', {})
    d['figma'], d['desktop'] = src.get('figmaFiles', []), bool(c.get('desktopButtons'))
    notes = src.get('meetingNotes') or []
    for t in d['tools']:
        if 'tools' in c:
            t['picked'] = t['id'] in c['tools']
        t['notesPicked'] = t['id'] in ([notes] if isinstance(notes, str) else notes)
    for item in d['jira']:
        item['picked'] = item['key'] in src.get('jiraProjects', [])
    for item in d['confluence']:
        item['picked'] = item['key'] in src.get('confluenceSpaces', [])

    def merge(found, old, same, take):
        for item in found:
            item['picked'] = False
        for o in old:
            hit = next((x for x in found if same(x, o)), None)
            if not hit:
                hit = {}
                found.append(hit)
            hit.update(take(o), picked=True)

    merge(d['team'], c.get('team', []), lambda x, o: x['name'].casefold() == o['name'].casefold(),
          lambda o: {'name': o['name'], 'role': o.get('role', ''), 'lead': bool(o.get('lead')), 'why': o.get('why', ''), 'dm': bool(o.get('readDm'))})
    merge(d['channels'], src.get('chatChannels', []), lambda x, o: x['url'] == o['url'] if x.get('url') and o.get('url') else x['name'].casefold() == o['name'].casefold(), lambda o: {'name': o['name'], 'url': o.get('url', '')})
    merge(d['repos'], c.get('repos', []), lambda x, o: x['name'] == o['name'],
          lambda o: {'name': o['name'], 'url': o.get('url', ''), 'path': o.get('path', ''), 'who': [w for w in o.get('changedBy', []) if w in WHO]})


def page(a, home):
    d = read(a.discovery or os.path.join(home, 'discovery.json'), 'Write it first, as onboarding.md says.')
    bad = []
    for key in ('tools', 'jira', 'confluence', 'team', 'channels', 'repos'):
        if not isinstance(d.setdefault(key, []), list):
            stop(f'"{key}" in discovery.json must be a list.')
    for key, fields in (('tools', ('id', 'name')), ('jira', ('key', 'name')), ('confluence', ('key', 'name')), ('team', ('name', 'why')), ('channels', ('name', 'url')), ('repos', ('name',))):
        for item in d[key]:
            bad += [f'{key}: {item.get("name") or item} has no "{f}"' for f in fields if not item.get(f)]
    for c in d['channels']:
        if c.get('url') and not DISCORD.fullmatch(c['url']):
            bad.append(f'channels: {c.get("name")} needs a link like https://discord.com/channels/123/456')
    ids = [t.get('id') for t in d['tools']]
    bad += [f'tools: "{i}" must be small letters and hyphens, and only once' for i in ids if not re.fullmatch(r'[a-z][a-z-]{1,30}', str(i)) or ids.count(i) > 1]
    bad += [f'tools: "{m}" is missing. Add it with "ok": false when it is not connected' for m in MUST if m not in ids]
    full = [p.get('name', '').casefold() for p in d['team']]
    bad += [f'team: {n} is there twice' for n in sorted({n for n in full if full.count(n) > 1})]
    if bad:
        stop('discovery.json needs work:\n' + '\n'.join(bad))
    # Direct messages are always the user's own pick. What Claude found is only a suggestion.
    for p in d['team']:
        p['suggest'], p['dm'] = bool(p.get('dm') or p.get('suggest')), False
    config = os.path.join(home, 'config.json')
    if not a.discovery and os.path.exists(config):
        old = read(config)
        if old.get('sources'):
            saved_picks(d, old)
    for t in d['tools']:
        t.setdefault('picked', bool(t.get('ok')))
    for r in d['repos']:
        r['who'] = [w for w in ([r['who']] if isinstance(r.get('who'), str) else r.get('who') or []) if w in WHO] or ['developer']
    d['setup'] = time.strftime('%Y%m%d%H%M%S')
    for key, letter in (('team', 'p'), ('channels', 'c'), ('repos', 'r')):
        for i, item in enumerate(d[key], 1):
            item['id'] = f'{letter}{i}'
    write(os.path.join(home, 'discovery.json'), d)
    with open(os.path.join(HERE, 'template.html'), encoding='utf-8') as f:
        brief = f.read()
    with open(os.path.join(HERE, 'onboarding.html'), encoding='utf-8') as f:
        html = f.read()
    style = re.search(r'<style>\n(.*?)</style>', brief, re.S).group(1)
    logo = re.search(r'<a class="logo".*?</a>', brief, re.S).group(0).replace('<a class="logo" href="#home"', '<span class="logo" role="img"').replace('</a>', '</span>')
    shown = {k: d[k] for k in ('setup', 'name', 'role', 'project', 'tools', 'jira', 'confluence', 'team', 'channels', 'repos', 'figma', 'workDir', 'desktop') if k in d}
    # "<" is escaped so that a name from a chat or a ticket can never close the script tag.
    data = json.dumps(shown, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    parts = {'/*STYLE*/': style, '<!--LOGO-->': logo, '/*SETUP*/': 'const SETUP = ' + data + ';'}
    html = re.sub('|'.join(re.escape(k) for k in parts), lambda m: parts[m.group(0)], html)
    out = os.path.join(home, 'out', 'onboarding.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'Built {out}: {sum(bool(t.get("ok")) for t in d["tools"])} of {len(d["tools"])} tools connected, {len(d["team"])} people, {len(d["channels"])} channels, {len(d["jira"])} Jira projects')


def save(a, home):
    with open(a.file, encoding='utf-8') as f:
        raw = f.read()
    if '{' not in raw:
        stop('No answers found in that text. Ask the user to press "Copy my answers" and paste again.')
    try:
        ans, _ = json.JSONDecoder().raw_decode(raw[raw.index('{'):])
    except ValueError:
        stop('The answers are cut off or changed. Ask the user to press "Copy my answers" and paste again.')
    d = read(os.path.join(home, 'discovery.json'), 'Run the setup from the start.')
    if ans.get('setup') != d.get('setup'):
        stop('These answers come from an older setup page. Ask the user to reload the page and copy again.')

    def text(v, size=120):
        return ' '.join(str(v or '').split())[:size]

    def found(key, ids, label):
        by = {x['id']: x for x in d[key]}
        lost = [i for i in ids if i not in by]
        if lost:
            stop(f'Unknown {label}: {", ".join(map(str, lost))}. Ask the user to copy the answers again.')
        return [by[i] for i in ids]

    bad = []
    if not text(ans.get('name')):
        bad.append('the name is missing')
    if ans.get('role') not in ROLES:
        bad.append('the role is missing')
    jira = [k for k in ans.get('jira', []) if k in {x['key'] for x in d['jira']}]
    if d['jira'] and not jira:
        bad.append('no Jira project is picked')
    known = {t['id']: t for t in d['tools']}
    tools, notes = ans.get('tools', []), ans.get('notes', [])
    if not isinstance(tools, list) or not isinstance(notes, list) or any(t not in known for t in tools + notes):
        stop('A tool in the answers is not on this page. Ask the user to copy the answers again.')
    tools = [t for t in known if t in tools or t in notes]  # a picked source of notes is a tool the brief reads
    figma = [u for u in ans.get('figma', []) if FIGMA.fullmatch(str(u))]
    bad += [f'not a Figma link: {text(u)}' for u in ans.get('figma', []) if u not in figma]
    repos = [u for u in ans.get('otherRepos', []) if GITHUB.fullmatch(str(u))]
    bad += [f'not a GitHub repository link: {text(u)}' for u in ans.get('otherRepos', []) if u not in repos]
    if bad:
        stop('The answers need work:\n' + '\n'.join(bad))

    old = {}
    if os.path.exists(os.path.join(home, 'config.json')):
        old = read(os.path.join(home, 'config.json'))
    links = {p['name'].casefold(): p.get('dm', '') for p in old.get('team', [])}
    team = []
    picks = ans.get('team', [])
    for p, pick in zip(found('team', [x.get('id') for x in picks], 'person'), picks):
        team.append({'name': p['name'], 'role': p.get('role', ''), 'lead': bool(pick.get('lead')), 'why': p.get('why', ''), 'readDm': bool(pick.get('dm'))})
    for p in ans.get('addedPeople', []):
        if text(p.get('name')):
            team.append({'name': text(p['name']), 'role': text(p.get('role')), 'lead': bool(p.get('lead')), 'why': 'Added by the user', 'readDm': bool(p.get('dm'))})
    for p in team:
        p['dm'] = links.get(p['name'].casefold(), '') if p['readDm'] else ''
    config = {
        **old, 'setupDone': False, 'name': text(ans['name']), 'role': ans['role'], 'project': text(ans.get('project')) or 'Hydra',
        'companyDomain': d.get('companyDomain') or old.get('companyDomain', ''), 'personalTools': d.get('personalTools') or old.get('personalTools', []),
        'workDir': text(ans.get('workDir'), 400) or '~', 'homeDir': a.home, 'claudePath': d.get('claudePath') or old.get('claudePath') or '~/.local/bin/claude',
        'desktopButtons': ans.get('desktop') is True, 'ticketBase': d.get('ticketBase') or old.get('ticketBase', ''), 'tools': tools, 'projects': jira, 'people': old.get('people', {}), 'team': team,
        'repos': [{'name': r['name'], 'url': r.get('url', ''), 'path': r.get('path', ''), 'changedBy': [w for w in WHO if w in (pick.get('who') or [])] or ['developer']}
                  for r, pick in zip(found('repos', [x.get('id') for x in ans.get('repos', [])], 'repository'), ans.get('repos', []))]
                 + [{'name': u.rstrip('/').split('/')[-1], 'url': u, 'path': '', 'changedBy': ['developer']} for u in repos],
        'sources': {**old.get('sources', {}), 'jiraProjects': jira, 'confluenceSpaces': [k for k in ans.get('confluence', []) if k in {x['key'] for x in d['confluence']}],
                    'chatChannels': [{'name': c['name'], 'url': c['url']} for c in found('channels', ans.get('channels', []), 'channel')]
                                    + [{'name': text(n, 80), 'url': ''} for n in ans.get('otherChannels', []) if text(n)],
                    'figmaFiles': figma, 'meetingNotes': notes, 'calendar': 'primary', 'notesFile': old.get('sources', {}).get('notesFile', '')},
    }
    write(os.path.join(home, 'config.json'), config)
    print(f'Saved the answers of {config["name"]} to {os.path.join(home, "config.json")}. Setup is not finished yet.')
    todo = [f'Help the user connect {known[t]["name"]}, then look up what it adds' for t in tools if not known[t].get('ok')]
    todo += [f'Ask the user: {MUST[m]} is not picked, and there is no brief without it' for m in MUST if m not in tools]
    if 'atlassian' in tools and not jira:
        todo.append('Find the Jira projects, ask which ones to read, and write projects and sources.jiraProjects')
    todo += [f'Find the direct message link of {p["name"]} and write it in team[].dm' for p in team if p['readDm'] and not p['dm']]
    todo += [f'Find the channel "{c["name"]}" on the server and write its link' for c in config['sources']['chatChannels'] if not c['url']]
    if 'discord' in tools and not any(p['readDm'] for p in team):
        print('No direct messages are picked, so Claude opens none.')
    if not any(p['lead'] for p in team):
        todo.append('No team lead is marked. Ask the user if that is right')
    print('\n'.join(['Still to do:'] + ['- ' + t for t in todo] if todo else ['Nothing is missing. Test the sources, then run finish.']))


def finish(a, home):
    path = os.path.join(home, 'config.json')
    c = read(path, 'Run save first.')
    src = c['sources']
    for link in [p['dm'] for p in c['team'] if p.get('dm')] + [x['url'] for x in src['chatChannels'] if x['url']]:
        if not re.fullmatch(r'https://discord\.com/channels/(@me|\d+)/\d+/?', link):
            stop(f'Not a Discord link: {link}')
    skipped = [x.strip().casefold() for x in a.skipped.split(',') if x.strip()]
    lost = [MUST[m] for m in MUST if m not in c.get('tools', []) or any(s in MUST[m].casefold() for s in skipped)]
    if lost or not src.get('jiraProjects'):
        stop('Not ready: ' + ', '.join(lost or ['no Jira project']) + '. There is no brief without it.')
    c['setupDone'] = True
    write(path, c)
    dms = sorted((p for p in c['team'] if p.get('dm')), key=lambda p: not p['lead'])
    chans = [x['name'] for x in src['chatChannels'] if x['url']]
    more = ['Jira ' + ', '.join(src['jiraProjects'])] + (['Confluence'] if src['confluenceSpaces'] else []) + ['Google Calendar']
    more += [{'granola': 'Granola', 'drive': 'Google Drive'}.get(n, n.replace('-', ' ').title()) for n in src['meetingNotes']]
    more += (['Figma'] if src['figmaFiles'] else []) + (['GitHub'] if c.get('repos') else [])
    more = [x for x in more if x.split()[0].casefold() not in skipped]
    lines = [f'**Worklight Lite is ready, {c["name"].split()[0]}.**', '', 'I follow:',
             '- Direct messages: ' + (', '.join(p['name'] + (' (lead)' if p['lead'] else '') for p in dms) or 'none'),
             '- Channels: ' + (', '.join('#' + n for n in chans) or 'none'), '- Other sources: ' + ', '.join(more)]
    if a.skipped:
        lines.append(f'- Not connected yet: {a.skipped}')
    lines += ['', '**Every morning:** open a new session in Claude Code and type `/worklight-lite`. It takes about 15 minutes, because Claude reads every source. The link to your private page stays the same.', '',
              '**Later in the day:** type `/worklight-lite refresh`. It reads only what is new. Then reload the page.', '',
              'Other commands:', '- `/worklight-lite add <text or file>` adds a task or the notes of a meeting', '- `/worklight-lite list` shows today\'s cards',
              '- `/worklight-lite start <id>` starts work on a card', '- `/worklight-lite check <id>` checks if a card is done',
              '- `/worklight-lite setup` changes your team, direct messages, channels or tools']
    print('\n'.join(lines))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=('page', 'save', 'finish'))
    p.add_argument('file', nargs='?')
    p.add_argument('--home', default=os.environ.get('WORKLIGHT_LITE_HOME', '~/.worklight-lite'))
    p.add_argument('--discovery')
    p.add_argument('--skipped', default='')
    a = p.parse_args()
    home = os.path.abspath(os.path.expanduser(a.home))
    if a.mode == 'save' and not a.file:
        stop('Give the file with the pasted answers.')
    {'page': page, 'save': save, 'finish': finish}[a.mode](a, home)


if __name__ == '__main__':
    main()
