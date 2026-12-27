"""냉장고 마을 친구들: 음식과 동물을 합친 창작 캐릭터 8종."""
import random
from engine import *

K = '#2B2320'


def dots(pairs, fill, rx=1.1, ry=1.1, rot=0):
    return ''.join(ell(x, y, rx, ry, fill, rot=rot) for x, y in pairs)


def scatter(seed, n, w, h, gap):
    r, out = random.Random(seed), []
    for _ in range(4000):
        p = (round(r.uniform(-w, w), 1), round(r.uniform(-h, h), 1))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > gap ** 2 for q in out):
            out.append(p)
        if len(out) == n:
            break
    return out


def bean(w, h, y0=0):
    """밑변이 y=0에 붙는 둥근 막대(팔, 꼬리)."""
    return [(-w / 2, y0), (w / 2, y0)] + [(w / 2 * math.cos(a), -h + w / 2 - w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]


def tri(w, h):
    return [(-w / 2, 0), (w / 2, 0), (w * .3, -h * .55), (w * .08, -h), (-w * .08, -h), (-w * .3, -h * .55)]


def feet(gap, w, back, toe, web=False):
    """바닥 아래에 붙이는 발판. y+ 쪽이 발끝."""
    L = [(-gap - w / 2, -back), (gap + w / 2, -back), (gap + w / 2, toe - w / 2)]
    def toes(cx):
        if web:
            return [(cx + w / 2, toe - 4), (cx + w / 2 + 1, toe + 1), (cx + w * .22, toe - 1), (cx, toe + 2), (cx - w * .22, toe - 1), (cx - w / 2 - 1, toe + 1), (cx - w / 2, toe - 4)]
        return [(cx + w / 2 * math.cos(a), toe - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    return [(-gap - w / 2, -back), (gap + w / 2, -back)] + toes(gap) + [(gap - w / 2, -back + 6), (-gap + w / 2, -back + 6)] + toes(-gap)


def build(key, c):
    return globals()['mk_' + key](c)


# 1. 두부 강아지
def mk_mallang(c):
    V, F = prism([(-23, 0), (23, 0), (23, 40), (-23, 40)], 36)
    def front():
        return (ell(-11, -5, 9, 10, c['patch'], rot=12) + ell(0, 6, 9.5, 7, c['muz'])
                + ell(-11, -3, 1.9, 2.4, K, True) + ell(11, -3, 1.9, 2.4, K, True)
                + path('M-3.4 1.6Q0 .4 3.4 1.6Q3 5 0 5.4Q-3 5 -3.4 1.6Z', K, True)
                + line('M0 5.4V8.4M-4.5 8.4Q-2.2 10.6 0 8.4Q2.2 10.6 4.5 8.4')
                + path('M-2 9.6Q0 15 2 9.6Q1 10.4 0 9.2Q-1 10.4 -2 9.6Z', '#E58A86'))
    def top():
        g = path(pts(smooth([(-17, -9), (-4, -13), (13, -11), (18, 0), (11, 11), (-5, 9), (-16, 11), (-19, 1)])), c['sauce'])
        for i, (x, y) in enumerate(scatter(3, 9, 12, 7, 6)):
            g += ell(x, y, 1.9, 1.5, '#6FA04B', rot=i * 40) + ell(x, y, .8, .6, '#E3EFC9', rot=i * 40)
        return g
    def drip(xs):
        return lambda: ''.join(path(f'M{x-3} -21V{-16+d}Q{x} {-11+d} {x+3} {-16+d}V-21Z', c['sauce']) for x, d in xs)
    S = Solid(V, F, {'s0': 'front', 's1': 'front', 's3': 'front', 's2': 'front', 'back': 's2'}, 'front', {'*': c['body']},
              {'front': front, 's2': top, 's1': drip([(-8, 5), (3, 1)]), 's3': drip([(7, 3)]), 'back': drip([(-12, 2), (4, 6)])}, last=('back', 's0'))
    ear = [(-6, 0), (6, 0)] + smooth([(9, -6), (12, -11), (6, -15), (-3, -13), (-7, -6)][:4], 6)[:18] + [(-6, -8)]
    ear = [(-5, 0), (5, 0), (12, -5), (19, -10), (20, -14), (17, -17), (11, -16), (2, -12), (-5, -6)]
    e = lambda: path('M-1 -3L12 -9Q16 -12 13 -14L3 -9Z', c['ear2'])
    fl = [Flat(ear, c['ear'], e, S, 's1', 0, -11, 90, 10, tag='A', name='귀'),
          Flat(ear, c['ear'], e, S, 's3', 0, -11, -90, 10, flip=True, tag='B', name='귀'),
          Flat(bean(9, 15), c['ear'], None, S, 'back', 0, 6, 90, 8, tag='C', name='꼬리'),
          Flat(feet(11, 13, 14, 27), c['body'], lambda: line('M-13 25V22M-9 25V22M9 25V22M13 25V22'), S, 's0', kind='feet', tag='D', name='발판')]
    return [S], fl


# 2. 우유갑 송아지
def mk_kkulkkeok(c):
    w, d, h, r = 21, 19, 46, 19
    V = [(-w, -d, 0), (w, -d, 0), (w, d, 0), (-w, d, 0), (-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h), (-w, 0, h + r), (w, 0, h + r)]
    F = dict(front=[0, 1, 5, 4], right=[1, 2, 6, 5], back=[2, 3, 7, 6], left=[3, 0, 4, 7], bottom=[3, 2, 1, 0],
             roof=[4, 5, 9, 8], roof2=[6, 7, 8, 9], gr=[5, 6, 9], gl=[7, 4, 8])
    spot = lambda P: path(pts(smooth(P)), c['spot'])
    def front():
        return (spot([(8, -25), (24, -25), (24, -4), (15, -2), (8, -9)]) + ell(-10, -8, 1.8, 2.6, K, True) + ell(10, -8, 3.6, 4.4, c['body']) + ell(10, -8, 1.8, 2.6, K, True)
                + rect(-15, 0, 30, 15, c['muz'], 7) + ell(-6, 5.5, 1.5, 2, c['nose']) + ell(6, 5.5, 1.5, 2, c['nose'])
                + line('M-4.5 10.5Q0 13 4.5 10.5'))
    def roof():
        return rect(-15, -7, 30, 13, c['band'], 3) + text(c['label'], 0, 2.6, 8, '#fff' if not LINE else '#5D636B', 800)
    S = Solid(V, F, {'right': 'front', 'left': 'front', 'back': 'right', 'roof': 'front', 'gr': 'right', 'gl': 'left', 'roof2': 'back', 'bottom': 'front'}, 'front',
              {'*': c['body'], 'roof': c['body'], 'gr': c['band'], 'gl': c['band']},
              {'front': front, 'roof': roof, 'right': lambda: spot([(-24, -26), (-10, -26), (-8, -12), (-16, -6), (-24, -9)]) + spot([(4, 2), (14, 4), (12, 16), (2, 14)]),
               'left': lambda: spot([(-10, -10), (2, -12), (6, 0), (-6, 6)]), 'back': lambda: spot([(-12, -12), (4, -14), (8, 2), (-8, 6)]) + spot([(10, 10), (24, 8), (24, 26), (8, 24)])}, last=('bottom', 'roof2'))
    ear = [(-4, 0), (4, 0), (8, -6), (8, -12), (3, -17), (-3, -13), (-5, -6)]
    horn = [(-3.5, 0), (3.5, 0), (3, -6), (6, -12), (0, -9.5), (-3, -5)]
    e = lambda: path('M-1 -3L4 -7Q5 -11 3 -13L0 -10Z', c['muz'])
    fl = [Flat(ear, c['spot'], e, S, 'right', 0, -15, 90, 8, tag='A', name='귀'),
          Flat(ear, c['spot'], e, S, 'left', 0, -15, -90, 8, flip=True, tag='B', name='귀'),
          Flat(horn, c['horn'], None, S, 'gr', 0, 3, 90, 7, flip=True, tag='C', name='뿔'),
          Flat(horn, c['horn'], None, S, 'gl', 0, 3, -90, 7, tag='D', name='뿔'),
          Flat(feet(11, 13, 14, 26), c['spot'], lambda: line('M-11 26V21M11 26V21', '#FFFFFF', 1), S, 'bottom', kind='feet', tag='E', name='발굽')]
    return [S], fl


# 3. 삼각김밥 펭귄
def mk_chamcham(c):
    V, F = prism([(-25, 0), (25, 0), (32, 11), (7, 56), (-7, 56), (-32, 11)], 28)
    def front():
        g = path(pts(smooth([(-19, 29), (-21, 8), (-13, -5), (-4, -3), (0, 0), (4, -3), (13, -5), (21, 8), (19, 29)])), c['belly'])
        g += dots([(x, y + 11) for x, y in scatter(5, 13, 13, 7, 5)], c['grain'], 1.5, .8, 30).replace('<ellipse', '<ellipse opacity=".8"')
        return (g + ell(-6.5, -9, 5.4, 6, c['belly']) + ell(6.5, -9, 5.4, 6, c['belly']) + ell(-5.4, -8.6, 1.7, 2.2, K, True) + ell(5.4, -8.6, 1.7, 2.2, K, True)
                + path('M-4.6 -4.4Q0 -7.6 4.6 -4.4Q2.6 .8 0 1.4Q-2.6 .8 -4.6 -4.4Z', c['beak']) + line('M-3.6 -4Q0 -2.6 3.6 -4', K, .6)
                + path('M-6 17Q0 20 6 17L4.6 20.6L6 24Q0 21 -6 24L-4.6 20.6Z', c['bow']))
    tex = lambda s: (lambda: ''.join(line(f'M{x} {y}h5', c['nori2'], .7, False) for x, y in scatter(s, 13, 20, 24, 7)))
    S = Solid(V, F, {'s0': 'front', 's1': 's0', 's2': 'front', 's3': 'front', 's4': 'front', 's5': 's0', 'back': 's3'}, 'front', {'*': c['nori'], 's0': c['belly']},
              {'front': front, 's2': tex(1), 's4': tex(2), 'back': tex(4), 's0': lambda: ''}, last=('back',))
    wing = [(-5, 0), (5, 0), (9, -8), (11, -17), (9, -21), (4, -20), (-2, -12)]
    fl = [Flat(wing, c['nori'], lambda: line('M2 -5Q6 -10 7 -17', c['nori2'], .8, False), S, 's2', 0, 2, 90, 9, tag='A', name='날개'),
          Flat(wing, c['nori'], lambda: line('M2 -5Q6 -10 7 -17', c['nori2'], .8, False), S, 's4', 0, 2, -90, 9, flip=True, tag='B', name='날개'),
          Flat([(-6, 0), (6, 0), (9, -7), (6, -12), (2, -8), (0, -14), (-3, -8), (-8, -11), (-8, -5)], c['bow'], lambda: ell(0, -3, 1.6, 1.6, '#fff'), S, 's3', 0, 0, 0, 10, tag='C', name='머리 장식'),
          Flat(feet(12, 15, 11, 25, True), c['beak'], lambda: line('M-12 24V18M12 24V18', K, .5), S, 's0', kind='feet', tag='D', name='발')]
    return [S], fl


# 4. 식빵 고양이
def mk_tosil(c):
    V, F = prism([(-22, 0), (22, 0), (25, 28), (25, 37), (18, 46), (-18, 46), (-25, 37), (-25, 28)], 26)
    def front():
        g = path('M-19 20L-21.6 -5V-12.8L-16.4 -19.6H16.4L21.6 -12.8V-5L19 20Z', c['crumb'])
        g += ''.join(path(f'M{x-1.7} -24H{x+1.7}L{x} {y}Z', c['crust']) for x, y in ((-7, -12), (0, -9), (7, -12)))
        g += (line('M-13.5 -2.4Q-10 -6 -6.5 -2.4M6.5 -2.4Q10 -6 13.5 -2.4', K, 1.3) + path('M-2.3 2H2.3L0 4.6Z', c['nose'])
              + line('M0 4.6V6.4M0 6.4Q-3 9.6 -5 7M0 6.4Q3 9.6 5 7') + line('M-12 5L-19 3.6M-12 7.6L-19 8.6M12 5L19 3.6M12 7.6L19 8.6', K, .6)
              + ell(-13, 1.6, 2.8, 1.7, c['cheek']) + ell(13, 1.6, 2.8, 1.7, c['cheek']))
        return g + rect(-5.5, 11.5, 11, 7, c['butter'], 1.6) + line('M-3.2 13.6H1.4', '#FFFFFF', .9, False)
    band = lambda: ''.join(rect(-30, y, 60, 3, c['crust2']) for y in (-11, -3, 5))
    S = Solid(V, F, {'s0': 'front', 's1': 's0', 's2': 's1', 's3': 's2', 's7': 's0', 's6': 's7', 's5': 's6', 's4': 's5', 'back': 's0'}, 'front', {'*': c['crust'], 'back': c['crumb'], 'front': c['crust']},
              {'front': front, 's1': band, 's7': band, 'back': lambda: path('M-19 20L-21.6 -5V-12.8L-16.4 -19.6H16.4L21.6 -12.8V-5L19 20Z', c['crumb2'])}, last=('back',))
    ear = lambda: path('M-3.6 -2H3.6L0 -10Z', c['cheek'])
    tail = [(-4, 0), (4, 0), (6, -8), (12, -13), (17, -21), (15, -26), (10, -25), (7, -19), (0, -13)]
    fl = [Flat(tri(15, 15), c['crust'], ear, S, 's4', 11, -2, 0, 12, tag='A', name='귀'),
          Flat(tri(15, 15), c['crust'], ear, S, 's4', -11, -2, 0, 12, tag='B', name='귀'),
          Flat(tail, c['crust'], lambda: line('M-3 -8L7 -4M3 -15L10 -10M8 -20L16 -16', c['crust2'], 2.4, False), S, 's1', 6, 6, 90, 7, tag='C', name='꼬리'),
          Flat(feet(11, 13, 10, 21), c['crust'], lambda: line('M-13 19.5V17M-9 19.5V17M9 19.5V17M13 19.5V17'), S, 's0', kind='feet', tag='D', name='발판')]
    return [S], fl


# 5. 수박 개구리
def mk_teombeong(c):
    R, a = 29, math.pi / 8
    P = [(R * math.cos(-math.pi / 2 - a + math.pi / 4 * i), R * math.sin(-math.pi / 2 - a + math.pi / 4 * i)) for i in range(8)]
    zz = min(z for _, z in P)
    V, F = prism([(x, z - zz) for x, z in P], 30)
    def oct(k):
        return pts([(x * k, -z * k) for x, z in P])
    def front():
        g = path(oct(.9), c['pale']) + path(oct(.82), c['flesh'])
        seeds = [(-15, -9), (-5, -15), (6, -14), (15, -8), (-16, 9), (16, 9), (-7, 17), (8, 17), (0, -7)]
        g += ''.join(ell(x, y, .9, 1.6, K, True, rot=x * 3) for x, y in seeds)
        return (g + line('M-14 3Q-9 11 0 11Q9 11 14 3', K, 1.3) + line('M-15.6 3.4L-12.6 2.4M15.6 3.4L12.6 2.4', K, 1.2)
                + ell(-2, 1, .8, 1.1, K, True) + ell(2, 1, .8, 1.1, K, True))
    def rind(s):
        def g():
            z = lambda x0: f'M{x0-2.4} -20' + ''.join(f'L{x0-2.4+(1.8 if i % 2 else -1)} {-20+5*i}' for i in range(1, 9)) + ''.join(f'L{x0+2.4+(1.8 if i % 2 else -1)} {-20+5*i}' for i in range(8, -1, -1)) + 'Z'
            return path(z(0), c['stripe']).replace('<path', f'<path transform="rotate({90 if s in (0, 4) else 0})"')
        return g
    S = Solid(V, F, {'s0': 'front', 's1': 's0', 's2': 's1', 's3': 's2', 's7': 's0', 's6': 's7', 's5': 's6', 's4': 's5', 'back': 's0'}, 'front', {'*': c['rind']},
              {'front': front, 'back': lambda: path(oct(.9), c['pale']) + path(oct(.82), c['rind']) + ''.join(path(f'M-1.6 0L-3 -20H3L1.6 0Z', c['stripe']).replace('<path', f'<path transform="rotate({k*45})"') for k in range(8)),
               **{f's{i}': rind(i) for i in range(8)}}, last=('back',))
    eye = [(-7, 0), (7, 0)] + [(8.5 * math.cos(t), -8 - 8 * math.sin(t)) for t in np.linspace(-.3, math.pi + .3, 17)]
    ea = lambda: ell(0, -8.4, 5.6, 5.6, '#FFFFFF') + ell(0, -7.6, 2.8, 3.4, K, True)
    arm = [(-3, 0), (3, 0), (4, -8), (9, -12), (6, -13), (7, -17), (3, -14.5), (0, -17), (-1, -13), (-4, -13), (-2, -8)]
    fl = [Flat(eye, c['rind'], ea, S, 's3', 0, 0, 90, 12, tag='A', name='눈'),
          Flat(eye, c['rind'], ea, S, 's5', 0, 0, -90, 12, tag='B', name='눈'),
          Flat(arm, c['rind'], None, S, 's2', 0, 3, 90, 6, tag='C', name='손'),
          Flat(arm, c['rind'], None, S, 's6', 0, 3, -90, 6, flip=True, tag='D', name='손'),
          Flat(feet(13, 14, 10, 25, True), c['rind'], None, S, 's0', kind='feet', tag='E', name='물갈퀴 발')]
    return [S], fl


# 6. 딸기 고슴도치
def mk_saekom(c):
    V, F = rings([(0, ring(6, 19)), (42, ring(6, 30))])
    def seed(s):
        return lambda: ''.join(path(f'M{x} {y-1.6}Q{x+1.3} {y+.6} {x} {y+1.4}Q{x-1.3} {y+.6} {x} {y-1.6}Z', c['seed']) for x, y in scatter(s, 11, 13, 17, 7))
    def front():
        return (path('M-18 24L-18 -3Q-13 -14 -7 -9Q0 -17 7 -9Q13 -14 18 -3V24Z', c['face']) + ell(-6.6, -1, 1.7, 2.1, K, True) + ell(6.6, -1, 1.7, 2.1, K, True)
                + ell(0, 4.6, 2.9, 2.2, K, True) + line('M-2.8 9.4Q0 11.8 2.8 9.4') + ell(-8.6, 5, 2.2, 1.5, c['cheek']) + ell(8.6, 5, 2.2, 1.5, c['cheek'])
                + ''.join(path(f'M{x} -18.6Q{x+1.1} -16.6 {x} -15.8Q{x-1.1} -16.6 {x} -18.6Z', c['seed']) for x in (-9, 0, 9)))
    T = {'bottom': 'r0_0', 'top': 'r0_0', 'r0_1': 'r0_0', 'r0_2': 'r0_1', 'r0_5': 'r0_0', 'r0_4': 'r0_5', 'r0_3': 'r0_4'}
    S = Solid(V, F, T, 'r0_0', {'*': c['body'], 'top': c['leaf']}, {'r0_0': front, **{f'r0_{i}': seed(i) for i in range(1, 6)}}, last=('top',))
    leaf = [((22 if i % 2 == 0 else 13) * math.cos(math.pi * i / 6), (22 if i % 2 == 0 else 13) * math.sin(math.pi * i / 6)) for i in range(12)]
    spike = [(-16, 0), (16, 0), (18, -7), (12, -4.6), (10, -11), (5, -5.4), (0, -13), (-5, -5.4), (-10, -11), (-12, -4.6), (-18, -7)]
    spike = [(x * .72, y * .9) for x, y in spike]
    sp = lambda: line('M-8 -1L-10 -5M0 -1V-7M8 -1L10 -5', c['seed'], .8, False)
    stem = [(-3.5, 0), (3.5, 0), (2.4, -7), (4, -12), (-1, -13), (-2.4, -7)]
    fl = [Flat(leaf, c['leaf'], lambda: ''.join(line(f'M0 0L{17*math.cos(math.pi*i/3):.1f} {17*math.sin(math.pi*i/3):.1f}', c['leaf2'], .8, False) for i in range(6)) + '<!--B-->', S, 'top', 0, 0, 0, kind='lay', tag='A', name='잎'),
          Flat(stem, c['leaf2'], None, S, 'top', 0, 0, 0, 6, tag='B', name='꼭지'),
          Flat(spike, c['body2'], sp, S, 'r0_1', 0, -5, 90, 20, tag='C', name='가시'),
          Flat(spike, c['body2'], sp, S, 'r0_5', 0, -5, -90, 20, tag='D', name='가시'),
          Flat(spike, c['body2'], sp, S, 'r0_2', 0, -5, 90, 20, tag='E', name='가시'),
          Flat(spike, c['body2'], sp, S, 'r0_4', 0, -5, -90, 20, tag='F', name='가시'),
          Flat(feet(8, 11, 8, 23), c['face'], lambda: line('M-9.5 21.5V19.5M-6.5 21.5V19.5M6.5 21.5V19.5M9.5 21.5V19.5', K, .6), S, 'bottom', kind='feet', tag='G', name='발')]
    return [S], fl


# 7. 레몬 병아리
def mk_noreun(c):
    V, F = rings([(0, ring(6, 18)), (15, ring(6, 31)), (47, ring(6, 19))])
    pore = lambda s: (lambda: dots(scatter(s, 12, 13, 14, 6), c['pore'], .8, .8))
    def front():
        return (ell(-6.4, -3, 1.9, 2.3, K, True) + ell(6.4, -3, 1.9, 2.3, K, True) + path('M-3.8 1.4L0 -1L3.8 1.4L0 5.6Z', c['beak']) + line('M-3.8 1.4H3.8', K, .6)
                + ell(-10, 3.4, 2.6, 1.7, c['cheek']) + ell(10, 3.4, 2.6, 1.7, c['cheek']))
    def belly():
        return path('M-13 -20H13L8 0Q0 5 -8 0Z', c['belly']) + line('M-4 -5L-2 -3L0 -5L2 -3L4 -5', c['pore'], .7, False)
    T = {'top': 'r1_0', 'r0_0': 'r1_0', 'bottom': 'r0_0', 'r1_1': 'r1_0', 'r1_5': 'r1_0', 'r1_2': 'r1_1', 'r1_4': 'r1_5', 'r1_3': 'r1_2',
         **{f'r0_{i}': f'r1_{i}' for i in range(1, 6)}}
    S = Solid(V, F, T, 'r1_0', {'*': c['body'], 'top': c['body2']}, {'r1_0': front, 'r0_0': belly, **{f'r1_{i}': pore(i) for i in range(1, 6)}}, last=('bottom',))
    wing = [(-6, 0), (6, 0), (9, -7), (7, -12), (5, -9), (3, -14), (0, -10), (-3, -13), (-5, -7)]
    leaf = [(-3, 0), (3, 0), (4, -5), (12, -8), (17, -15), (9, -17), (2, -13), (-1, -6)]
    fl = [Flat(leaf, c['leaf'], lambda: line('M2 -4Q6 -11 13 -14', c['leaf2'], .8, False), S, 'top', 0, 0, 0, 6, tag='A', name='잎사귀'),
          Flat(wing, c['body2'], None, S, 'r1_1', 0, 3, 90, 11, tag='B', name='날개'),
          Flat(wing, c['body2'], None, S, 'r1_5', 0, 3, -90, 11, flip=True, tag='C', name='날개'),
          Flat(feet(9, 13, 9, 28, True), c['beak'], None, S, 'bottom', kind='feet', tag='D', name='발')]
    return [S], fl


# 8. 버섯 생쥐 (몸통 + 모자)
def mk_salgeum(c):
    sq = lambda w, d: [(-w, -d), (w, -d), (w, d), (-w, d)]
    V, F = rings([(0, sq(21, 18)), (31, sq(17, 15))])
    T = {'bottom': 'r0_0', 'top': 'r0_0', 'r0_1': 'r0_0', 'r0_3': 'r0_0', 'r0_2': 'r0_1'}
    def front():
        return (ell(-8, -2, 1.7, 2.2, K, True) + ell(8, -2, 1.7, 2.2, K, True) + ell(0, 2.6, 2, 1.6, c['nose']) + line('M0 4.2V6M-2.6 7Q-1.2 7.6 0 6Q1.2 7.6 2.6 7')
                + rect(-1.7, 7.4, 3.4, 3.2, '#FFFFFF', .5) + line('M-1.7 7.6V10.6H1.7V7.6M0 7.4V10.6', K, .4) + line('M-5 4L-11 2.6M-5 5.6L-11 6.6M5 4L11 2.6M5 5.6L11 6.6', K, .55)
                + ell(-12, 3.6, 2.2, 1.5, c['cheek']) + ell(12, 3.6, 2.2, 1.5, c['cheek']))
    S1 = Solid(V, F, T, 'r0_0', {'*': c['stem']}, {'r0_0': front}, last=('top',))
    V, F = rings([(0, sq(31, 28)), (9, sq(31, 28)), (29, sq(14, 13))])
    T = {'r1_0': 'top', 'r1_1': 'top', 'r1_2': 'top', 'r1_3': 'top', 'r0_0': 'r1_0', 'r0_1': 'r1_1', 'r0_2': 'r1_2', 'r0_3': 'r1_3', 'bottom': 'r0_2'}
    sp = {0: [(-15, 5, 5), (3, -2, 6.5), (18, 7, 4)], 1: [(-13, 6, 4.5), (3, -3, 6), (16, 6, 4)], 2: [(-9, 3, 6), (10, 4, 5)], 3: [(-12, 5, 5), (6, 0, 6.5)]}
    spots = lambda i: (lambda: ''.join(ell(x, y, r, r * .85, c['spot']) for x, y, r in sp[i]))
    gill = lambda: ''.join(line(f'M{21*math.cos(t):.1f} {18*math.sin(t):.1f}L{48*math.cos(t):.1f} {48*math.sin(t):.1f}', c['gill'], .6, False) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)) + rect(-17, -15, 34, 30, '#FFFFFF') + line('M-17 -15H17V15H-17Z', '#5D636B', .3) + text('몸통 자리', 0, 1.4, 4, '#5D636B', 600)
    S2 = Solid(V, F, T, 'top', {'*': c['cap'], 'bottom': c['under'], **{f'r0_{i}': c['cap2'] for i in range(4)}},
               {'top': lambda: ell(2, 0, 8, 7, c['spot']), 'bottom': gill, **{f'r1_{i}': spots(i) for i in range(4)}}, last=('bottom',), pos=(0, 0, 31))
    ear = [(-5, 0), (5, 0)] + [(9 * math.cos(t), -10 - 9 * math.sin(t)) for t in np.linspace(-.8, math.pi + .8, 19)]
    ea = lambda: ell(0, -10, 5.6, 5.6, c['cheek'])
    tail = [(-3, 0), (3, 0), (4, -8), (10, -14), (18, -14), (21, -19), (17, -21), (9, -19), (1, -13)]
    fl = [Flat(ear, c['stem'], ea, S2, 'r1_1', 3, -6, 60, 9, tag='A', name='귀'),
          Flat(ear, c['stem'], ea, S2, 'r1_3', -3, -6, -60, 9, tag='B', name='귀'),
          Flat(tail, c['nose'], None, S1, 'r0_1', 4, 6, 90, 5, tag='C', name='꼬리'),
          Flat(feet(10, 11, 13, 25), c['stem'], lambda: line('M-11.6 23.5V21M-8.4 23.5V21M8.4 23.5V21M11.6 23.5V21', K, .6), S1, 'bottom', kind='feet', tag='D', name='발')]
    return [S1, S2], fl


CAST = [
    dict(key='mallang', name='말랑', kind='두부 강아지', level='쉬움', say='간장 목욕을 좋아해요. 뛰면 온몸이 흔들려요.', skins=[
        ('하얀 두부', dict(body='#FBF1DC', patch='#E3BD8B', muz='#FFFDF6', sauce='#8A4B2A', ear='#C98D55', ear2='#E8BE93')),
        ('검은콩 두부', dict(body='#D9D3DC', patch='#8D8295', muz='#F6F3F7', sauce='#C4472F', ear='#5F5568', ear2='#A397AE'))]),
    dict(key='chamcham', name='참참', kind='삼각김밥 펭귄', level='쉬움', say='배 속에 어떤 속재료가 있는지는 비밀이에요.', skins=[
        ('김 옷', dict(nori='#26463F', nori2='#4B7168', belly='#FFFBF0', grain='#EADFC6', beak='#F2A03D', bow='#D9503F')),
        ('자색 고구마', dict(nori='#6B3F6E', nori2='#99709B', belly='#FFF4E0', grain='#EBD5B0', beak='#EFB64A', bow='#4E9A8B'))]),
    dict(key='tosil', name='토실', kind='식빵 고양이', level='보통', say='햇볕 드는 창가에서 노릇하게 낮잠을 자요.', skins=[
        ('우유 식빵', dict(crust='#C98545', crust2='#A9672E', crumb='#FBE7BF', crumb2='#F6DBA8', nose='#D9736A', cheek='#F0AE8E', butter='#F6CF4B')),
        ('쑥 식빵', dict(crust='#7E9150', crust2='#61733A', crumb='#E6EDC4', crumb2='#D8E2AE', nose='#C8695F', cheek='#EDB89A', butter='#F3D779'))]),
    dict(key='kkulkkeok', name='꿀꺽', kind='우유갑 송아지', level='보통', say='하루에 한 모금씩, 키가 쑥쑥 자라는 중이에요.', skins=[
        ('흰 우유', dict(body='#FFFDF7', spot='#4A4350', muz='#F4B9AE', nose='#B96A60', band='#3F86B5', horn='#E9CF9B', label='우유')),
        ('초코 우유', dict(body='#EAD2B4', spot='#75462C', muz='#F6E3CB', nose='#9A5F42', band='#8C4A33', horn='#F6E9C8', label='초코'))]),
    dict(key='teombeong', name='텀벙', kind='수박 개구리', level='보통', say='여름이 오면 씨 뱉기 대회를 열어요.', skins=[
        ('빨간 수박', dict(rind='#5DA653', stripe='#2F7340', pale='#EAF3CF', flesh='#EE6A5F')),
        ('노란 수박', dict(rind='#8DBB4E', stripe='#4D8439', pale='#F5F6D8', flesh='#F7CF4F'))]),
    dict(key='saekom', name='새콤', kind='딸기 고슴도치', level='보통', say='가시처럼 보여도 만지면 잼처럼 말랑해요.', skins=[
        ('빨간 딸기', dict(body='#E2493F', body2='#B9352F', seed='#F9D77A', face='#FCE6CB', cheek='#F2A08D', leaf='#6BAA4A', leaf2='#3F7D34')),
        ('블루베리', dict(body='#4F6DAE', body2='#384F88', seed='#B7C8EE', face='#F2E9DC', cheek='#E9A9A4', leaf='#7DB27A', leaf2='#4C8553'))]),
    dict(key='noreun', name='노른', kind='레몬 병아리', level='도전', say='하품을 하면 레몬 향기가 퍼져요.', skins=[
        ('레몬', dict(body='#FBDD4F', body2='#F3C22F', pore='#E3B22A', belly='#FFF3B8', beak='#EE8A33', cheek='#F6A65B', leaf='#6BAA4A', leaf2='#3F7D34')),
        ('자몽', dict(body='#F79A6B', body2='#EE7A4E', pore='#DF6B42', belly='#FFDCC4', beak='#F2B536', cheek='#EB5F52', leaf='#7DB05A', leaf2='#4B823B'))]),
    dict(key='salgeum', name='살금', kind='버섯 생쥐', level='도전', say='비 오는 날엔 모자를 우산처럼 써요. 몸통과 모자, 상자가 두 개!', skins=[
        ('주황 버섯', dict(stem='#F3E4CF', cap='#E27B3E', cap2='#C9622B', spot='#FFF1D8', under='#F6E2C4', gill='#D9B78E', nose='#D98880', cheek='#F0B3A0')),
        ('청록 버섯', dict(stem='#E4E0DC', cap='#3E8F8C', cap2='#2C7370', spot='#F6E9A8', under='#E8EFE2', gill='#A9C4B8', nose='#C98391', cheek='#EBB4B8'))]),
]
