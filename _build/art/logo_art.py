"""Logo baovethiennhien.com – cùng họ huy hiệu với daynentang / tamhonkhoe / hocsauhocrong.

Khung chung: vòm xanh than, viền kem, dải băng tên, thanh dưới ghi EST. 2026.
Biểu tượng giữa (Peter chọn hướng B, 17/12/2026): chiếc lá, giọt nước và con chim. Màu: xanh dương + trắng.

    python3 _build/art/logo_art.py            # sinh 3 biến thể B1, B2, B3 vào _build/art/phuong-an/
    python3 _build/art/logo_art.py --chot B1  # sinh bộ logo chính thức vào assets/logo/
"""
import argparse
import os
import re
import subprocess
import sys

import cairosvg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textpath import centered

INTER = '/usr/share/fonts/opentype/inter/'
NAVY, CREAM, WHITE = '#1b2a41', '#fffdf8', '#ffffff'
BLUE, BLUE_D, BLUE_L, SKY = '#2f80c8', '#1f5f9e', '#9fcbef', '#d8ebfa'
ACCENT = BLUE

ARCH_OUT = 'M36 400 V186 A164 164 0 0 1 364 186 V400 Z'
ARCH_IN = 'M48 392 V186 A152 152 0 0 1 352 186 V392 Z'


def chim(x, y, s=1.0, mau=WHITE):
    """Chim nhỏ bay, hai cánh cong (hình chung, không phải loài cụ thể)."""
    return (f'<path d="M{x - 26 * s} {y - 4 * s} C{x - 16 * s} {y - 16 * s} {x - 6 * s} {y - 12 * s} {x} {y} '
            f'C{x + 6 * s} {y - 12 * s} {x + 16 * s} {y - 16 * s} {x + 26 * s} {y - 4 * s} '
            f'C{x + 14 * s} {y - 8 * s} {x + 6 * s} {y - 4 * s} {x} {y + 6 * s} '
            f'C{x - 6 * s} {y - 4 * s} {x - 14 * s} {y - 8 * s} {x - 26 * s} {y - 4 * s}Z" fill="{mau}"/>')


def giot(cx, top, h, mau):
    w = h * 0.62
    return (f'<path d="M{cx} {top} C{cx + w * 0.2} {top + h * 0.3} {cx + w / 2} {top + h * 0.48} {cx + w / 2} {top + h * 0.68} '
            f'A{w / 2} {w / 2} 0 0 1 {cx - w / 2} {top + h * 0.68} C{cx - w / 2} {top + h * 0.48} {cx - w * 0.2} {top + h * 0.3} {cx} {top}Z" fill="{mau}"/>')


def nen():
    return f'<rect x="0" y="0" width="400" height="440" fill="{NAVY}"/>'


def b1():
    """B1 – Lá lớn nghiêng, gân lá như dòng sông; giọt nước rơi từ chóp lá; chim bay phía trên."""
    troi = f'<circle cx="200" cy="200" r="150" fill="{BLUE_D}"/>'
    la = (f'<path d="M110 300 C96 220 150 140 286 118 C300 200 250 286 110 300Z" fill="{WHITE}"/>'
          f'<path d="M110 300 C160 250 210 196 280 124" stroke="{BLUE}" stroke-width="7" fill="none" stroke-linecap="round"/>'
          + ''.join(f'<path d="M{x} {y} q{a} {b} {c} {d}" stroke="{BLUE_L}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                    for px, py in ((150, 258), (180, 227), (210, 196), (240, 165))
                    for x, y, a, b, c, d in ((px, py, -4, -20, -2, -40), (px, py, 20, 4, 40, 2))))
    nuoc = giot(304, 150, 56, BLUE_L)
    return nen() + troi + la + nuoc + chim(150, 128, 1.1)


def b2():
    """B2 – Giọt nước lớn; bên trong là mầm hai lá trên mặt nước; chim bay ngang đỉnh giọt."""
    troi = f'<rect x="0" y="0" width="400" height="440" fill="{BLUE_D}"/>'
    g = giot(200, 70, 250, WHITE)
    d = re.search(r'd="([^"]+)"', g).group(1)
    nuoc = (f'<clipPath id="g2"><path d="{d}"/></clipPath><g clip-path="url(#g2)">'
            f'<path d="M100 262 q19 -12 37 0 t37 0 t37 0 t37 0 t37 0 t37 0 V340 H100Z" fill="{BLUE_L}"/></g>')
    mam = (f'<path d="M200 262 V200" stroke="{BLUE}" stroke-width="7" stroke-linecap="round"/>'
           f'<path d="M200 214 C176 214 156 198 152 172 C178 170 198 186 200 214Z" fill="{BLUE}"/>'
           f'<path d="M200 200 C224 198 246 180 250 152 C222 152 202 170 200 200Z" fill="{BLUE}"/>')
    return nen() + troi + g + nuoc + mam + chim(286, 120, 0.95)


