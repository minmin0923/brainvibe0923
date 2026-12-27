"""입체를 정의하면 전개도, 풀칠 날개, 완성 그림을 계산해 SVG로 만드는 엔진. 단위는 mm."""
import math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

LINE = False      # True면 색칠용 선 그림
_uid = [0]
CUT, FOLD = '#111315', '#5D636B'


def overlap(a, b):
    return a.buffer(-.02).intersection(b.buffer(-.02), grid_size=1e-4).area


def uid():
    _uid[0] += 1
    return f'c{_uid[0]}'


# ---------- 그림 도우미 ----------
def _st(fill, keep):
    if LINE and not keep:
        return 'fill="#fff" stroke="#5D636B" stroke-width=".45" stroke-linejoin="round"'
    return f'fill="{fill}"'


def ell(x, y, rx, ry, fill, keep=False, rot=0):
    r = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" {_st(fill, keep)}{r}/>'


def path(d, fill, keep=False):
    return f'<path d="{d}" {_st(fill, keep)}/>'


def rect(x, y, w, h, fill, r=0, keep=False):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {_st(fill, keep)}/>'


def line(d, col='#2B2320', w=.9, keep=True):
    if LINE and not keep:
        col, w = '#5D636B', .45
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def text(s, x, y, size, col, weight=700, anchor='middle'):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{col}" text-anchor="{anchor}">{s}</text>'


def pts(p):
    return 'M' + 'L'.join(f'{x:.3f} {y:.3f}' for x, y in p) + 'Z'


def light(h, k):
    r = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{round(c + (255 - c) * k):02x}' for c in r)


