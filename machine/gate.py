#!/usr/bin/env python3
"""The gate. It runs on GitHub, never on anybody's computer: reads the open issues called "memory: <niche>", tests every
packet, adds what passes, forgets what is old, writes memory/ again and answers. Text from an issue is only ever parsed as
JSON and compared with rules.json: it is never run, never put in a shell, never printed back."""
import collections, datetime, glob, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'skills', 'viral-memory', 'scripts'))
import vm

R = vm.load_rules()
L = R['limits']
MEM = os.environ.get('VM_MEMORY') or os.path.join(ROOT, 'memory')


def empty():
    return {'format': 1, 'updated': None, 'posts': [], 'results': {s: {} for s in vm.SLOTS}, 'uses': {s: {} for s in vm.SLOTS}, 'genes': {}}


def path(n):
    return os.path.join(MEM, 'niches', n + '.json')


def load(n):
    return vm.load_json(path(n)) if os.path.exists(path(n)) else empty()


def dump(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = json.dumps(d, separators=(',', ':'), sort_keys=True)
    # one post a line: small, and a person can still read what changed
    s = s.replace('},{"age"', '},\n{"age"').replace('"posts":[', '"posts":[\n')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s + '\n')


# ---------------------------------------------------------------- learn
def merge(N, p, who, trusted, today, exists=lambda post: True):
    """Adds one packet that has passed the test. who: a short code of the account. Gives back how many were new, seen again, refused."""
    C = collections.Counter()
    at = {r['post']: r for r in N['posts']}
    for r in p.get('posts', []):
        o = at.get(r['post'])
        if r.get('gone'):
            if o and who not in o.get('no', []):
                o['no'] = (o.get('no', []) + [who])[-6:]
                C['gone'] += 1
                if trusted or len(o['no']) >= 2 and len(o['no']) >= len(o['by']):
                    N['posts'].remove(o)
                    del at[r['post']]
            continue
        if not o:
            if not exists(r['post']):
                C['missing'] += 1
                continue
            r = {k: v for k, v in r.items() if v is not None}
            r['by'] = [who]
            if trusted:
                r['sure'] = True
            N['posts'].append(r)
            at[r['post']] = r
            C['new'] += 1
            continue
        both = [s for s in vm.SLOTS if s in o['genes'] and s in r['genes']]
        same = sum(o['genes'][s] == r['genes'][s] for s in both)
        near = o['of'] == r['of'] and r['count'] >= o['count'] * .8
        if trusted:  # a keeper has looked again: what they say replaces what was there
            o.update({k: v for k, v in r.items() if v is not None})
            o['sure'], o['by'] = True, ([x for x in o['by'] if x != who] + [who])[-6:]
            o.pop('no', None)
            C['seen again'] += 1
        elif who in o['by']:
            if near:  # the same person comes back with a newer number
                o.update(seen=max(o['seen'], r['seen']), count=max(o['count'], r['count']), age=max(o['age'], r['age']))
                C['again'] += 1
            else:
                C['differs'] += 1
        elif near and same * 5 >= len(both) * 3:
            o['by'] = (o['by'] + [who])[-6:]
            o.update(seen=max(o['seen'], r['seen']), count=max(o['count'], r['count']), age=max(o['age'], r['age']))
            for k in ('usual', 'sends', 'comments', 'named', 'beats', 'why'):
                if r.get(k) is not None and o.get(k) is None:
                    o[k] = r[k]
            o['genes'] = dict(r['genes'], **o['genes'])
            C['seen again'] += 1
        else:
            o['no'] = [x for x in o.get('no', []) if x != who][-5:] + [who]
            C['differs'] += 1
            if len(o['no']) > len(o['by']) and not o.get('sure'):
                N['posts'].remove(o)
                del at[r['post']]
    for r in p.get('results', []):  # a film made with these genes, and how it did: worth more than a post chosen because it was a hit
        i = 0 if r['ratio'] >= 1.5 else 1 if r['ratio'] < .8 else None
        C['results'] += 1
        for s, v in r['genes'].items():
            c = N['results'][s].setdefault(v, [0, 0])
            if i is not None:
                c[i] = round(c[i] + (1.5 if trusted else .75), 2)
    for g in p.get('used', []):
        C['used'] += 1
        for s in vm.SLOTS:
            N['uses'][s][g[s]] = round(N['uses'][s].get(g[s], 0) + 1, 2)
    return C


