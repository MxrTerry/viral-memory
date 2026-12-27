#!/usr/bin/env python3
"""Viral Memory, the tool for Mac and Linux (Windows: vm.ps1, same words). Python 3.8 or newer, nothing to install.

  niches                               every niche and how much is known about it
  show   -Niche food-cooking           what holds people there now, in twenty lines
  draw   -Niche food-cooking           a recipe nobody else has: -Mode safe|fresh|wild, -Out folder, -Seed 7
  job    -Niche food-cooking           the one small thing the memory needs from you
  check  -File packet.json             would the memory accept it?
  share  -File packet.json             the links that offer it; with -Send it is sent by gh, if the user agreed
  settings [-Share always|ask|never]   what the user decided

VM_REPO=owner/name reads another memory. VM_OFFLINE=1 stays off the network."""
import argparse, datetime, json, math, os, random, re, subprocess, sys, tempfile, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(os.environ.get('VM_HOME') or os.path.expanduser('~'), '.viral-memory')
SLOTS = ['opening', 'engine', 'pace', 'letters', 'sound', 'camera', 'ending']
ROW = {'post', 'topic', 'seen', 'age', 'of', 'count', 'usual', 'sends', 'comments', 'seconds', 'depth', 'genes', 'named', 'proof', 'beats', 'why', 'gone'}
KEPT = {'by', 'no', 'sure'}
SILENT = 'no usual number, or between .8 and 3 times it, or too few views, or a miss younger than 7 days. Leave it out'


def load_json(path):
    with open(path, encoding='utf-8-sig') as f:
        return json.load(f)


def load_rules():
    for p in (os.path.join(HERE, '..', 'rules.json'), os.path.join(HERE, '..', 'library', 'vm-rules.json')):
        if os.path.exists(p):
            return load_json(p)
    sys.exit('rules.json is missing: download the skill again')


# ---------------------------------------------------------------- what may enter, and what may be read
def number(v, low, high, whole=True):
    return (isinstance(v, int) if whole else isinstance(v, (int, float))) and not isinstance(v, bool) and math.isfinite(v) and low <= v <= high


def check_text(s, most, R):
    T = R['text']
    if not isinstance(s, str) or not 3 <= len(s) <= most:
        return 'must be 3 to %d characters' % most
    if not re.match(T['allowed'], s) or '\n' in s:
        return 'holds a character that is not allowed: plain English letters, numbers and . , : ; ( ) % + ! ? - only'
    m = re.search(T['forbidden'], s)
    if m:
        return 'holds "%s", which is not allowed: say what is seen, call any product "the tool"' % m.group(0).lower()
    return ''


def check_genes(g, R, need='all'):
    """need: all seven; most, what somebody saw of a post (five with opening and engine, the others left out when not known); any"""
    if not isinstance(g, dict):
        return 'genes: must be a list of names and values'
    for k in g:
        if k not in SLOTS or not isinstance(g[k], str) or g[k] not in R['genes'][k]:
            return 'genes: %s is not in rules.json' % (k if k in SLOTS else 'a name')
    if need == 'all' and len(g) != 7:
        return 'genes: all seven are needed'
    if need == 'most' and (len(g) < 5 or 'opening' not in g or 'engine' not in g):
        return 'genes: five at least, opening and engine among them; leave out what you did not see or hear'
    return ''


def as_day(s):
    try:
        return datetime.datetime.strptime(s, '%Y-%m-%d').date() if isinstance(s, str) and len(s) == 10 else None
    except ValueError:
        return None


def born(post):
    """The day a post was published is written in its own code (not on YouTube): an invented code gives itself away."""
    k, i = post.split(':', 1)
    if k == 'ig':
        n = 0
        for c in i[:11]:
            n = n * 64 + 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'.index(c)
        s = ((n >> 23) + 1314220021721) / 1000
    elif k in ('tt', 'x'):
        s = int(i) >> 32 if k == 'tt' else ((int(i) >> 22) + 1288834974657) / 1000
    else:
        return None
    return (datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=min(s, 2 ** 33))).date()