def smooth(points, n=8):
    """점들을 지나는 부드러운 닫힌 곡선."""
    out, m = [], len(points)
    for i in range(m):
        p0, p1, p2, p3 = (np.array(points[(i + k) % m], float) for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                   + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
    return out


# ---------- 입체 ----------
class Solid:
    def __init__(self, verts, faces, tree, root, base, art, last=(), pos=(0, 0, 0)):
        self.V = np.array(verts, float)
        self.F, self.tree, self.root = faces, tree, root
        self.base, self.art, self.last = base, art, last
        self.pos = np.array(pos, float)
        self.fr = {f: self._frame(f) for f in faces}
        self.check()
        self._unfold()

    def _frame(self, f):
        P = self.V[self.F[f]]
        n = np.cross(P[1] - P[0], P[2] - P[1])
        n /= np.linalg.norm(n)
        assert max(abs((P - P[0]) @ n)) < 1e-6, f'{f} 면이 평평하지 않음'
        z = np.array([0, 0, 1.])
        up = z - n * n[2]
        if np.linalg.norm(up) < 1e-6:
            up = np.array([0, 1. if n[2] > 0 else -1., 0])
        up /= np.linalg.norm(up)
        x = np.cross(up, n)
        L = np.c_[P @ x, -(P @ up)]
        c = (L.min(0) + L.max(0)) / 2
        o = x * c[0] - up * c[1] + n * (P[0] @ n)
        return dict(o=o, x=x, d=-up, n=n, L=L - c)

    def check(self):
        """모든 모서리를 두 면이 정확히 한 번씩 공유하고, 면이 바깥을 보는지 확인."""
        cnt = {}
        mid = self.V.mean(0)
        for f, vs in self.F.items():
            assert (self.fr[f]['o'] - mid) @ self.fr[f]['n'] > 0, f'{f} 면이 안쪽을 봄'
            for a, b in zip(vs, vs[1:] + vs[:1]):
                assert (a, b) not in cnt
                cnt[a, b] = f
        assert all((b, a) in cnt for a, b in cnt)
        self.edge = cnt
        assert set(self.tree) | {self.root} == set(self.F)

    def _shared(self, f, p):
        for (a, b), g in self.edge.items():
            if g == f and self.edge[b, a] == p:
                return a, b
        raise ValueError(f'{f}-{p} 이웃이 아님')

    def _pt2(self, f, v):
        return self.fr[f]['L'][self.F[f].index(v)]

    def _unfold(self):
        self.M = {self.root: (np.eye(2), np.zeros(2))}
        todo = dict(self.tree)
        self.order = [self.root]
        while todo:
            for f, p in list(todo.items()):
                if p in self.M:
                    a, b = self._shared(f, p)
                    R, t = self.M[p]
                    A, B = (R @ self._pt2(p, v) + t for v in (a, b))
                    a2, b2 = self._pt2(f, a), self._pt2(f, b)
                    th = math.atan2(*(B - A)[::-1]) - math.atan2(*(b2 - a2)[::-1])
                    Q = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]])
                    self.M[f] = (Q, A - Q @ a2)
                    self.order.append(f)
                    del todo[f]
        self.poly = {f: [tuple(self.M[f][0] @ q + self.M[f][1]) for q in self.fr[f]['L']] for f in self.F}
        used = [Polygon(p) for p in self.poly.values()]
        names = list(self.F)
        for i, a in enumerate(used):
            for j, b in enumerate(used[:i]):
                assert overlap(a, b) < .01, f'전개도가 겹침 {names[i], names[j], overlap(a, b)}'
        folds = {frozenset(self._shared(f, p)) for f, p in self.tree.items()}
        self.folds = [tuple(np.array(self.poly[f][self.F[f].index(v)]) for v in self._shared(f, p))
                      for f, p in self.tree.items()]
        # 풀칠 날개: 잘린 모서리 쌍마다 한쪽에만
        self.tabs = []
        pairs = [(a, b) for a, b in self.edge if a < b and frozenset((a, b)) not in folds]
        pairs.sort(key=lambda e: any(self.edge[x] in self.last for x in (e, e[::-1])))
        for a, b in pairs:
            # 좁은 틈에서는 날개를 얇게, 한쪽을 더 비스듬히 깎는다
            best = None
            for e in ((a, b), (b, a)):
                f = self.edge[e]
                A, B = (np.array(self.poly[f][self.F[f].index(v)]) for v in e)
                L = np.linalg.norm(B - A)
                u = (B - A) / L
                w = np.array([u[1], -u[0]])
                if (np.mean(self.poly[f], 0) - A) @ w > 0:
                    w = -w
                for depth in (7, 6, 5, 4, 3.5):
                    for i1 in (.8, 1.4, 2.4, 3.6, 5):
                        for i2 in (.8, 1.4, 2.4, 3.6, 5):
                            top = L - (i1 + i2) * depth
                            if top < max(3, L * .25):
                                continue
                            q = [tuple(A), tuple(A + u * i1 * depth + w * depth), tuple(B - u * i2 * depth + w * depth), tuple(B)]
                            score = (L + top) / 2 * depth * (1.15 if f in self.last else 1)
                            if (best is None or score > best[0]) and all(overlap(Polygon(q), o) < .02 for o in used):
                                best = (score, f, q, A, B, w)
            assert best, f'날개 자리가 없음 {a, b}'
            used.append(Polygon(best[2]))
            self.tabs.append(best[1:])
            self.folds.append((best[3], best[4]))
        self.outline = unary_union([u.buffer(.02, join_style=2) for u in used])
        assert self.outline.geom_type == 'Polygon'

    def face_svg(self, f, bare=False):
        i = uid()
        col = '#fff' if LINE else self.base.get(f, self.base['*'])
        a = '' if bare else (self.art[f]() if f in self.art else '')
        d = pts(self.fr[f]['L'])
        return (f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">'
                f'<path d="{d}" fill="{col}" stroke="{col}" stroke-width=".3"/>{a}</g>')

    def net_svg(self, bare=False, marks='', n0=0):
        s = []
        for k, (f, q, A, B, w) in enumerate(self.tabs, 1):
            col = '#F6F7F8' if LINE else light(self.base.get(f, self.base['*']), .55)
            c = np.mean(q, 0) + w * .3
            s.append(f'<path d="{pts(q)}" fill="{col}"/>' + text(k + n0, f'{c[0]:.2f}', f'{c[1] + 1.1:.2f}', 3, '#5D636B', 600))
        for f in self.F:
            R, t = self.M[f]
            s.append(f'<g transform="matrix({R[0,0]:.6f} {R[1,0]:.6f} {R[0,1]:.6f} {R[1,1]:.6f} {t[0]:.3f} {t[1]:.3f})">'
                     f'{self.face_svg(f, bare)}{marks.get(f, "") if marks else ""}</g>')
        for A, B in self.folds:
            s.append(f'<path d="M{A[0]:.2f} {A[1]:.2f}L{B[0]:.2f} {B[1]:.2f}" stroke="#fff" stroke-opacity=".75" stroke-width=".45"/>')
            s.append(f'<path d="M{A[0]:.2f} {A[1]:.2f}L{B[0]:.2f} {B[1]:.2f}" stroke="{FOLD}" stroke-width=".3" stroke-dasharray="1.6 1.1"/>')
        s.append(f'<path d="{pts(self.outline.exterior.coords[:-1])}" fill="none" stroke="{CUT}" stroke-width=".35" stroke-linejoin="round"/>')
        return ''.join(s)

    def pose(self, t):
        """t=0 펼친 상태, t=1 다 접은 상태의 면별 강체 변환(4x4)."""
        T = {self.root: np.eye(4)}
        for f in self.order[1:]:
            p = self.tree[f]
            a, b = self._shared(f, p)
            A, ax = self.V[a], self.V[b] - self.V[a]
            ax = ax / np.linalg.norm(ax)
            n1, n2 = self.fr[p]['n'], self.fr[f]['n']
            ang = math.atan2(np.cross(n2, n1) @ ax, n1 @ n2) * (1 - t)
            K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
            R = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = R, A - R @ A
            T[f] = T[p] @ m
        return T