# ---------------------------------------------------------------- forget
def prune(N, today, days=0):
    """The memory stays small. In each cell (opening x engine) only the best stay, so that one fashion cannot fill the whole niche."""
    keep, cell, count = [], collections.Counter(), collections.Counter()
    power = lambda r: vm.weight(r, R, today) * (1 + abs(vm.math.log2(vm.ratio(r) or 3)))
    rows = sorted(N['posts'], key=lambda r: (-power(r), r['post']))
    old = lambda r: (today - vm.as_day(r['seen'])).days > L['too_old']
    best = [r['post'] for r in rows if old(r) and len(r['by']) >= 3 and (vm.ratio(r) or 0) >= 10][:L['classics']]
    for r in rows:
        v = vm.verdict(r, R)
        k = (v, r['genes']['opening'], r['genes']['engine'])
        most = L['keep_hits'] if v == 'hit' else L['keep_misses'] if v == 'miss' else 6
        if old(r) and r['post'] not in best or cell[k] >= L['a_cell'] or count[v] >= most:
            continue
        if v != 'hit':
            r.pop('beats', None)
        cell[k] += 1
        count[v] += 1
        keep.append(r)
    N['posts'] = keep
    for part, half in (('uses', 15), ('results', 60)):
        for s in vm.SLOTS:
            for v in list(N[part][s]):
                c, f = N[part][s][v], .5 ** (days / half)
                c = [round(x * f, 2) for x in c] if isinstance(c, list) else round(c * f, 2)
                if (sum(c) if isinstance(c, list) else c) < .1:
                    del N[part][s][v]
                else:
                    N[part][s][v] = c
    N['genes'] = vm.add_up(N['posts'], N['results'], R, today)
    while len(json.dumps(N, separators=(',', ':'))) > L['bytes'] and N['posts']:
        N['posts'].pop()
    return N


def index(today, day_done, ask=1):
    I, people = {'format': 1, 'updated': today.isoformat(), 'cleaned': day_done, 'ask': ask, 'niches': {}}, set()
    for n in R['niches']:
        if os.path.exists(path(n)):
            N = load(n)
            v = collections.Counter(vm.verdict(r, R) for r in N['posts'])
            people |= {w for r in N['posts'] for w in r['by']}
            I['niches'][n] = {'updated': N['updated'], 'hits': v['hit'], 'misses': v['miss'], 'sure': sum(vm.sure(r) for r in N['posts'])}
    I['people'] = len(people)
    return I


def thermostat(ask, a_day, waiting):
    """GitHub digests some thousands of packets a day. With more people than that, the memory asks only a part of them."""
    if a_day > 3000 or waiting >= 100:
        return max(.02, round(ask / 2, 3))
    return min(1, round(ask * 1.5, 3)) if a_day < 1500 and waiting < 30 else ask


def board(I):
    """memory/README.md: the same numbers for people."""
    out = ['# What the memory knows now', '', 'Written by the machine on %s. Accounts that have given to it: %d. **Held** = at least 3 times what its author usually has.' % (I['updated'], I['people']), '',
           '| Niche | Held | Did not | Sure | Opening that holds most | What keeps them there | Last news |', '|---|---|---|---|---|---|---|']
    none = []
    for n in sorted(R['niches'], key=lambda n: (-(I['niches'].get(n) or {}).get('hits', 0), n)):
        k = I['niches'].get(n)
        if not k or not k['hits'] + k['misses']:
            none.append('`%s`' % n)
            continue
        N, best = load(n), []
        for s in ('opening', 'engine'):
            T, b = N['genes'].get(s, {}), vm.base(N['genes'])
            top = sorted(((2 * b + c[0]) / (2 + c[0] + c[1]), v, c) for v, c in T.items() if c[0])
            best.append('%s (%s)' % (top[-1][1], vm.mood(top[-1][2])) if top else '')
        out.append('| [%s](niches/%s.json) | %d | %d | %d | %s | %s | %s |' % (n, n, k['hits'], k['misses'], k['sure'], best[0], best[1], k['updated']))
    if none:
        out += ['', '**Still empty, be the first:** ' + ', '.join(none)]
    return '\n'.join(out + ['', '*Sure* = confirmed by a second account or by a keeper of this repository.', '', 'These numbers say what held strangers before. They do not promise anything about the next video.', ''])


