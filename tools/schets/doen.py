#!/usr/bin/env python3
"""Wat kun je doen bij een hut? Voor de hutten van de schets (schets/data.json):
- afstand (hemelsbreed) tot de dichtstbijzijnde gletsjer   (laag `glacier` in o/12)
- afstand tot de dichtstbijzijnde klettersteig, met naam     (laag `path`, c = ferrata, in o/12)
- toppen die je vanaf de hut beklimt                          (climbs.json + peaks.json)
Schrijft schets/doen.json: {hut: {g: m, f: [m, naam], t: [[top, hoogte, uren, T, gletsjer, klettersteig], ...]}}.
Draai vanuit de repo:  python3 tools/schets/doen.py
Geen extra pakketten nodig: de vectortegels worden hier zelf gelezen."""
import json, math, os

Z = 12          # zoomniveau van de tegels die we lezen
R_G = 3000      # verder dan dit kijken we niet (m)
R_F = 3000
MAX_T = 6       # toppen tot zoveel uur vanaf de hut
N_TOP = 6       # zoveel toppen per hut bewaren

# ---- minimale lezer voor Mapbox-vectortegels (protobuf) ----
def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 0x7f) << s; s += 7
        if c < 0x80: return r, i

def fields(b):
    i = 0
    while i < len(b):
        k, i = varint(b, i); f, t = k >> 3, k & 7
        if t == 0: v, i = varint(b, i)
        elif t == 2: n, i = varint(b, i); v = b[i:i + n]; i += n
        elif t == 1: v = b[i:i + 8]; i += 8
        elif t == 5: v = b[i:i + 4]; i += 4
        else: raise ValueError('wire type %d' % t)
        yield f, t, v

def packed(b):
    i, o = 0, []
    while i < len(b): v, i = varint(b, i); o.append(v)
    return o

def value(b):
    for f, t, v in fields(b):
        if f == 1: return v.decode()
        if f in (4, 5): return v
        if f == 6: return (v >> 1) ^ -(v & 1)
        if f == 7: return bool(v)
    return None

def geom(cmds):
    """lijst van ringen/lijnen in tegelcoördinaten"""
    out, cur, x, y, i = [], None, 0, 0, 0
    while i < len(cmds):
        c = cmds[i]; i += 1; cid, n = c & 7, c >> 3
        if cid == 7:
            if cur: cur.append(cur[0])
            continue
        for _ in range(n):
            dx, dy = cmds[i], cmds[i + 1]; i += 2
            x += (dx >> 1) ^ -(dx & 1); y += (dy >> 1) ^ -(dy & 1)
            if cid == 1: cur = [(x, y)]; out.append(cur)
            else: cur.append((x, y))
    return out

def tile(x, y, cache={}):
    k = (x, y)
    if k in cache: return cache[k]
    p = f'o/{Z}/{x}/{y}.pbf'; res = {'glacier': [], 'ferrata': []}
    if os.path.exists(p):
        for f, t, lay in fields(open(p, 'rb').read()):
            if f != 3: continue
            name, keys, vals, feats, ext = None, [], [], [], 4096
            for f2, t2, v in fields(lay):
                if f2 == 1: name = v.decode()
                elif f2 == 2: feats.append(v)
                elif f2 == 3: keys.append(v.decode())
                elif f2 == 4: vals.append(value(v))
                elif f2 == 5: ext = v
            if name not in ('glacier', 'path'): continue
            for fb in feats:
                tags, g = [], []
                for f3, t3, v in fields(fb):
                    if f3 == 2: tags = packed(v)
                    elif f3 == 4: g = packed(v)
                pr = {keys[tags[j]]: vals[tags[j + 1]] for j in range(0, len(tags), 2)}
                if name == 'glacier': res['glacier'].append(geom(g))
                elif pr.get('c') == 'ferrata': res['ferrata'].append((geom(g), pr.get('n') or ''))
    cache[k] = res
    return res

# ---- meetkunde in tegelpixels ----
def seg_d(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if not L else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(a[0] + t * dx - p[0], a[1] + t * dy - p[1])

def inside(p, rings):  # even-odd over alle ringen, dus gaten tellen mee
    c = False
    for r in rings:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1: c = not c
    return c

def dist_lines(p, lines):
    return min((seg_d(p, a, b) for l in lines for a, b in zip(l, l[1:])), default=math.inf)

def main():
    D = json.load(open('schets/data.json'))
    peaks = {p['i']: p for p in json.load(open('peaks.json'))}
    climbs = {}
    for c in json.load(open('climbs.json')):
        if c['a'] in D['huts'] and c['tab'] <= MAX_T and c['b'] in peaks: climbs.setdefault(c['a'], []).append(c)
    out = {}
    for hid, h in D['huts'].items():
        n = 2 ** Z; fx = (h['lo'] + 180) / 360 * n
        la = math.radians(h['la']); fy = (1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2 * n
        tx, ty = int(fx), int(fy); m_px = 40075016.7 * math.cos(la) / n / 4096  # meter per tegelpixel
        g_d, f_d, f_n = math.inf, math.inf, ''
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                T = tile(tx + dx, ty + dy); p = ((fx - tx - dx) * 4096, (fy - ty - dy) * 4096)
                for rings in T['glacier']:
                    d = 0 if inside(p, rings) else dist_lines(p, rings)
                    g_d = min(g_d, d * m_px)
                for lines, name in T['ferrata']:
                    d = dist_lines(p, lines) * m_px
                    if d < f_d: f_d, f_n = d, name
        r = {}
        if g_d <= R_G: r['g'] = round(g_d / 10) * 10
        if f_d <= R_F: r['f'] = [round(f_d / 10) * 10, f_n]
        cs = sorted(climbs.get(hid, []), key=lambda c: -peaks[c['b']]['e'])
        seen = set(); top = []
        for c in cs:
            if c['b'] in seen: continue
            seen.add(c['b']); p = peaks[c['b']]
            top.append([p['n'], p['e'], round(c['tab'], 2), c['T'], c['gl'], c['vf']])
            if len(top) == N_TOP: break
        if top: r['t'] = top
        if r: out[hid] = r
    json.dump(out, open('schets/doen.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(D['huts']), 'hutten;', sum('g' in v and v['g'] <= 1000 for v in out.values()), 'gletsjer ≤ 1 km;',
          sum('f' in v and v['f'][0] <= 2000 for v in out.values()), 'klettersteig ≤ 2 km;',
          sum('t' in v for v in out.values()), 'met toppen;', os.path.getsize('schets/doen.json'), 'bytes')

if __name__ == '__main__':
    main()