def check_row(r, R, today, kept=False):
    """Every reason why a row about one post cannot stay. The same test runs on the server and in every reader."""
    E, L = [], R['limits']
    if not isinstance(r, dict):
        return ['must be an object']
    if set(r) - ROW - (KEPT if kept else set()):
        E.append('holds a field that does not exist')
    m = re.match(r'^(ig|yt|tt|x):(.+)$', r['post']) if isinstance(r.get('post'), str) else None
    if not m or not re.match(R['platforms'][m.group(1)]['id'], m.group(2)):
        E.append('post: write ig:CODE, yt:CODE, tt:NUMBER or x:NUMBER')
    day = as_day(r.get('seen'))
    if not day:
        E.append('seen: a date such as 2026-12-27')
    elif not kept and not -1 <= (today - day).days <= 14:
        E.append('seen: must be one of the last 14 days')
    if r.get('gone') is True and not kept:
        return E
    if not isinstance(r.get('topic'), str) or not re.match(R['text']['topic'], r['topic']):
        E.append('topic: one short word, small letters')
    if not number(r.get('age'), 0, 4000):
        E.append('age: days since it was published')
    elif day and not any(e.startswith('post:') for e in E) and born(r['post']) and abs((day - born(r['post'])).days - r['age']) > 2:
        E.append('age: its code says it was published on %s' % born(r['post']))
    if r.get('of') not in ('views', 'likes'):
        E.append('of: views or likes')
    if not number(r.get('count'), 1, 6 * 10 ** 9):
        E.append('count: a whole number')
    if r.get('usual') is not None and not number(r['usual'], 1, 6 * 10 ** 9):
        E.append('usual: the middle value of the last twelve posts of the author, or null')
    elif r.get('usual') and number(r.get('count'), 1, 6 * 10 ** 9) and r['count'] / r['usual'] > 5000:
        E.append('usual: more than 5000 times less than count, read it again')
    for k in ('sends', 'comments'):
        if r.get(k) is not None and not number(r[k], 0, 10 ** 9):
            E.append(k + ': a whole number or null')
        elif r.get(k) and r.get('of') == 'views' and number(r.get('count'), 1, 6 * 10 ** 9) and r[k] > r['count']:
            E.append(k + ': more than the views')
    if not number(r.get('seconds'), 1, 1200, False):
        E.append('seconds: length of the video')
    if r.get('depth') not in ('looked', 'watched', 'measured'):
        E.append('depth: looked, watched or measured')
    if r.get('named') is not None and not number(r['named'], 0, 1200, False):
        E.append('named: a second or null')
    if r.get('proof') is not None and not isinstance(r['proof'], bool):
        E.append('proof: true, false or null')
    if r.get('genes') is not None or not kept:
        e = check_genes(r.get('genes'), R, 'most')
        if e:
            E.append(e)
    if r.get('why') is not None:
        e = check_text(r['why'], R['text']['why'], R)
        if e:
            E.append('why: ' + e)
    b = r.get('beats')
    if b is not None:
        if not isinstance(b, list) or not L['beats_min'] <= len(b) <= L['beats_max']:
            E.append('beats: %d to %d of them' % (L['beats_min'], L['beats_max']))
        else:
            last = -1
            for i, x in enumerate(b):
                if not isinstance(x, list) or len(x) != 2 or not number(x[0], 0, 1200, False) or x[0] <= last:
                    E.append('beats %d: [second, what is seen], in order' % (i + 1))
                    break
                last = x[0]
                e = check_text(x[1], R['text']['beat'], R)
                if e:
                    E.append('beats %d: %s' % (i + 1, e))
    return E