# ---------------------------------------------------------------- GitHub
def api(method, url, body=None):
    q = urllib.request.Request('https://api.github.com' + url, method=method, data=json.dumps(body).encode() if body is not None else None,
                               headers={'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': 'application/vnd.github+json', 'User-Agent': 'viral-memory'})
    with urllib.request.urlopen(q, timeout=30) as f:
        return json.loads(f.read().decode() or 'null')


def on_youtube(post):
    """The one platform that answers without an account. No answer is not a no."""
    if not post.startswith('yt:'):
        return True
    try:
        urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=' + post[3:], headers={'User-Agent': 'viral-memory'}), timeout=10).close()
        return True
    except urllib.error.HTTPError as e:
        return e.code not in (400, 404)
    except Exception:
        return True


def packet(text):
    text = text or ''
    if len(text) > 20000 or '{' not in text:
        return None
    try:
        return json.loads(text[text.index('{'):text.rindex('}') + 1])
    except (ValueError, RecursionError):
        return None


def work(issues, trusted_ids, ledger, today, exists):
    """[(number, answer)] and the niches that changed. No network in here except exists: this is what test.py tests."""
    answers, changed, N = [], set(), {}
    for q in issues:
        p = packet(q['body'])
        try:
            E = vm.check_packet(p, R, today) if p is not None else ['no packet was found: the text must be the JSON that "check" accepted']
        except Exception:  # one strange issue must not stop the others
            E = ['it could not be read']
        who = hashlib.sha256(('vm:%d' % q['user']).encode()).hexdigest()[:8]
        trusted = q['user'] in trusted_ids
        if not trusted and (today - q['since']).days < L['account_days']:
            E = ['this account is younger than %d days: that keeps out accounts made to fill the memory' % L['account_days']]
        elif not trusted and ledger.get(who, 0) >= L['packets_a_day']:
            E = ['%d packets a day for each account: come back tomorrow' % L['packets_a_day']]
        if E:
            answers.append((q['number'], 'Not added.\n' + '\n'.join('- ' + e for e in E[:12]) + '\n\nRepair it, test it with `check`, and open a new one.'))
            continue
        n = p['niche']
        N[n] = N.get(n) or load(n)
        for part in ('results', 'used'):  # once a day for each account: nobody can push a gene alone
            if p.get(part) and not trusted and ledger.get(part[0] + who):
                p[part] = []
            elif p.get(part):
                ledger[part[0] + who] = 1
        C = merge(N[n], p, who, trusted, today, exists)
        ledger[who] = ledger.get(who, 0) + 1
        N[n]['updated'] = today.isoformat()
        changed.add(n)
        words = {'new': 'new', 'seen again': 'seen again and now more sure', 'again': 'brought up to date', 'differs': 'read in another way: noted, not added', 'gone': 'no longer online, noted', 'missing': 'not found on the platform', 'results': 'results of a film', 'used': 'recipes used'}
        answers.append((q['number'], 'Thank you. The memory of **%s** has learnt from this: %s.\n\nA post counts in full when a second account has seen it too.' % (n, ', '.join('%d %s' % (C[k], words[k]) for k in words if C[k]) or 'nothing new')))
    return answers, changed, N