def prism(profile, depth):
    """앞에서 본 옆모습(profile: 앞에서 볼 때 반시계)을 depth만큼 늘린 기둥. front/back/s0.."""
    n = len(profile)
    V = [(x, -depth / 2, z) for x, z in profile] + [(x, depth / 2, z) for x, z in profile]
    F = {'front': list(range(n)), 'back': [n + i for i in reversed(range(n))]}
    for i in range(n):
        j = (i + 1) % n
        F[f's{i}'] = [j, i, n + i, n + j]
    return V, F


def rings(spec):
    """z가 다른 다각형 고리를 쌓은 입체. spec: [(z, [(x,y)..])..]. top/bottom/r{층}_{번호}."""
    m = len(spec[0][1])
    V = [(x, y, z) for z, r in spec for x, y in r]
    F = {'bottom': list(reversed(range(m))), 'top': [(len(spec) - 1) * m + i for i in range(m)]}
    for k in range(len(spec) - 1):
        for i in range(m):
            j = (i + 1) % m
            F[f'r{k}_{i}'] = [k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i]
    return V, F


def ring(m, r):
    """첫 변이 정면(-y)을 보는 정m각형."""
    return [(r * math.cos(-math.pi / 2 - math.pi / m + 2 * math.pi * i / m),
             r * math.sin(-math.pi / 2 - math.pi / m + 2 * math.pi * i / m)) for i in range(m)]


