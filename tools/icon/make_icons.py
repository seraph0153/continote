"""콘티노트 앱 아이콘(건반) 만들기.

python3 tools/icon/make_icons.py  ->  tools/icon/*.svg 와 docs/icons/*.png 를 새로 만든다.
PNG는 맥에 깔린 Chrome으로 그린다.

- app-180.png            아이폰·아이패드 홈 화면(네모 그대로, 기기가 모서리를 깎는다)
- app-192/256/512.png    맥 Dock·윈도용(둥근 네모와 여백·그림자까지 그려 둔다. 맥 Chrome은 이 그림을 그대로 쓴다)
- app-maskable-*.png     안드로이드용(가운데 안전 구역 안에 건반을 둔다)
- favicon-64.png         브라우저 탭
"""
import math, os, subprocess, tempfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DOCS_ICONS = os.path.join(ROOT, 'docs', 'icons')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

PAPER, CRIMSON, INK = '#f5f4f0', '#a1232d', '#1c1b19'


def background():
    return ('<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#2b2a27"/><stop offset="1" stop-color="#141412"/>'
            '</linearGradient></defs><rect width="1024" height="1024" fill="url(#bg)"/>')


def keys():
    """흰 건반 넷, 검은 건반 둘. 세 번째 흰 건반(기준 키)만 붉게."""
    x0, w, gap, top, bot, r = 148, 170, 20, 286, 792, 34
    s = []
    for i in range(4):
        x = x0 + i * (w + gap)
        fill = CRIMSON if i == 2 else PAPER
        s.append(f'<path d="M{x} {top} H{x+w} V{bot-r} Q{x+w} {bot} {x+w-r} {bot} H{x+r} Q{x} {bot} {x} {bot-r} Z" fill="{fill}"/>')
    for i in (1, 2):
        bx = x0 + i * (w + gap) - gap / 2 - 54
        s.append(f'<path d="M{bx-12:g} {top} H{bx+120:g} V{top+304} Q{bx+120:g} {top+326} {bx+98:g} {top+326} H{bx+10:g} Q{bx-12:g} {top+326} {bx-12:g} {top+304} Z" fill="{INK}"/>')
        s.append(f'<path d="M{bx:g} {top} H{bx+108:g} V{top+292} Q{bx+108:g} {top+312} {bx+88:g} {top+312} H{bx+20:g} Q{bx:g} {top+312} {bx:g} {top+292} Z" fill="#0d0d0c"/>')
    return ''.join(s)


def squircle(x, y, size, n=5.0, pts=360):
    """맥 아이콘의 둥근 네모(초타원)."""
    cx, cy, r = x + size / 2, y + size / 2, size / 2
    d = []
    for i in range(pts):
        t = 2 * math.pi * i / pts
        c, s = math.cos(t), math.sin(t)
        px = cx + r * math.copysign(abs(c) ** (2 / n), c)
        py = cy + r * math.copysign(abs(s) ** (2 / n), s)
        d.append(f"{'M' if i == 0 else 'L'}{px:.1f} {py:.1f}")
    return ' '.join(d) + 'Z'


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">{body}</svg>\n'


def full():
    return svg(background() + keys())


def maskable():
    k = 0.84  # 안드로이드가 동그랗게 깎아도 건반이 잘리지 않게
    return svg(background() + f'<g transform="translate({512*(1-k):g} {512*(1-k):g}) scale({k})">{keys()}</g>')


def mac():
    sq = squircle(100, 100, 824)
    return svg(
        f'<defs><clipPath id="sq"><path d="{sq}"/></clipPath>'
        '<filter id="sh" x="-20%" y="-20%" width="140%" height="140%">'
        '<feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000" flood-opacity="0.28"/></filter></defs>'
        f'<path d="{sq}" fill="#000" filter="url(#sh)"/>'
        f'<g clip-path="url(#sq)"><g transform="translate(100 100) scale({824/1024})">{background()}{keys()}</g></g>'
        f'<path d="{sq}" fill="none" stroke="#000" stroke-opacity="0.10" stroke-width="2"/>')


def tab():
    sq = squircle(0, 0, 1024)
    return svg(f'<defs><clipPath id="sq"><path d="{sq}"/></clipPath></defs>'
               f'<g clip-path="url(#sq)">{background()}{keys()}</g>')


def render(svg_path, png_path, size):
    tmp = tempfile.mkdtemp()
    try:
        html = os.path.join(tmp, 'r.html')
        with open(html, 'w') as f:
            f.write('<!doctype html><style>html,body{margin:0;background:transparent}'
                    f'img{{display:block;width:{size}px;height:{size}px}}</style>'
                    f'<img src="file://{svg_path}">')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
                        f'--user-data-dir={tmp}/p', '--default-background-color=00000000',
                        '--force-device-scale-factor=1', f'--window-size={size},{size}',
                        f'--screenshot={png_path}', f'file://{html}'],
                       check=True, capture_output=True, timeout=120)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sources = {'icon.svg': full(), 'icon-maskable.svg': maskable(), 'icon-mac.svg': mac(), 'icon-tab.svg': tab()}
    for name, text in sources.items():
        with open(os.path.join(HERE, name), 'w') as f:
            f.write(text)
    os.makedirs(DOCS_ICONS, exist_ok=True)
    jobs = [('icon.svg', 'app-180.png', 180),
            ('icon-mac.svg', 'app-192.png', 192), ('icon-mac.svg', 'app-256.png', 256), ('icon-mac.svg', 'app-512.png', 512),
            ('icon-maskable.svg', 'app-maskable-192.png', 192), ('icon-maskable.svg', 'app-maskable-512.png', 512),
            ('icon-tab.svg', 'favicon-64.png', 64)]
    for src, out, size in jobs:
        render(os.path.join(HERE, src), os.path.join(DOCS_ICONS, out), size)
        print(out, size)