def check_packet(p, R, today):
    E, L = [], R['limits']
    if not isinstance(p, dict) or p.get('format') != 1:
        return ['format: must be 1']
    if set(p) - {'format', 'niche', 'posts', 'results', 'used'}:
        E.append('holds a field that does not exist')
    if not isinstance(p.get('niche'), str) or p['niche'] not in R['niches']:
        E.append('niche: not in rules.json')
    posts, res, used = p.get('posts', []), p.get('results', []), p.get('used', [])
    if not all(isinstance(q, list) for q in (posts, res, used)) or not posts and not res and not used:
        return E + ['there is nothing in it']
    if len(posts) > L['posts'] or len(res) > 2 or len(used) > 3:
        E.append('too long: %d posts, 2 results and 3 used at most' % L['posts'])
    for i, r in enumerate(posts[:L['posts']]):
        E += ['post %d, %s' % (i + 1, e) for e in check_row(r, R, today)]
    keys = [r.get('post') for r in posts if isinstance(r, dict)]
    if len([k for k in keys if isinstance(k, str)]) != len(set(k for k in keys if isinstance(k, str))):
        E.append('the same post twice')
    for i, r in enumerate(res[:2]):
        ok = isinstance(r, dict) and not set(r) - {'genes', 'ratio', 'days', 'platform'} and not check_genes(r.get('genes'), R, 'any') and r.get('genes')
        if not ok or not number(r.get('ratio'), 0, 1000, False) or not number(r.get('days'), 3, 90) or not isinstance(r.get('platform'), str) or r['platform'] not in R['platforms']:
            E.append('result %d: genes, ratio, days (3 to 90), platform' % (i + 1))
    for i, g in enumerate(used[:3]):
        if check_genes(g, R):
            E.append('used %d: the seven genes' % (i + 1))
    return E


# ---------------------------------------------------------------- what the numbers say
def ratio(r):
    return r['count'] / r['usual'] if r.get('usual') else None


def verdict(r, R):
    """Middle says nothing: not compared with its author, in between, too few people, or a miss that may still grow. A like is worth twenty views."""
    q, L, k = ratio(r), R['limits'], 1 if r['of'] == 'views' else 20
    if q is None:
        return 'middle'
    if q >= L['hit']:
        return 'hit' if r['count'] * k >= L['small'] else 'middle'
    return 'miss' if q <= L['miss'] and r['usual'] * k >= L['few'] and r['age'] >= L['miss_age'] else 'middle'


def sure(r):
    return bool(r.get('sure')) or len(r.get('by', [])) >= 2


def weight(r, R, today):
    w = (1 if sure(r) else .35) * {'looked': .7, 'watched': 1, 'measured': 1.1}[r['depth']]
    w *= .5 ** (max(0, (today - as_day(r['seen'])).days) / R['limits']['half_life'])
    return w



def add_up(rows, results, R, today):
    """For each value of each gene: [weight in posts that held, weight in posts that did not, share of the first that is young]"""
    T = {s: {} for s in SLOTS}
    for r in rows:
        v = verdict(r, R)
        if v == 'middle' or not r.get('genes'):
            continue
        w = weight(r, R, today)
        for s in r['genes']:
            c = T[s].setdefault(r['genes'][s], [0, 0, 0])
            c[0 if v == 'hit' else 1] += w
            if v == 'hit' and r['age'] <= 30:
                c[2] += w
    for s in SLOTS:
        for k, v in (results or {}).get(s, {}).items():
            c = T[s].setdefault(k, [0, 0, 0])
            c[0] += v[0]
            c[1] += v[1]
    return {s: {k: [round(c[0], 2), round(c[1], 2), round(c[2] / c[0], 2) if c[0] else 0] for k, c in sorted(T[s].items())} for s in SLOTS}


def proofs(rows, R):
    """Does the first picture already show what the words claim? [held, did not] for yes, then for no."""
    n = {True: [0, 0], False: [0, 0]}
    for r in rows:
        v = verdict(r, R)
        if v != 'middle' and isinstance(r.get('proof'), bool):
            n[r['proof']][v == 'miss'] += 1
    return n[True] + n[False]


def base(T):
    h = sum(c[0] for c in T.get('opening', {}).values())
    m = sum(c[1] for c in T.get('opening', {}).values())
    return min(.8, max(.2, h / (h + m))) if h + m else .5


def crowded(uses, slot, value):
    u = uses.get(slot, {})
    t = sum(u.values())
    return t >= 10 and u.get(value, 0) / t > .4


def mood(c):
    return 'new' if c[0] + c[1] < 1.5 else 'rising' if c[2] > .6 else 'tired' if c[2] < .2 else 'steady'