# ---------- 납작한 조각 ----------
class Flat:
    """kind 'stand': 밑변(y=0)에 풀칠 날개가 있고 면에 수직으로 선다. 'lay': 면에 납작하게 붙는다. 'feet': 바닥 밑에 붙는다."""
    def __init__(self, shape, fill, art, solid, face, u=0, v=0, ang=0, w=10, kind='stand', flip=False, tag='A', name=''):
        if flip:
            shape = [(-x, y) for x, y in shape][::-1]
        self.shape, self.fill, self.art, self.flip = shape, fill, art, flip
        self.S, self.face, self.u, self.v, self.ang, self.w, self.kind, self.tag, self.name = solid, face, u, v, ang, w, kind, tag, name
        body = Polygon(shape).buffer(0)
        self.outline = body
        if kind == 'stand':
            self.tab = [(-w / 2, 0), (w / 2, 0), (w / 2 - 1.2, 6), (-w / 2 + 1.2, 6)]
            self.outline = unary_union([body.buffer(.03), Polygon(self.tab).buffer(.03)])
        assert self.outline.geom_type == 'Polygon', name

    def frame(self):
        f = self.S.fr[self.face]
        p = f['o'] + f['x'] * self.u + f['d'] * self.v
        a = math.radians(self.ang)
        x = f['x'] * math.cos(a) + f['d'] * math.sin(a)
        if self.kind == 'stand':
            return p, x, -f['n']
        if self.kind == 'feet':
            return p - np.array([0, 0, .1]), np.array([1., 0, 0]), np.array([0, -1., 0])
        return p + f['n'] * .3, x, np.cross(f['n'], x) * -1

    def art_svg(self, bare=False):
        i = uid()
        col = '#fff' if LINE else self.fill
        a = '' if bare or not self.art else self.art()
        if self.flip:
            a = f'<g transform="scale(-1 1)">{a}</g>'
        d = pts(self.shape)
        return f'<clipPath id="{i}"><path d="{d}"/></clipPath><path d="{d}" fill="{col}"/><g clip-path="url(#{i})">{a}</g>'

    def net_svg(self, bare=False):
        s = self.art_svg(bare)
        lab = '#5D636B'
        if self.kind == 'feet':
            s += text(self.tag, 0, 1 + min(y for _, y in self.shape) + 3, 3.2, '#FFFFFF' if not LINE and self.dark() else lab)
        if self.kind == 'stand':
            s = f'<path d="{pts(self.tab)}" fill="{"#F6F7F8" if LINE else light(self.fill, .55)}"/>' + s
            s += f'<path d="M{-self.w/2} 0H{self.w/2}" stroke="{FOLD}" stroke-width=".3" stroke-dasharray="1.6 1.1"/>' + text(self.tag, 0, 4.1, 3.2, lab)
        return s + f'<path d="{pts(self.outline.exterior.coords[:-1])}" fill="none" stroke="{CUT}" stroke-width=".35" stroke-linejoin="round"/>'

    def dark(self):
        return sum(int(self.fill[i:i + 2], 16) for i in (1, 3, 5)) < 330

    def mark(self):
        """몸통 전개도 위에 붙일 자리 표시. 완성하면 조각에 가려진다."""
        if self.kind == 'stand':
            f, (p, x, d) = self.S.fr[self.face], self.frame()
            back = -np.cross(x, -d)          # 날개는 그림 뒷쪽으로 접는다
            q = [p - x * self.w / 2, p + x * self.w / 2, p + x * (self.w / 2 - 1.2) + back * 6, p - x * (self.w / 2 - 1.2) + back * 6]
            q = [((k - f['o']) @ f['x'], (k - f['o']) @ f['d']) for k in q]
            assert Polygon(self.S.fr[self.face]['L']).buffer(.3).contains(Polygon(q)), f'{self.name} 붙일 자리가 면 밖으로 나감'
            c = np.mean(q, 0)
            return f'<path d="{pts(q)}" fill="#fff" fill-opacity=".55" stroke="{FOLD}" stroke-width=".25"/>' + text(self.tag, f'{c[0]:.2f}', f'{c[1] + 1.1:.2f}', 3.2, FOLD)
        return f'<circle cx="{self.u}" cy="{self.v}" r="3.4" fill="#fff" fill-opacity=".75"/>' + text(self.tag, self.u, self.v + 1.4, 4, FOLD)


# ---------- 완성 그림 ----------
def view(yaw=-28, pitch=20):
    a, b = math.radians(yaw), math.radians(pitch)
    Rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    X, Y, Z = Rz[0], Rz[1], Rz[2]      # 화면 오른쪽, 안쪽, 위
    up = Z * math.cos(b) + Y * math.sin(b)
    toward = -Y * math.cos(b) + Z * math.sin(b)
    return X, up, toward