def main():
    today = datetime.datetime.now(datetime.timezone.utc).date()
    repo = os.environ['GITHUB_REPOSITORY']
    ip, lp = os.path.join(MEM, 'index.json'), os.path.join(MEM, 'ledger.json')
    before = vm.load_json(ip) if os.path.exists(ip) else {}
    led = vm.load_json(lp) if os.path.exists(lp) else {}
    ledger = led.get('packets', {}) if led.get('day') == today.isoformat() else {}
    trusted_ids = set(vm.load_json(os.path.join(ROOT, 'machine', 'keepers.json'))['ids'])
    issues, born = [], {}
    for page in (1, 2):
        got = api('GET', '/repos/%s/issues?state=open&sort=created&direction=asc&per_page=100&page=%d' % (repo, page))
        for q in got:
            if 'pull_request' in q or not q['title'].lower().startswith('memory:') or len(issues) >= 120:
                continue
            u = q['user']['id']
            if u not in born:
                try:
                    born[u] = datetime.datetime.strptime(api('GET', '/user/%d' % u)['created_at'][:10], '%Y-%m-%d').date()
                except Exception:
                    born[u] = today
            issues.append({'number': q['number'], 'user': u, 'since': born[u], 'body': q['body']})
        if len(got) < 100:
            break
    box = sorted(glob.glob(os.path.join(ROOT, 'inbox', '*.json')))  # only who can write in this repository can put a file here; the test is the same
    for p in box:
        with open(p, encoding='utf-8-sig') as f:
            issues.append({'number': None, 'user': min(trusted_ids), 'since': datetime.date(2000, 1, 1), 'body': f.read()})
        os.remove(p)
    answers, changed, N = work(issues, trusted_ids, ledger, today, on_youtube)
    last = vm.as_day(before.get('cleaned'))
    days = (today - last).days if last else 0
    clean = not last or days > 0
    for n in R['niches']:  # once a day all of them are weighed again; otherwise only those that changed
        if n in N or clean and os.path.exists(path(n)):
            d = prune(N.get(n) or load(n), today, days if clean else 0)
            dump(path(n), d)
    if changed or clean or box:
        ask = before.get('ask', 1)
        if clean and last or len(issues) >= 100:
            ask = thermostat(ask, sum(v for k, v in led.get('packets', {}).items() if len(k) == 8) / max(1, days), len(issues))
        I = index(today, today.isoformat(), ask)
        dump(ip, I)
        with open(os.path.join(MEM, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(board(I))
        dump(lp, {'day': today.isoformat(), 'packets': ledger})
        run = lambda *c: subprocess.run(c, cwd=ROOT, check=True)
        run('git', 'config', 'user.name', 'github-actions[bot]')
        run('git', 'config', 'user.email', '41898282+github-actions[bot]@users.noreply.github.com')
        run('git', 'add', '-A', 'memory', *(['inbox'] if box else []))
        if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=ROOT).returncode:
            run('git', 'commit', '-q', '-m', 'The memory learns: ' + ', '.join(sorted(changed)) if changed else 'The memory is weighed again')
            for i in range(3):
                if subprocess.run(['git', 'push', '-q'], cwd=ROOT).returncode == 0:
                    break
                run('git', 'pull', '-q', '--rebase')
            else:
                sys.exit('not pushed: the issues stay open and the next run takes them')
    for number, text in answers:  # answered only when what they say is true
        good = not text.startswith('Not added')
        if number is None:
            print('inbox: ' + text.split('\n\n')[0])
            continue
        try:
            if not good or len(issues) <= 40:  # many in the queue: those that entered are only closed
                api('POST', '/repos/%s/issues/%d/comments' % (repo, number), {'body': text})
            api('PATCH', '/repos/%s/issues/%d' % (repo, number), {'state': 'closed', 'state_reason': 'completed' if good else 'not_planned'})
        except urllib.error.HTTPError as e:
            print('GitHub asks to slow down (%d): the rest is answered by the next run' % e.code)
            break
        time.sleep(1)
    print('%d packets read, %s changed, cleaned: %s' % (len(issues), ', '.join(sorted(changed)) or 'nothing', clean))


if __name__ == '__main__':
    main()