def b3():
    """B3 – Hai chiếc lá chụm như đôi bàn tay nâng giọt nước; chim bay trên bầu trời xanh."""
    troi = f'<rect x="0" y="0" width="400" height="440" fill="{BLUE_D}"/><circle cx="200" cy="196" r="120" fill="{BLUE}"/>'
    la_trai = (f'<path d="M196 300 C132 300 82 260 72 196 C138 186 188 230 196 300Z" fill="{WHITE}"/>'
               f'<path d="M196 300 C160 262 120 228 78 200" stroke="{BLUE_L}" stroke-width="4" fill="none"/>')
    la_phai = (f'<path d="M204 300 C268 300 318 260 328 196 C262 186 212 230 204 300Z" fill="{WHITE}"/>'
               f'<path d="M204 300 C240 262 280 228 322 200" stroke="{BLUE_L}" stroke-width="4" fill="none"/>')
    nuoc = giot(200, 168, 92, SKY)
    return nen() + troi + la_trai + la_phai + nuoc + chim(200, 122, 1.15)


PHUONG_AN = {'B1': b1, 'B2': b2, 'B3': b3}


def svg(art, chu=True, icon=False):
    defs = f'<defs><clipPath id="c"><path d="{ARCH_IN}"/></clipPath></defs>'
    if icon:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 40 360 360">{defs}'
                f'<rect x="20" y="40" width="360" height="360" rx="64" fill="{NAVY}"/>'
                f'<g clip-path="url(#c)">{art}</g>'
                f'<path d="{ARCH_IN}" fill="none" stroke="{CREAM}" stroke-width="5"/></svg>')
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 428">{defs}'
         f'<path d="{ARCH_OUT}" fill="{NAVY}"/><g clip-path="url(#c)">{art}</g>'
         f'<path d="{ARCH_IN}" fill="none" stroke="{CREAM}" stroke-width="4"/>')
    if chu:
        t, _ = centered('BẢO VỆ THIÊN NHIÊN', INTER + 'Inter-Bold.otf', 24, 200.2, 362, 0.8)
        b, _ = centered('EST. 2026 · BAOVETHIENNHIEN.COM', INTER + 'Inter-SemiBold.otf', 13, 200, 412, 1.2)
        s += (f'<path d="M14 322 H386 L374 352 L386 382 H14 L26 352Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>'
              f'<rect x="27" y="392" width="346" height="30" fill="{NAVY}"/>'
              f'<path fill="{NAVY}" d="{t}"/><path fill="{BLUE_L}" d="{b}"/>')
    return s + '</svg>'


def ghi(path, noi_dung):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(noi_dung)


def png(svg_path, png_path, w):
    cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chot', choices=list(PHUONG_AN))
    a = ap.parse_args()
    goc = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if not a.chot:
        out = os.path.join(goc, '_build', 'art', 'phuong-an')
        for k, f in PHUONG_AN.items():
            p = os.path.join(out, f'logo-{k}.svg')
            ghi(p, svg(f()))
            png(p, p[:-4] + '.png', 512)
            pi = os.path.join(out, f'icon-{k}.svg')
            ghi(pi, svg(f(), icon=True))
            png(pi, pi[:-4] + '.png', 256)
        print('Đã sinh 3 biến thể ->', out)
        return
    art = PHUONG_AN[a.chot]()
    out = os.path.join(goc, 'assets', 'logo')
    ten = 'baovethiennhien'
    ghi(os.path.join(out, f'{ten}-logo.svg'), svg(art))
    ghi(os.path.join(out, f'{ten}-logo-khong-chu.svg'), svg(art, chu=False))
    ghi(os.path.join(out, f'{ten}-icon.svg'), svg(art, icon=True))
    ghi(os.path.join(out, 'favicon.svg'), svg(art, icon=True))
    for w in (512, 1024):
        png(os.path.join(out, f'{ten}-logo.svg'), os.path.join(out, f'{ten}-logo-{w}.png'), w)
    png(os.path.join(out, f'{ten}-icon.svg'), os.path.join(out, f'{ten}-icon-512.png'), 512)
    png(os.path.join(out, f'{ten}-icon.svg'), os.path.join(out, 'apple-touch-icon.png'), 180)
    png(os.path.join(out, f'{ten}-icon.svg'), '/tmp/fav48.png', 48)
    subprocess.run(['convert', '/tmp/fav48.png', '-define', 'icon:auto-resize=48,32,16',
                    os.path.join(out, 'favicon.ico')], check=True)
    print('Đã chốt', a.chot, '->', out)


if __name__ == '__main__':
    main()