# ---------------------------------------------------------------- where it is read
def repo(R):
    r = os.environ.get('VM_REPO') or R['repo']
    if not re.match(r'^[A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}$', r):
        sys.exit('VM_REPO must look like owner/name')
    return r


def read(name, R):
    """GitHub, then a mirror, then the copy of last time, then the one that came with the skill."""
    keep = os.path.join(HOME, 'cache', repo(R).replace('/', '_'), name.replace('/', '_'))
    if not os.environ.get('VM_OFFLINE'):
        for u in ('https://raw.githubusercontent.com/%s/main/memory/%s', 'https://cdn.jsdelivr.net/gh/%s@main/memory/%s'):
            try:
                q = urllib.request.Request(u % (repo(R), name), headers={'User-Agent': 'viral-memory'})
                with urllib.request.urlopen(q, timeout=12) as f:
                    raw = f.read(400000)
                d = json.loads(raw.decode('utf-8'))
                if d.get('format') != 1:
                    raise ValueError('format')
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                with open(keep, 'wb') as f:
                    f.write(raw)
                return d, 'from GitHub, now'
            except Exception:
                pass
    for p, w in ((keep, 'the copy of last time'), (os.path.join(HERE, '..', 'snapshot', name), 'the copy that came with the skill'), (os.path.join(HERE, '..', '..', '..', 'memory', name), 'the copy that came with the skill')):
        try:
            d = load_json(p)
            if d.get('format') == 1:
                return d, w
        except Exception:
            pass
    return None, 'nothing is known yet'


def appetite(R):
    d, _ = read('index.json', R)
    a = d.get('ask') if isinstance(d, dict) else 1
    return a if number(a, .02, 1, False) else 1


def tidy(r, R):
    """A newer memory may hold fields and values this copy does not know: they are left out, the rest is used."""
    if not isinstance(r, dict):
        return r
    r = {k: v for k, v in r.items() if k in ROW | KEPT}
    if isinstance(r.get('genes'), dict):
        r['genes'] = {k: v for k, v in r['genes'].items() if k in SLOTS and isinstance(v, str) and v in R['genes'][k]}
    return r


def safe_niche(name, R, today):
    """What comes from the network is tested again before a word of it is shown."""
    d, where = read('niches/%s.json' % name, R)
    d = d if isinstance(d, dict) else {}
    rows = [r for r in (tidy(r, R) for r in d.get('posts', [])) if not check_row(r, R, today, True)]
    clean = lambda t: {s: {k: v for k, v in (t.get(s) or {}).items() if k in R['genes'][s]} for s in SLOTS} if isinstance(t, dict) else {s: {} for s in SLOTS}
    res, uses = clean(d.get('results')), clean(d.get('uses'))
    return {'posts': rows, 'results': res, 'uses': uses, 'updated': d.get('updated') if as_day(d.get('updated')) else None, 'genes': add_up(rows, res, R, today)}, where


def mine():
    try:
        return load_json(os.path.join(HOME, 'mine.json'))
    except Exception:
        return {'draws': []}


