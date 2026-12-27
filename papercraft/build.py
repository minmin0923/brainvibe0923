"""A4 인쇄용 PDF를 만든다.  python3 papercraft/build.py  (shapely, numpy, playwright 필요)"""
import html, os, subprocess, sys, tempfile
import engine as e
import characters as C
from engine import *

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'templates', 'assets', 'fonts', 'PretendardVariable.woff2')
INK, MUTE, ACC, EDGE, SURF = '#111315', '#5D636B', '#0F6E5C', '#E4E6E9', '#F6F7F8'
AX, AY, AW, AH = 8, 33, 194, 199     # 도안 영역
pages = []


def t(s, x, y, size, col=INK, w=400, a='start'):
    return text(html.escape(s), x, y, size, col, w, a)


def add(inner):
    n = len(pages) + 1
    pages.append(f'<svg class="p" viewBox="0 0 210 297">{inner}{t(str(n), 202, 292.5, 3, MUTE, 500, "end")}'
                 f'{t("냉장고 마을 친구들 종이접기", 8, 292.5, 3, MUTE, 500)}</svg>')
    return n


def step_scene(S, F, tt, flats, bare, w, h, x, y):
    """상자가 둘이면 나란히 놓는다."""
    out, k = '', len(S)
    for i, s in enumerate(S):
        g, b = scene([s], [f for f in F if f.S is s] if flats else [], tt, bare)
        out += fit(g, b, x + i * w / k + 1, y, w / k - 2, h)
    return out


def steps(S, F, bare, net):
    y0, w = 236, 48.5
    s = f'<rect x="8" y="{y0}" width="194" height="51" rx="3" fill="{SURF}"/>'
    names = ', '.join(f'{f.tag} {f.name}' for f in F)
    cap = [('오리기', '굵은 실선을 따라 오려요.'), ('접기', '그림이 밖으로 오게 접어요.'),
           ('풀칠하기', '날개 숫자 순서대로 붙여요.'), ('꾸미기', '같은 글자 자리에 붙여요.')]
    for i, (a, b) in enumerate(cap):
        x = 8 + i * w
        if i:
            s += f'<path d="M{x} {y0+4}V{y0+42}" stroke="{EDGE}" stroke-width=".3"/>'
        s += t(f'{i+1}', x + 4, y0 + 6.5, 4, ACC, 800) + t(a, x + 8, y0 + 6.5, 3.6, INK, 700) + t(b, x + 4, y0 + 11, 2.7, MUTE)
        bx = (x + 4, y0 + 13, w - 8, 29)
        if i == 0:
            s += fit(net[0], net[1], *bx)
        elif i == 3:
            g, bb = scene(S, F, 1, bare)
            s += fit(g, bb, *bx)
        else:
            s += step_scene(S, F, .55 if i == 1 else 1, False, bare, bx[2], bx[3], bx[0], bx[1])
    return s + t('붙이는 조각: ' + names + ('. 몸통 윗면은 모자 밑 "몸통 자리"에 붙여요.' if len(S) > 1 else ''), 12, y0 + 47.6, 2.9, MUTE, 500)


def pattern(ch, title, sub, colors, bare=False):
    S, F = C.build(ch['key'], colors)
    items = {}
    for i, s in enumerate(S):
        marks = {}
        for f in F:
            if f.S is s and not (ch['key'] == 'saekom' and f.tag == 'B'):
                marks[f.face] = marks.get(f.face, '') + f.mark()
        items[f's{i}'] = (s.net_svg(bare, marks), s.outline)
    for i, f in enumerate(F):
        g = f.net_svg(bare)
        if ch['key'] == 'saekom' and f.tag == 'A':
            g += f'<path d="M-3 0H3L1.8 -6H-1.8Z" fill="#fff" fill-opacity=".6" stroke="{MUTE}" stroke-width=".25"/>' + text('B', 0, -1.6, 3.2, MUTE)
        items[f'f{i}'] = (g, f.outline)
    sheets = pack([(k, v[1]) for k, v in items.items()], AW, AH)
    s0 = S[0].outline.bounds
    first = None
    for i, sh in enumerate(sheets):
        head = (t(title, 8, 17, 9, INK, 800) + t(sub, 8, 24.5, 4, ACC, 700) + t(ch['say'] if not bare else '얼굴도 무늬도 마음대로 그려서 나만의 친구를 만들어요.', 8, 30, 3.3, MUTE)
                + t('난이도', 202, 13, 2.9, MUTE, 500, 'end') + t(ch['level'], 202, 18.6, 5, INK, 700, 'end')
                + t(f'조각 {len(items)}개' + (f' · {len(sheets)}장 중 {i+1}장' if len(sheets) > 1 else ''), 202, 24.5, 3.2, MUTE, 500, 'end'))
        bb = unary_union([q[3] for q in sh]).bounds
        ox, oy = AX + (AW - bb[2]) / 2, AY + (AH - bb[3]) / 2
        body = ''.join(f'<g transform="translate({ox+tx:.3f} {oy+ty:.3f}) rotate({a})">{items[k][0]}</g>' for k, a, (tx, ty), _ in sh)
        n = add(head + body + steps(S, F, bare, (S[0].net_svg(bare), s0)))
        first = first or n
    print(title, sub, len(sheets), '장')
    return first