SUN = np.array([.45, -.62, .75])
SUN = SUN / np.linalg.norm(SUN)


def scene(solids, flats, t=1.0, bare=False, cam=None):
    X, U, W = cam or view()
    items, box2 = [], []

    def emit(o, x, d, inner, shape, n):
        m = [x @ X, -(x @ U), d @ X, -(d @ U), o @ X, -(o @ U)]
        P = [(m[0] * a + m[2] * b + m[4], m[1] * a + m[3] * b + m[5]) for a, b in shape]
        box2.extend(P)
        sh = 0 if LINE else max(0, .24 * (.62 - max(0, n @ SUN)))
        dd = pts(shape)
        return (f'<g transform="matrix({" ".join(f"{k:.5f}" for k in m)})">{inner}'
                f'<path d="{dd}" fill="#2B1D12" fill-opacity="{sh:.3f}"/>'
                f'<path d="{dd}" fill="none" stroke="#5B4A40" stroke-opacity=".55" stroke-width=".45" stroke-linejoin="round"/></g>')

    for S in solids:
        T = S.pose(t)
        back, front, body = [], [], []
        for f in S.F:
            fr, M = S.fr[f], T[f]
            R = M[:3, :3]
            o, x, d, n = R @ fr['o'] + M[:3, 3] + S.pos, R @ fr['x'], R @ fr['d'], R @ fr['n']
            vis = n @ W
            if t > .999 and vis <= 1e-6:
                continue
            inner = S.face_svg(f, bare) if vis > 0 else f'<path d="{pts(fr["L"])}" fill="#fff"/>'
            body.append((o @ W, emit(o, x, d, inner, fr['L'], n if vis > 0 else -n)))
        for p in flats:
            if p.S is not S:
                continue
            o, x, d = p.frame()
            n = np.cross(x, -d)
            inner = p.art_svg(bare) if n @ W > 0 else f'<path d="{pts(p.shape)}" fill="#fff"/>'
            g = emit(o + S.pos, x, d, inner, p.shape, n if n @ W > 0 else -n)
            (front if S.fr[p.face]['n'] @ W > 0 else back).append((o @ W, g))
        for grp in (back, body, front):
            items += [g for _, g in sorted(grp, key=lambda k: k[0])]
    P = np.array(box2)
    return ''.join(items), (*P.min(0), *P.max(0))


def fit(inner, bb, x, y, w, h):
    x0, y0, x1, y1 = bb
    k = min(w / (x1 - x0), h / (y1 - y0))
    return (f'<g transform="translate({x + (w - k * (x1 - x0)) / 2:.2f} {y + (h - k * (y1 - y0)) / 2:.2f}) '
            f'scale({k:.4f}) translate({-x0:.2f} {-y0:.2f})">{inner}</g>')


# ---------- 배치 ----------
def pack(pieces, W, H, gap=2.4, step=2):
    """[(이름, 외곽선)]을 W x H 안에 겹치지 않게 놓는다. 넘치면 다음 쪽으로."""
    pages = []
    for key, out in sorted(pieces, key=lambda p: -p[1].area):
        def tryon(placed):
            for ang in (0, 90, -90, 180):
                g = affinity.rotate(out, ang, origin=(0, 0))
                x0, y0, x1, y1 = g.bounds
                if x1 - x0 > W or y1 - y0 > H:
                    continue
                gg = affinity.translate(g, -x0, -y0).buffer(gap)
                for y in np.arange(0, H - (y1 - y0) + .01, step):
                    for x in np.arange(0, W - (x1 - x0) + .01, step):
                        c = affinity.translate(gg, x, y)
                        if not any(c.intersects(q[3]) for q in placed):
                            return key, ang, (x - x0, y - y0), affinity.translate(g, x - x0, y - y0)
        for pg in pages:
            r = tryon(pg)
            if r:
                pg.append(r)
                break
        else:
            r = tryon([])
            assert r, f'{key} 조각이 종이보다 큼'
            pages.append([r])
    return pages