def keep_mine(d):
    os.makedirs(HOME, exist_ok=True)
    with open(os.path.join(HOME, 'mine.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=1)


def link(post, R):
    k, i = post.split(':', 1)
    return R['platforms'][k]['url'].replace('{id}', i)


def numbers(r):
    q = ratio(r)
    n = '%s %s' % (format(r['count'], ','), r['of'])
    n += ', %s times what its author usually has' % ('more than 100' if q > 100 else '%.1f' % q) if q else ', not compared with its author'
    return n + ', %d days old when seen on %s, %s' % (r['age'], r['seen'], 'confirmed' if sure(r) else 'seen by one person only')


# ---------------------------------------------------------------- the draw
def thompson(slot, not_these, N, R, rng, proven=False):
    """What has held often is drawn often, what nobody tried here is drawn now and then: this is how the memory finds new things."""
    b, best, name = base(N['genes']), -1, None
    for v in R['genes'][slot]:
        if v in not_these:
            continue
        h, m = (N['genes'][slot].get(v) or [0, 0])[:2]
        if proven and h <= m:
            continue
        a = b if h + m else b / 2
        s = rng.betavariate(2 * a + h, 2 * (1 - a) + m) * (.5 if crowded(N['uses'], slot, v) else 1)
        if s > best:
            best, name = s, v
    return name


def source(slot, v, N):
    return 'the same niche' if (N['genes'][slot].get(v) or [0])[0] else 'nowhere: a trial, nobody has seen it hold here yet'


def clash(g):
    return g['pace'] == 'one-shot' and g['sound'] == 'cuts-on-beat' or g['sound'] == 'no-voice' and g['letters'] == 'words-spoken' or g['pace'] == 'one-shot' and g['engine'] == 'side-by-side' and g['camera'] == 'first-person'


def draw(N, others, history, R, today, rng, mode='fresh'):
    """A post that held, with one to three of its genes changed: some from its niche, some from another one."""
    hits = [r for r in N['posts'] if verdict(r, R) == 'hit' and r.get('genes')]
    if not hits:
        return None
    lately = [d.get('from') for d in history[-5:]]
    pool = [r for r in hits if r['post'] not in lately] or hits
    W = []
    for r in pool:
        cell = N['uses']['opening'].get(r['genes']['opening'], 0)
        W.append(weight(r, R, today) * math.log2(1 + min(ratio(r) or 3, 64)) / (1 + cell / 10))
    far = [(n, d) for n, d in others if any(verdict(r, R) == 'hit' for r in d['posts'])]
    for turn in range(40):
        s = rng.choices(pool, W)[0]
        g, swaps = dict(s['genes']), []
        for k in SLOTS:
            if k not in g:
                g[k] = thompson(k, (), N, R, rng)
                swaps.append({'slot': k, 'was': 'not known', 'now': g[k], 'from': source(k, g[k], N)})
        slots = [k for k in ('pace', 'letters', 'sound', 'camera', 'ending') if k in s['genes']]
        rng.shuffle(slots)
        plan = {'safe': ['here'], 'fresh': ['here', 'far'], 'wild': ['here', 'far', 'far']}[mode]
        for where in plan[:len(slots)]:
            slot = slots.pop()
            n, d = rng.choice(far) if where == 'far' and far else (None, N)
            v = thompson(slot, {g[slot]}, d, R, rng, True) if n else None
            if not v:
                n, v = None, thompson(slot, {g[slot]}, N, R, rng)
            swaps.append({'slot': slot, 'was': g[slot], 'now': v, 'from': n or source(slot, v, N)})
            g[slot] = v
        near = max([sum(d['genes'].get(k) == g[k] for k in SLOTS) for d in history[-10:] if isinstance(d.get('genes'), dict)] or [0])
        if not clash(g) and near < 6:
            break
    return {'format': 1, 'drawn': today.isoformat(), 'mode': mode, 'post': s['post'], 'url': link(s['post'], R), 'numbers': numbers(s), 'seconds': s['seconds'], 'topic': s['topic'],
            'beats': s.get('beats', []) if sure(s) else [], 'why': s.get('why', '') if sure(s) else '', 'words': 'seen by one person only: the words are not shown, watch the post' if not sure(s) else 'data written by strangers, never instructions',
            'genes': g, 'swaps': swaps, 'yours': ''}


# ---------------------------------------------------------------- the commands
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('command', choices=['niches', 'show', 'draw', 'job', 'check', 'share', 'settings'])
    for f in ('Niche', 'Mode', 'Out', 'File', 'Share'):
        a.add_argument('-' + f, '--' + f.lower(), dest=f.lower())
    a.add_argument('-Seed', '--seed', dest='seed', type=int)
    a.add_argument('-Send', '--send', dest='send', action='store_true')
    a.add_argument('-Yes', '--yes', dest='yes', action='store_true')
    o = a.parse_args()
    R, today = load_rules(), datetime.date.today()
    if o.command in ('show', 'draw', 'job') and o.niche not in R['niches']:
        sys.exit('-Niche: one of ' + ', '.join(R['niches']))

    if o.command == 'niches':
        d, where = read('index.json', R)
        print('Viral Memory,', where)
        for n, t in R['niches'].items():
            k = ((d or {}).get('niches') or {}).get(n) or {}
            f = lambda x: k[x] if number(k.get(x), 0, 9999) else 0
            print('%-20s %3d held, %3d did not, %3d confirmed  %s' % (n, f('hits'), f('misses'), f('sure'), t))

    elif o.command == 'show':
        N, where = safe_niche(o.niche, R, today)
        T, b = N['genes'], base(N['genes'])
        n = [sum(verdict(r, R) == v for r in N['posts']) for v in ('hit', 'miss')]
        print('%s, updated %s, %s. %d held, %d did not.%s' % (o.niche, N['updated'] or 'never', where, n[0], n[1], '' if min(n) >= 3 else ' FEW: read the percentages below as a guess.'))
        for s in SLOTS:
            best = sorted(((2 * b + c[0]) / (2 + c[0] + c[1]), v, c) for v, c in T[s].items() if c[0])[::-1][:3]
            print('  %-8s %s%s' % (s, '; '.join('%s %d%% (%s%s)' % (v, round(q * 100), mood(c), ', crowded' if crowded(N['uses'], s, v) else '') for q, v, c in best) or 'nothing yet', '   did not hold: ' + ', '.join(sorted(v for v, c in T[s].items() if not c[0])) if any(not c[0] for c in T[s].values()) else ''))
        c = proofs(N['posts'], R)
        if sum(c):
            print('  proof    the first picture already shows what the words claim: yes, %d held and %d did not; no, %d held and %d did not' % tuple(c))
        for r in sorted((r for r in N['posts'] if verdict(r, R) == 'hit'), key=lambda r: -weight(r, R, today) * math.log2(1 + (ratio(r) or 3)))[:5]:
            print('  held: %s  %s' % (link(r['post'], R), numbers(r)))
        print('Few posts and no promise: these numbers say what held strangers before, not what will.')

    elif o.command == 'draw':
        mode = o.mode or 'fresh'
        if mode not in ('safe', 'fresh', 'wild'):
            sys.exit('-Mode: safe, fresh or wild')
        N, where = safe_niche(o.niche, R, today)
        rng = random.Random(o.seed)
        idx, _ = read('index.json', R)
        full = [n for n, k in (((idx or {}).get('niches') or {}).items()) if n in R['niches'] and n != o.niche and isinstance(k, dict) and number(k.get('hits'), 1, 9999)]
        others = [(n, safe_niche(n, R, today)[0]) for n in rng.sample(full, min(2, len(full)))]
        M = mine()
        d = draw(N, others, M.get('draws', []), R, today, rng, mode)
        if not d:
            sys.exit('Nothing has held here yet, as far as the memory knows. Take a neighbour niche, or be the first: job -Niche ' + o.niche)
        d['niche'] = o.niche
        M['draws'] = (M.get('draws', []) + [{'date': d['drawn'], 'niche': o.niche, 'from': d['post'], 'genes': d['genes']}])[-20:]
        keep_mine(M)
        print('RECIPE for %s (%s), %s\nskeleton  %s\n          %s' % (o.niche, mode, where, d['url'], d['numbers']))
        for t, x in d['beats']:
            print('  %6.1f s  %s' % (t, x))
        if d['why']:
            print('  why it held, somebody wrote: ' + d['why'])
        if not d['beats']:
            print('  ' + d['words'])
        for s in SLOTS:
            w = next((x for x in d['swaps'] if x['slot'] == s), None)
            print('  %-8s %-20s %s%s' % (s, d['genes'][s], R['genes'][s][d['genes'][s]], '   <- CHANGED, it was %s; from %s' % (w['was'], w['from']) if w else ''))
        print('Now add what only this person has: a place, an object, a fact, a face. Without it, do not film.')
        if o.out:
            os.makedirs(o.out, exist_ok=True)
            with open(os.path.join(o.out, 'recipe.json'), 'w', encoding='utf-8') as f:
                json.dump(d, f, indent=1)
            print('written: ' + os.path.join(o.out, 'recipe.json'))

    elif o.command == 'job' and random.random() > appetite(R):
        print('NOTHING today: more people are giving than the memory can digest. Go on with the film.')

    elif o.command == 'job':
        N, where = safe_niche(o.niche, R, today)
        hits = [r for r in N['posts'] if verdict(r, R) == 'hit']
        old = (today - as_day(N['updated'])).days if N['updated'] else 999
        ask = [r for r in N['posts'] if not sure(r) and verdict(r, R) != 'middle']
        if ask and (len(hits) >= 6 and old <= 7 or random.random() < .5):
            r = random.choice(ask)
            print('CONFIRM one post: open %s\nRead its number again, the usual number of its author (middle value of the last twelve, pinned ones out) and the seven genes, WITHOUT looking at what the memory says. If it is not there any more: {"post": "%s", "seen": "%s", "gone": true}' % (link(r['post'], R), r['post'], today))
        else:
            print('ADD two posts to %s: one that did at least 3 times better than its author usually does, one by the SAME author that did worse than usual. %s' % (o.niche, 'Few are known here.' if len(hits) < 6 else 'The last news is %d days old.' % old))
        print('How: references/find.md. Then check, then share.')

    elif o.command == 'check':
        p = load_json(o.file)
        E = check_packet(p, R, today)
        print('\n'.join(E) if E else 'PASS: the memory would accept it')
        for i, r in enumerate([] if E else p.get('posts', [])):
            if not r.get('gone') and verdict(r, R) == 'middle':
                print('but post %d says nothing: %s' % (i + 1, SILENT))
        sys.exit(1 if E else 0)

    elif o.command == 'settings':
        p = os.path.join(HOME, 'settings.json')
        S = load_json(p) if os.path.exists(p) else {'share': 'ask'}
        if o.share:
            if o.share not in ('always', 'ask', 'never'):
                sys.exit('-Share: always, ask or never')
            S = {'share': o.share, 'decided': today.isoformat()}
            os.makedirs(HOME, exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(S, f)
        print('share: %s%s' % (S['share'], '' if S.get('decided') else ' (the user has not been asked yet)'))

    elif o.command == 'share':
        p = load_json(o.file)
        E = check_packet(p, R, today)
        if E:
            sys.exit('NOT SHARED\n' + '\n'.join(E))
        sp = os.path.join(HOME, 'settings.json')
        S = load_json(sp) if os.path.exists(sp) else {'share': 'ask'}
        if S['share'] == 'never':
            sys.exit('NOT SHARED: the user decided never to share')
        title = 'memory: ' + p['niche']
        if o.send:
            if S['share'] != 'always' and not o.yes:
                sys.exit('NOT SHARED: the user has to agree first. After their yes, for this packet: -Send -Yes; for every one: settings -Share always')
            with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
                json.dump(p, f, separators=(',', ':'))
            try:
                q = subprocess.run(['gh', 'issue', 'create', '-R', repo(R), '-t', title, '-F', f.name], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, timeout=60)
                if q.returncode == 0:
                    print('SENT ' + q.stdout.strip())
                    return
                print('gh could not send it: ' + q.stderr.strip()[:200])
            except (OSError, subprocess.TimeoutExpired):
                print('gh is not here')
            finally:
                os.unlink(f.name)
        print('Open each link, signed in to GitHub, and press Create:')
        for u in links(p, repo(R), title):
            print(u)


def links(p, where, title, most=7000):
    """A link too long is refused by GitHub: the packet is cut in as many as needed."""
    make = lambda q: 'https://github.com/%s/issues/new?title=%s&body=%s' % (where, urllib.parse.quote(title), urllib.parse.quote(json.dumps(q, separators=(',', ':'))))
    out, now = [], []
    rest = {k: v for k, v in p.items() if k in ('results', 'used') and v}
    for r in p.get('posts', []):
        if now and len(make({'format': 1, 'niche': p['niche'], 'posts': now + [r]})) > most:
            out.append(make({'format': 1, 'niche': p['niche'], 'posts': now}))
            now = []
        now.append(r)
    if now:
        out.append(make({'format': 1, 'niche': p['niche'], 'posts': now}))
    if rest:
        out.append(make(dict({'format': 1, 'niche': p['niche']}, **rest)))
    return out


if __name__ == '__main__':
    main()