def props():
    K = C.K
    items = [
        ('우산', '#DCEBF2', path('M-15 -22Q-13 -38 0 -39Q13 -38 15 -22Q11 -25 7.5 -22Q4 -25 0 -22Q-4 -25 -7.5 -22Q-11 -25 -15 -22Z', '#E27B3E') + line('M0 -41V-39M0 -22V-6Q0 -3 3.4 -3Q6 -3 6 -6', K, 1.4)),
        ('숟가락', '#FBE6D6', ell(0, -32, 6.5, 8.5, '#9AA7B2') + ell(-1.6, -34, 2, 3.6, '#D5DDE3') + rect(-1.6, -25, 3.2, 20, '#9AA7B2', 1.6)),
        ('주스', '#FFF3C9', rect(-8, -29, 16, 25, '#F2923C', 2) + rect(-8, -20, 16, 9, '#FFF6DF') + ell(0, -15.5, 3.4, 3.4, '#F2923C') + line('M2 -29L4 -38L9 -40', '#4E9A8B', 1.8)),
        ('풍선', '#E6EFDC', line('M0 -18Q4 -12 0 -3', K, .7) + ell(0, -29, 10, 11.5, '#D9503F') + path('M-2 -16.5H2L0 -19Z', '#D9503F') + ell(-3.6, -33, 1.8, 3, '#F3B0A4')),
        ('소풍 깃발', '#E3E4F2', line('M-11 -41V-3', '#8A5A3B', 2) + path('M-10 -40L13 -34L-10 -24Z', '#4F6DAE') + ell(-4.5, -33, 2.4, 2.4, '#FFF3C9')),
        ('그림책', '#F7DFE0', path('M0 -31Q-8 -36 -15 -32V-11Q-8 -14 0 -9Q8 -14 15 -11V-32Q8 -36 0 -31Z', '#FFFFFF') + line('M0 -31V-9M-12 -27H-4M-12 -23H-4M-12 -19H-6', K, .7) + path('M3 -17L7 -26L12 -17Z', '#6BAA4A')),
        ('돋보기', '#DDF0EA', ell(-2, -28, 10, 10, '#E0A83A') + ell(-2, -28, 7.4, 7.4, '#F2FAFF') + line('M5.6 -20L12 -11', '#8A5A3B', 3.4)),
        ('우쿨렐레', '#F4ECD9', rect(-1.7, -42, 3.4, 20, '#75462C', 1) + ell(0, -20, 6.6, 6, '#C98545') + ell(0, -11, 9, 7.6, '#C98545') + ell(0, -16, 2.6, 2.6, K, True) + line('M-3.6 -8.4H3.6', K, 1.1) + line('M-.6 -40V-8.6M.6 -40V-8.6', '#F4ECD9', .25)),
        ('도시락', '#E9E1F1', rect(-14, -27, 28, 20, '#C4472F', 3) + rect(-12, -25, 24, 16, '#FFFBF0', 2) + ell(-6, -17, 3.6, 3.6, '#26463F') + ell(-6, -17, 2, 2, '#F6CF4B') + rect(1, -23, 9, 5, '#F6CF4B', 1) + ell(4, -13, 2.6, 2.2, '#6FA04B') + ell(9, -13, 2.2, 2.2, '#E2493F')),
        ('내 이름표', '#FFFFFF', rect(-15, -30, 30, 17, '#FFFFFF', 3) + line('M-15 -27Q-15 -30 -12 -30H12Q15 -30 15 -27V-16Q15 -13 12 -13H-12Q-15 -13 -15 -16Z', '#0F6E5C', 1)),
        ('빈 소품', '#FFFFFF', ''), ('빈 소품', '#FFFFFF', '')]
    s = (t('소품 카드', 8, 17, 9, INK, 800) + t('친구들 손이나 옆에 붙여요', 8, 24.5, 4, ACC, 700)
         + t('아래 날개를 뒤로 접어 손에 붙이거나, 상자 옆면에 붙여요. 빈 카드에는 직접 그려요.', 8, 30, 3.3, MUTE))
    w = 40
    shape = Polygon([(-w / 2, 0), (w / 2, 0), (w / 2, -46), (-w / 2, -46)]).buffer(-6).buffer(6)
    pl = unary_union([shape, box(-10, -3, 10, 0)])
    for i, (nm, bg, art) in enumerate(items):
        x, y = 32 + (i % 4) * 48.6, 86 + (i // 4) * 68
        d = pts(pl.exterior.coords[:-1])
        s += (f'<g transform="translate({x} {y})"><path d="{d}" fill="{bg}"/><path d="M-10 0H10L8 8H-8Z" fill="{SURF}"/>{art}'
              f'<path d="{d}M-10 0L-8 8H8L10 0" fill="none" stroke="{e.CUT}" stroke-width=".35" stroke-linejoin="round"/>'
              f'<path d="M-9.6 0H9.6" stroke="{SURF}" stroke-width=".6"/><path d="M-10 0H10" stroke="{e.FOLD}" stroke-width=".3" stroke-dasharray="1.6 1.1"/>'
              + t('풀', 0, 5.4, 3, MUTE, 600, 'middle') + t(nm, 0, 13, 3, MUTE, 500, 'middle') + '</g>')
    return add(s)


def guide():
    s = t('만들기 전에', 8, 24, 11, INK, 800) + t('어른과 함께 읽어요', 8, 32, 4.4, ACC, 700)
    rows = [('종이', '160~200g 두꺼운 종이가 좋아요. 일반 종이(80g)도 되지만 쉽게 구겨져요.'),
            ('인쇄', 'A4, 배율 100%(실제 크기), 한 면만 인쇄해요. "용지에 맞춤"은 꺼 주세요.'),
            ('준비물', '가위, 딱풀(또는 종이용 풀), 다 쓴 볼펜, 자. 작은 곳은 핀셋이 있으면 편해요.'),
            ('안전', '가위질은 어른이 옆에서 봐 주세요. 작은 조각은 어린 동생 손에 닿지 않게 치워요.')]
    y = 48
    for a, b in rows:
        s += t(a, 8, y, 4.6, INK, 700) + t(b, 32, y, 3.9, INK) + f'<path d="M8 {y+5}H202" stroke="{EDGE}" stroke-width=".3"/>'
        y += 13
    s += t('선과 기호', 8, 112, 6, INK, 700)
    L = [(f'<path d="M0 0H20" stroke="{e.CUT}" stroke-width=".5"/>', '실선', '가위로 오려요.'),
         (f'<path d="M0 0H20" stroke="{e.FOLD}" stroke-width=".45" stroke-dasharray="1.6 1.1"/>', '점선', '그림이 바깥으로 오게 접어요.'),
         (f'<path d="M1 3L4 -4H16L19 3Z" fill="#FBE3C9" stroke="{e.CUT}" stroke-width=".3"/>' + t('1', 10, 1, 3.4, MUTE, 600, 'middle'), '숫자 날개', '풀칠하는 곳. 숫자 순서대로 옆면 안쪽에 붙여요.'),
         (f'<path d="M4 -3H16L14.6 3H5.4Z" fill="#fff" stroke="{MUTE}" stroke-width=".3"/>' + t('A', 10, 1.2, 3.4, MUTE, 700, 'middle'), '글자 자리', '같은 글자가 적힌 귀, 팔, 꼬리의 날개를 붙여요.')]
    for i, (g, a, b) in enumerate(L):
        yy = 124 + i * 12
        s += f'<g transform="translate(8 {yy-1.2})">{g}</g>' + t(a, 36, yy, 3.9, INK, 700) + t(b, 62, yy, 3.9, INK)
    s += t('깔끔하게 만드는 비결', 8, 182, 6, INK, 700)
    for i, b in enumerate(['오리기 전에 점선을 자에 대고 다 쓴 볼펜으로 그으면 반듯하게 접혀요.',
                           '귀, 팔, 꼬리의 날개는 그림 뒤쪽으로 접어요.',
                           '발판은 날개가 없어요. 글자 쪽에 풀칠해 상자 바닥 아래에 붙이고 발끝만 앞으로 내밀어요.',
                           '날개 하나를 붙일 때마다 열을 세며 꼭 눌러요. 마지막 뚜껑은 풀을 조금만 발라요.']):
        s += t(f'{i+1}', 8, 194 + i * 10, 4, ACC, 800) + t(b, 15, 194 + i * 10, 3.9, INK)
    s += t('크기 확인', 8, 246, 6, INK, 700) + t('인쇄한 뒤 자로 재어 보세요. 아래 선이 정확히 5cm면 알맞은 크기예요.', 8, 254, 3.9, INK)
    s += f'<path d="M8 262V268M58 262V268M8 265H58" stroke="{INK}" stroke-width=".5" fill="none"/>' + t('5cm', 62, 266.4, 3.9, INK, 700)
    return add(s)


def cover(idx):
    s = t('냉장고 마을 친구들', 8, 27, 14, INK, 800) + t('오리고 접고 붙여서 만드는 입체 종이접기', 8, 36, 5, ACC, 700)
    for i, ch in enumerate(C.CAST):
        col, row = i % 2, i // 2
        x, y = 8 + col * 99, 44 + row * 54
        s += f'<rect x="{x}" y="{y}" width="95" height="50" rx="3" fill="{SURF}"/>'
        for j, (nm, c) in enumerate(ch['skins']):
            g, b = scene(*C.build(ch['key'], c))
            s += fit(g, b, x + 4 + j * 45, y + 3, 42, 31)
        s += t(ch['name'], x + 5, y + 41, 5, INK, 800) + t(f"{ch['kind']} · {ch['level']}", x + 5 + len(ch['name']) * 5.4, y + 41, 3.3, MUTE, 500)
        a = idx[ch['key']]
        s += t(f'{ch["skins"][0][0]} {a[0]}쪽, {ch["skins"][1][0]} {a[1]}쪽, 색칠용 {a[2]}쪽', x + 5, y + 46.4, 3, INK)
    s += t(f'나만의 친구 빈 도안 {idx["blank"]}쪽부터', 8, 268, 4.2, INK, 700) + t(f'소품 카드 {idx["props"]}쪽', 107, 268, 4.2, INK, 700)
    s += t('처음이라면 말랑이나 참참부터 시작해요. 모든 캐릭터는 이 키트를 위해 새로 만든 창작 캐릭터예요.', 8, 276, 3.4, MUTE)
    return s


def main():
    pages.append('')            # 표지 자리
    guide()
    idx = {ch['key']: [] for ch in C.CAST}
    for ch in C.CAST:
        for nm, c in ch['skins']:
            idx[ch['key']].append(pattern(ch, ch['name'], f"{ch['kind']} · {nm}", c))
    e.LINE = True
    for ch in C.CAST:
        idx[ch['key']].append(pattern(ch, ch['name'], f"{ch['kind']} · 색칠용", ch['skins'][0][1]))
    for k, nm in (('mallang', '네모 친구'), ('tosil', '식빵 모양 친구'), ('saekom', '육각 친구')):
        ch = next(c for c in C.CAST if c['key'] == k)
        n = pattern(ch, '나만의 친구', nm + ' · 빈 도안', ch['skins'][0][1], bare=True)
        idx.setdefault('blank', n)
    e.LINE = False
    idx['props'] = props()
    last = list(pages)
    pages.clear()
    add(cover(idx))
    pages.extend(last[1:])
    doc = (f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>냉장고 마을 친구들 종이접기 도안</title><style>@font-face{{font-family:P;src:url("file://{os.path.abspath(FONT)}");font-weight:100 900}}'
           '@page{size:210mm 297mm;margin:0}body{margin:0;font-family:P}svg.p{display:block;width:210mm;height:297mm;break-after:page;overflow:hidden}svg.p:last-child{break-after:auto}</style>' + ''.join(pages))
    with tempfile.TemporaryDirectory() as d:
        h = os.path.join(d, 'k.html')
        open(h, 'w').write(doc)
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
              "await p.goto('file://'+process.argv[1]);await p.evaluate(()=>document.fonts.ready);"
              "await p.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true});await b.close()})()")
        subprocess.run(['node', '-e', js, h, os.path.join(HERE, 'fridge-friends-papercraft.pdf')], check=True)
    print(len(pages), '쪽')


if __name__ == '__main__':
    main()
