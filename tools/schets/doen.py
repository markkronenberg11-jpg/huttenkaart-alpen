#!/usr/bin/env python3
"""Wat kun je doen bij een hut? Voor de hutten van de schets (schets/data.json):
- afstand (hemelsbreed) tot de dichtstbijzijnde gletsjer   (laag `glacier` in o/12)
- afstand tot de dichtstbijzijnde klettersteig, met naam     (laag `path`, c = ferrata, in o/12)
- toppen die je vanaf de hut beklimt                          (climbs.json + peaks.json)
Schrijft schets/doen.json: {hut: {g: m, gp: [lat, lon], f: [m, naam, lat, lon],
  t: [[top, hoogte, uren, T, gletsjer, klettersteig, lat, lon, uren terug, km, m omhoog, beklimming-id], ...]}}
(gp en de lat/lon bij f: het dichtstbijzijnde punt van de gletsjer of klettersteig)
en schets/doen-g.json met de lijnen voor de kaart: {beklimming-id: lijn, 'f:'+hut: [lijn, ...]},
lijnen delta-gecodeerd (lat/lon x 1e5, zoals cg/).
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
def seg_q(p, a, b):  # dichtstbijzijnde punt op het lijnstuk a-b, en de afstand
    dx, dy = b[0] - a[0], b[1] - a[1]; L = dx * dx + dy * dy
    t = 0 if not L else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    q = (a[0] + t * dx, a[1] + t * dy)
    return math.hypot(q[0] - p[0], q[1] - p[1]), q

def seg_d(p, a, b): return seg_q(p, a, b)[0]

def near_lines(p, lines):
    return min((seg_q(p, a, b) for l in lines for a, b in zip(l, l[1:])), default=(math.inf, None), key=lambda r: r[0])

def lonlat(tx, ty, q):  # tegelpixel naar [lat, lon]
    n = 2 ** Z; x = (tx + q[0] / 4096) / n; y = (ty + q[1] / 4096) / n
    return [round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y)))), 5), round(x * 360 - 180, 5)]

def rdp(P, eps):  # lijn vereenvoudigen (Douglas-Peucker), P = [(lat, lon), ...]
    if len(P) < 3: return P
    a, b = P[0], P[-1]; k = math.cos(math.radians(a[0]))
    d = [seg_d(((p[0]), p[1] * k), (a[0], a[1] * k), (b[0], b[1] * k)) for p in P[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] <= eps: return [a, b]
    return rdp(P[:i + 2], eps)[:-1] + rdp(P[i + 1:], eps)

def flat(P):  # delta-gecodeerd: lat/lon x 1e5, eerste punt absoluut, daarna verschillen
    o, la, lo = [], 0, 0
    for p in P:
        a, b = round(p[0] * 1e5), round(p[1] * 1e5); o += [a - la, b - lo]; la, lo = a, b
    return o

def cg_line(c, cache={}):  # geometrie van een beklimming uit cg/, gedecodeerd
    s = c['s']
    if s not in cache: cache[s] = json.load(open(f'cg/{s}.json'))
    g = cache[s].get(str(c['id'])) or cache[s].get(c['id'])
    if not g: return None
    g = g[0]; P, la, lo = [], 0, 0
    for i in range(0, len(g), 2): la += g[i]; lo += g[i + 1]; P.append((la / 1e5, lo / 1e5))
    return P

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
    out, lines = {}, {}
    for hid, h in D['huts'].items():
        n = 2 ** Z; fx = (h['lo'] + 180) / 360 * n
        la = math.radians(h['la']); fy = (1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2 * n
        tx, ty = int(fx), int(fy); m_px = 40075016.7 * math.cos(la) / n / 4096  # meter per tegelpixel
        g_d, f_d, f_n, g_p, f_p, f_l = math.inf, math.inf, '', None, None, []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                T = tile(tx + dx, ty + dy); p = ((fx - tx - dx) * 4096, (fy - ty - dy) * 4096)
                for rings in T['glacier']:
                    d, q = (0, p) if inside(p, rings) else near_lines(p, rings)
                    if d * m_px < g_d: g_d, g_p = d * m_px, lonlat(tx + dx, ty + dy, q)
                for ls, name in T['ferrata']:
                    d, q = near_lines(p, ls); d *= m_px
                    if d < f_d: f_d, f_n, f_p, f_l = d, name, lonlat(tx + dx, ty + dy, q), [[lonlat(tx + dx, ty + dy, v) for v in l] for l in ls]
        r = {}
        if g_d <= R_G: r['g'] = round(g_d / 10) * 10; r['gp'] = g_p
        if f_d <= R_F:
            r['f'] = [round(f_d / 10) * 10, f_n] + f_p
            lines['f:' + hid] = [flat(rdp([tuple(v) for v in l], 1e-4)) for l in f_l]
        cs = sorted(climbs.get(hid, []), key=lambda c: -peaks[c['b']]['e'])
        seen = set(); top = []
        for c in cs:
            if c['b'] in seen: continue
            seen.add(c['b']); p = peaks[c['b']]
            top.append([p['n'], p['e'], round(c['tab'], 2), c['T'], c['gl'], c['vf'], p['la'], p['lo'], round(c['tba'], 2), round(c['km'], 1), round(c['up']), c['id']])
            L = cg_line(c)
            if L: lines[str(c['id'])] = flat(rdp(L, 2e-4))
            if len(top) == N_TOP: break
        if top: r['t'] = top
        if r: out[hid] = r
    json.dump(out, open('schets/doen.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(lines, open('schets/doen-g.json', 'w'), separators=(',', ':'))
    print(len(D['huts']), 'hutten;', sum('g' in v and v['g'] <= 1000 for v in out.values()), 'gletsjer ≤ 1 km;',
          sum('f' in v and v['f'][0] <= 2000 for v in out.values()), 'klettersteig ≤ 2 km;',
          sum('t' in v for v in out.values()), 'met toppen;', os.path.getsize('schets/doen.json'), '+', os.path.getsize('schets/doen-g.json'), 'bytes')

if __name__ == '__main__':
    main()
