"""Sinh trang tĩnh baovethiennhien.com, song ngữ: tiếng Việt ở /, tiếng Anh ở /en/.
Khuôn kỹ thuật lấy từ hocsauhocrong.com (17/12/2026).

    python3 _build/build.py            # bản công khai -> public/ (chỉ bài trang_thai: da_dang)
    python3 _build/build.py --preview  # bản xem thử -> _preview/ (có cả nháp, gắn noindex)

Hai phần: "Nhà mình và thiên nhiên" (người lớn, bài nl-NN) và "Học cùng con" (các mạch, xem data/mach.yaml).
Build DỪNG khi bài định đăng: thiếu trường, còn nhãn [Cần kiểm chứng], thiếu cờ chua_day_thu,
bài người lớn (nl-) hoặc bài nhạy cảm chưa có duyet_ngay (Peter duyệt từng bài), bài Việt chưa có bản Anh.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys

import markdown
import yaml

import luoi_thuc_an
import rung_3d

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://baovethiennhien.com'
TEN = 'baovethiennhien.com'
GIAY_PHEP = ('CC BY-NC-SA 4.0', 'https://creativecommons.org/licenses/by-nc-sa/4.0/')  # Peter chọn 17/12/2026
TRUONG_BAI = ['id', 'khoa', 'tieu_de', 'mo_ta', 'tuoi', 'phut', 'muc_tieu', 'trang_thai', 'kiem_ngay']
NHAN_CAM = ['[Cần kiểm chứng]', '[To verify]']
NHAN = {'Đã xác nhận': 'xac-nhan', 'Verified': 'xac-nhan', 'Suy luận': 'suy-luan', 'Inference': 'suy-luan',
        'Cần kiểm chứng': 'can-kiem-chung', 'To verify': 'can-kiem-chung',
        'Ví dụ giả định': 'suy-luan', 'Hypothetical example': 'suy-luan'}
NM = 'nha-minh'  # phần người lớn
P = {'home': ('/', '/en/'), 'nm': ('/nha-minh/', '/en/home-and-nature/'), 'hcc': ('/hoc-cung-con/', '/en/learn-with-your-child/'),
     'at': ('/an-toan/', '/en/safety/'), 'lt': ('/lo-trinh/', '/en/roadmap/'), 'tk': ('/tim-kiem/', '/en/search/'),
     'gt': ('/gioi-thieu/', '/en/about/'), 'ngp': ('/nguon-va-giay-phep/', '/en/sources-and-license/'),
     'rt': ('/rieng-tu/', '/en/privacy/')}
NAV = {'vi': [('home', 'Trang chủ'), ('nm', 'Nhà mình'), ('hcc', 'Học cùng con'), ('lt', 'Lộ trình'), ('tk', 'Tìm bài'),
              ('gt', 'Giới thiệu')],
       'en': [('home', 'Home'), ('nm', 'Home and nature'), ('hcc', 'Learn with your child'), ('lt', 'Roadmap'),
              ('tk', 'Search'), ('gt', 'About')]}
ANH_EM = [('hocsauhocrong.com', 'https://hocsauhocrong.com'), ('daynentang.com', 'https://daynentang.com'),
          ('anuongvandong.com', 'https://anuongvandong.com'), ('tamhonkhoe.com', 'https://tamhonkhoe.com'),
          ('tienganhcanban.com', 'https://tienganhcanban.com'), ('kynanglamviec.com', 'https://kynanglamviec.com'),
          ('trachnhiemxahoi.com', 'https://trachnhiemxahoi.com')]
HEADERS = '''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'none'
  X-Frame-Options: DENY
/lessons.json
  Access-Control-Allow-Origin: *
'''
e = html.escape
PHIEN_BAN_CSS = hashlib.sha1(b''.join(open(os.path.join(GOC, 'assets', f), 'rb').read() for f in ('style.css', 'in.js'))).hexdigest()[:8]
NHANH = {}
GHEP = {}  # bài cho con -> bài nl bố mẹ đọc trước (data/ghep.yaml)
TIEN_TO = {'nl-': NM}


class LoiNoiDung(Exception):
    pass


class Bai:
    def __init__(self, path, lang, slug_en):
        raw = open(path, encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
        if not m:
            raise LoiNoiDung(f'{path}: thiếu front matter')
        self.meta = yaml.safe_load(m.group(1)) or {}
        self.md = m.group(2).lstrip('\n')
        self.path = os.path.relpath(path, GOC)
        self.lang = lang
        self.id = str(self.meta.get('pair') or self.meta.get('id') or '')
        self.mach = next((v for k, v in TIEN_TO.items() if self.id.startswith(k)), None)
        self.url = (f'/{self.mach}/{self.id}/' if lang == 'vi' else f'/en/{slug_en.get(self.mach, "x")}/{self.id}/')
        self.title = str(self.meta.get('tieu_de', ''))
        self.cap = None

    @property
    def dang(self):
        return self.meta.get('trang_thai') == 'da_dang'


def doc_bai(slug_en):
    ds = []
    for lang, thu in (('vi', 'bai'), ('en', 'en')):
        d = os.path.join(GOC, 'content', thu)
        if os.path.isdir(d):
            ds += [Bai(os.path.join(d, f), lang, slug_en) for f in sorted(os.listdir(d)) if f.endswith('.md')]
    vi = {b.id: b for b in ds if b.lang == 'vi'}
    for b in ds:
        if b.lang == 'en' and b.id in vi:
            b.cap, vi[b.id].cap = vi[b.id], b
    return ds


def kiem_tra(b):
    loi = []
    if b.lang == 'vi':
        loi += [f'thiếu trường {k}' for k in TRUONG_BAI if b.meta.get(k) in (None, '', [])]
        if 'chua_day_thu' not in b.meta:
            loi.append('thiếu cờ chua_day_thu')
        if (b.meta.get('nhay_cam') or b.mach == NM) and not b.meta.get('duyet_ngay'):
            loi.append('bài người lớn / nhạy cảm chưa có duyet_ngay (Peter duyệt từng bài)')
        if not b.cap or not b.cap.dang:
            loi.append('chưa có bản tiếng Anh đã đăng (content/en/<id>.md)')
    elif not b.cap:
        loi.append('bản Anh không khớp bài Việt nào')
    if not b.mach:
        loi.append('mã bài không thuộc mạch nào')
    for n in NHAN_CAM:
        if n in b.md:
            loi.append(f'còn nhãn {n}')
    return loi


def md_html(text):
    text = re.sub(r'^  (?=[-*] )', '    ', text, flags=re.M)  # danh sách lồng thụt 2 dấu cách -> 4
    out = markdown.markdown(text, extensions=['tables', 'attr_list', 'sane_lists'])
    out = out.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    # Giá tham khảo đồ cần mua (17/12/2026): hiện trên web, ẩn khi in để bài vẫn vừa 1 trang A4
    out = re.sub(r'<p>(<strong>(?:Giá tham khảo|Reference prices)</strong>)', r'<p class="small no-print">\1', out)

    def nhan(m):
        lop = NHAN.get(m.group(1))
        return f'<span class="nhan {lop}">{e(m.group(1))}</span>' if lop else m.group(0)
    return re.sub(r'\[([^\[\]]{3,40})\](?!\()', nhan, out)


def trang(out, path, title, desc, body, lang='vi', alt=None, current=None, preview=False, nhap=False, toan=False):
    en = lang == 'en'
    cur = ' aria-current="page"'
    def muc(k, t):
        if NHANH.get(k):
            dang_o = bool(current) and any(current.startswith(m[en]) for m in NHANH[k] if m[en] not in ('/', ''))
            con = ''.join((f'<span class="nav-nhan">{e(m[2 + en])}</span>' if m[4] == 'nhan' else
                           f'<a href="{m[en]}"{" class=thut" if m[4] else ""}{cur if m[en] == current else ""}>{e(m[2 + en])}</a>')
                          for m in NHANH[k])
            return (f'<details class="nav-nhanh"><summary{" class=dang-o" if dang_o else ""}>{t}</summary>'
                    f'<div class="nav-con">{con}</div></details>')
        return f'<a href="{P[k][en]}"{cur if P[k][en] == current else ""}>{t}</a>'
    nav = ''.join(muc(k, t) for k, t in NAV[lang])
    if en:
        nav += f'<a class="lang" href="{alt or "/"}" hreflang="vi" lang="vi">Tiếng Việt</a>'
    else:
        nav += f'<a class="lang" href="{alt or "/en/"}" hreflang="en" lang="en">English</a>'
    full = title if TEN in title else f'{title} – {TEN}'
    robots = '<meta name="robots" content="noindex, nofollow">\n' if preview else ''
    hreflang = ''
    if alt:
        vi_p, en_p = (alt, path) if en else (path, alt)
        hreflang = (f'<link rel="alternate" hreflang="vi" href="{SITE}{vi_p}">\n'
                    f'<link rel="alternate" hreflang="en" href="{SITE}{en_p}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE}{vi_p}">\n')
    banner = ''
    if nhap:
        banner = ('<div class="nhap-banner"><div class="wrap"><p><strong>DRAFT</strong> – not published.</p></div></div>'
                  if en else '<div class="nhap-banner"><div class="wrap"><p><strong>BẢN NHÁP</strong> – chưa đăng '
                  'công khai.</p></div></div>')
    anh_em = ' · '.join(f'<a href="{u}">{t}</a>' for t, u in ANH_EM)
    if en:
        skip, nav_lab, brand = 'Skip to content', 'Main navigation', TEN
        foot = (f'<div><p><strong>{TEN}</strong> – Caring for nature starts at home: health, water, air and '
                f'everyday costs, and 20-minute outdoor lessons with your child. Free.</p>'
                f'<p>No ads, no cookies, no tracking, no accounts.</p></div>'
                f'<div><p><a href="{P["gt"][1]}">About</a> · <a href="{P["at"][1]}">Safety</a> · '
                f'<a href="{P["ngp"][1]}">Sources and license</a> · <a href="{P["rt"][1]}">Privacy</a></p>'
                f'<p>Content: <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a> · Peter Tran. '
                f'Logo and name: all rights reserved.</p></div>'
                f'<div><p>Sister sites: {anh_em}</p><p>The Vietnamese version is the original.</p></div>')
    else:
        skip, nav_lab, brand = 'Bỏ qua, đến nội dung', 'Điều hướng chính', TEN
        foot = (f'<div><p><strong>{TEN}</strong> – Bảo vệ thiên nhiên bắt đầu từ nhà mình: sức khỏe, nguồn nước, '
                f'không khí, chi phí gia đình, và bài 20 phút học cùng con ngoài trời. Miễn phí.</p>'
                f'<p>Không quảng cáo, không cookie, không theo dõi, không tài khoản.</p></div>'
                f'<div><p><a href="{P["gt"][0]}">Giới thiệu</a> · <a href="{P["at"][0]}">An toàn</a> · '
                f'<a href="{P["ngp"][0]}">Nguồn và giấy phép</a> · <a href="{P["rt"][0]}">Quyền riêng tư</a></p>'
                f'<p>Nội dung: <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a> · Peter Tran. '
                f'Logo và tên giữ mọi quyền.</p></div>'
                f'<div><p>Trang anh em: {anh_em}</p></div>')
    doc = f'''<!doctype html>
<html lang="{lang}" data-site="baovethiennhien" data-muc="giadinh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="Peter Tran">
{robots}<link rel="canonical" href="{SITE}{path}">
{hreflang}<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#1f6fb2">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/logo/baovethiennhien-logo-1024.png">
<link rel="stylesheet" href="/assets/style.css?v={PHIEN_BAN_CSS}">
<script src="/assets/in.js?v={PHIEN_BAN_CSS}" defer></script>
</head>
<body>
<a class="skip" href="#noi-dung">{skip}</a>
{banner}<header class="site-head">
  <div class="wrap">
    <a class="brand" href="{P["home"][en]}"><img src="/assets/logo/baovethiennhien-icon.svg" alt="" width="40" height="40">{brand}</a>
    <nav class="nav" aria-label="{nav_lab}">{nav}</nav>
  </div>
</header>
<main id="noi-dung"{' class="toan"' if toan else ''}><div class="wrap">
{body}
</div></main>
<footer class="site-foot"><div class="wrap"><div class="cols">{foot}</div></div></footer>
</body>
</html>
'''
    dich = os.path.join(out, path.lstrip('/'))
    if path.endswith('/'):
        dich = os.path.join(dich, 'index.html')
    os.makedirs(os.path.dirname(dich), exist_ok=True)
    with open(dich, 'w', encoding='utf-8') as f:
        f.write(doc)


def khoi_hinh(ma, lang):
    """Dải hình minh họa của bài: assets/hinh/<mã>-<n>-<lang>.svg (SVG do thread viết bài vẽ, nguồn ở /mnt/project-files/dot1/hinh/)."""
    thu_muc = os.path.join(GOC, 'assets', 'hinh')
    if not os.path.isdir(thu_muc):
        return ''
    tep = sorted(f for f in os.listdir(thu_muc) if re.fullmatch(rf'{re.escape(ma)}-\d+-{lang}\.svg', f))
    out = ''
    for f in tep:
        noi = open(os.path.join(thu_muc, f), encoding='utf-8').read()
        t = re.search(r'<title[^>]*>(.*?)</title>', noi, re.S)
        d = re.search(r'<desc[^>]*>(.*?)</desc>', noi, re.S)
        tieu = html.unescape(t.group(1)).strip() if t else ''
        alt = html.unescape(d.group(1)).strip() if d else tieu
        out += (f'<figure><img src="/assets/hinh/{f}" alt="{e(alt)}" width="360" height="220" loading="lazy">'
                f'<figcaption>{e(tieu)}</figcaption></figure>')
    return f'<div class="figs">{out}</div>' if out else ''


def ghi_lessons_json(out, dang):
    """Định dạng chung v1 (file 06 mục D). Chỉ bài tiếng Việt đã đăng; không xuất bài nhạy cảm chưa duyệt."""
    bai = []
    for b in sorted(dang, key=lambda x: (x.mach or '', x.meta.get('thu_tu', 999), x.id)):
        if not b.dang or b.lang != 'vi':
            continue
        m = b.meta
        x = dict(id=f'{m["khoa"]}/{b.id}', khoa=m['khoa'], cap=m.get('cap'), tieu_de=b.title,
                 mo_ta=str(m.get('mo_ta', '')), muc_tieu=[str(v) for v in m.get('muc_tieu', [])],
                 tuoi=str(m.get('tuoi', '')), phut=m.get('phut'), url=SITE + b.url,
                 chua_day_thu=bool(m.get('chua_day_thu', True)))
        if b.cap and b.cap.dang:
            x['url_en'] = SITE + b.cap.url
        vi = {y.id: y for y in dang if y.dang and y.lang == 'vi'}
        if GHEP.get(b.id) in vi:
            bm = vi[GHEP[b.id]]
            x['bo_me'] = dict(id=f'{bm.meta["khoa"]}/{bm.id}', tieu_de=bm.title, url=SITE + bm.url)
        cc = [vi[k] for k, v in GHEP.items() if v == b.id and k in vi]
        if cc:
            x['cung_con'] = [dict(id=f'{y.meta["khoa"]}/{y.id}', tieu_de=y.title, url=SITE + y.url) for y in cc]
        bai.append(x)
    d = dict(phien_ban='v1', site=TEN, giay_phep=GIAY_PHEP[0], so_bai=len(bai), bai=bai)
    with open(os.path.join(out, 'lessons.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)



# ---------- Hình lớn trang chủ: giọt nước chia đôi – nửa trên là nhà mình, nửa dưới là học cùng con ----------
def hinh_nha(nhom, mach, en):
    ink = '#1f2a48'
    s = ('<rect x="0" y="0" width="600" height="420" fill="#e3f0fb"/>'
         '<path d="M0 300 q50 -18 100 0 t100 0 t100 0 t100 0 t100 0 t100 0 V420 H0Z" fill="#9fcbef"/>'
         f'<path d="M210 230 L300 160 L390 230 V300 H210Z" fill="#fff" stroke="{ink}" stroke-width="4"/>'
         f'<path d="M190 236 L300 148 L410 236" fill="none" stroke="#1f6fb2" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<rect x="282" y="250" width="36" height="50" fill="#9fcbef" stroke="{ink}" stroke-width="3"/>')
    NGAN = {'vi': [['Góc nhìn', 'nền tảng'], ['Ăn uống,', 'tiêu dùng'], ['Quanh nhà,', 'nơi làm việc'], ['Thói quen', 'dài hạn'],
                   ['Đất, nước,', 'trời'], ['Sổ thiên', 'nhiên'], ['Nhân ái với', 'động vật'], ['Loài đặc trưng', 'Việt Nam']],
            'en': [['Foundations'], ['Food and', 'shopping'], ['Home and', 'work'], ['Lasting', 'habits'],
                   ['Earth, water,', 'sky'], ['Nature', 'notebook'], ['Kindness to', 'animals'], ['Species of', 'Vietnam']]}
    ngan = NGAN['en' if en else 'vi']

    def o(x, y, dong, href, ten):
        chu = ''.join(f'<text x="{x}" y="{y + 5 + 18 * i - 9 * (len(dong) - 1)}" text-anchor="middle" font-size="15">{e(d)}</text>'
                      for i, d in enumerate(dong))
        return (f'<a href="{href}" aria-label="{e(ten)}"><g class="k">'
                f'<rect x="{x - 66}" y="{y - 28}" width="132" height="56" rx="16" fill="#fff" stroke="{ink}" stroke-width="3"/>{chu}</g></a>')
    for i, n in enumerate(nhom):
        s += o(80 + 147 * i, 60 if i in (1, 2) else 84, ngan[i], n['duong_dan'][en], n['ten_en' if en else 'ten'])
    for i, m in enumerate(mach[:4]):
        s += o(80 + 147 * i, 360, ngan[4 + i], murl(m, en), m['ten_en' if en else 'ten'])
    lab = ('Home and nature at the top, learning with your child below' if en else
           'Phía trên: nhà mình và thiên nhiên. Phía dưới: học cùng con')
    cap = ('Top: four groups for adults, starting from your own home. Bottom: strands to learn outdoors with your child. Tap any box.'
           if en else 'Phía trên: bốn nhóm cho người lớn, bắt đầu từ chính nhà mình. Phía dưới: các mạch học cùng con. Bấm vào từng ô.')
    return f'<figure class="cay"><svg viewBox="0 0 600 420" role="group" aria-label="{lab}">{s}</svg><figcaption>{cap}</figcaption></figure>'


def murl(m, en):
    return f'/en/{m["slug_en"]}/' if en else f'/{m["slug"]}/'


def build(out, preview):
    data = yaml.safe_load(open(os.path.join(GOC, 'data', 'mach.yaml'), encoding='utf-8'))
    nhom, mach = data['nhom'], data['mach']
    for n in nhom:
        n['duong_dan'] = (P['nm'][0] + n['slug'] + '/', P['nm'][1] + n['slug_en'] + '/')
    for m in mach:
        TIEN_TO[m['tien_to']] = m['slug']
    NHANH.clear()
    NHANH['nm'] = [(P['nm'][0], P['nm'][1], 'Tổng quan', 'Overview', 0)] + \
        [(n['duong_dan'][0], n['duong_dan'][1], f'{n["so"]}. {n["ten"]}', f'{n["so"]}. {n["ten_en"]}', 0) for n in nhom] + \
        [(P['at'][0], P['at'][1], 'Góc an toàn', 'Safety corner', 0)]
    NHANH['hcc'] = [(P['hcc'][0], P['hcc'][1], 'Tất cả các mạch', 'All strands', 0)] + \
        [(murl(m, False), murl(m, True), m['ten'], m['ten_en'], 0) for m in mach]
    slug_en = {m['slug']: m['slug_en'] for m in mach}
    slug_en[NM] = 'home-and-nature'
    ds = doc_bai(slug_en)
    GHEP.clear(); GHEP.update(yaml.safe_load(open(os.path.join(GOC, 'data', 'ghep.yaml'), encoding='utf-8')) or {})
    loi_tong, dang = [], []
    for b in ds:
        if b.dang:
            loi = kiem_tra(b)
            if loi:
                loi_tong.append(f'{b.path}: ' + '; '.join(loi))
            dang.append(b)
        elif preview:
            dang.append(b)
    if loi_tong:
        raise LoiNoiDung('\n  ' + '\n  '.join(loi_tong))
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    shutil.copytree(os.path.join(GOC, 'assets'), os.path.join(out, 'assets'))
    for fn in ('favicon.svg', 'favicon.ico', 'apple-touch-icon.png'):
        shutil.copy(os.path.join(GOC, 'assets', 'logo', fn), os.path.join(out, fn))
    theo_id = {(b.lang, b.id): b for b in dang}
    chuoi = [[x[0] for x in n['bai']] for n in nhom] + [[x[0] for c in m.get('cap', []) for x in c['bai']] for m in mach]
    vi_tri = {ma: ch for ch in chuoi for ma in ch}
    da_co = set()

    def hai(key, t, d, b, cur=True, **kw):
        vi_p, en_p = P[key] if isinstance(key, str) else key
        trang(out, vi_p, t[0], d[0], b[0], 'vi', en_p, vi_p if cur else None, preview, **kw)
        trang(out, en_p, t[1], d[1], b[1], 'en', vi_p, en_p if cur else None, preview, **kw)
        da_co.update([vi_p, en_p])

    def truoc_sau(b, en):
        lang = 'en' if en else 'vi'
        ch = [x for x in vi_tri.get(b.id, []) if theo_id.get((lang, x)) and theo_id[(lang, x)].dang]
        if b.id not in ch:
            return ''
        i = ch.index(b.id)
        truoc = theo_id[(lang, ch[i - 1])] if i > 0 else None
        sau = theo_id[(lang, ch[i + 1])] if i + 1 < len(ch) else None
        if not (truoc or sau):
            return ''
        s = '<nav class="truoc-sau no-print" aria-label="' + ('Previous and next' if en else 'Bài trước, bài sau') + '">'
        if truoc:
            s += f'<a href="{truoc.url}">← {e(truoc.title)}</a>'
        if sau:
            s += f'<a class="sau" href="{sau.url}">{e(sau.title)} →</a>'
        return s + '</nav>'

    # ---- Trang bài ----
    for b in dang:
        m, en = b.meta, b.lang == 'en'
        gm = b.cap.meta if en and b.cap else m
        nl = b.mach == NM
        chua_txt = ('not yet field-tested' if en else 'chưa thử áp dụng') if nl else ('not yet tried at home' if en else 'chưa dạy thử')
        nhan_thu = (f'<span class="nhan can-kiem-chung">{chua_txt}</span>' if gm.get('chua_day_thu', True)
                    else f'<span class="nhan xac-nhan">{"tried at home" if en else "đã dạy thử"}</span>')
        nut = (f'<div class="print-row"><button class="btn btn-in" type="button" data-in>'
               f'{"Print on 1 A4 page" if en else "In 1 trang A4"}</button> {nhan_thu}</div>')
        body = md_html(b.md)
        body = body.replace('</h1>', '</h1>' + nut, 1) if b.md.startswith('# ') else f'<h1>{e(b.title)}</h1>{nut}{body}'
        hinh = khoi_hinh(b.id, b.lang)
        if hinh:
            mocs = ['<p><strong>Talk (', '<p><strong>Try this week'] if en else ['<p><strong>Nói (', '<p><strong>Thử trong tuần']
            moc = next((m for m in mocs if m in body), None)
            body = body.replace(moc, hinh + moc, 1) if moc else body + hinh
        body = f'<article class="lesson">{body}</article>'
        if nl:
            n = next((n for n in nhom if any(x[0] == b.id for x in n['bai'])), None)
            if n:
                body = (f'<p class="small no-print"><a href="{P["nm"][en]}">{"Home and nature" if en else "Nhà mình và thiên nhiên"}</a> › '
                        f'<a href="{n["duong_dan"][en]}">{e(n["ten_en" if en else "ten"])}</a></p>' + body)
        lg = 'en' if en else 'vi'
        if not nl and GHEP.get(b.id):
            bm = theo_id.get((lg, GHEP[b.id]))
            if bm and bm.dang:
                body += (f'<aside class="box ghep no-print"><strong>{"Parents read first" if en else "Bố mẹ đọc trước"}:</strong> '
                         f'<a href="{bm.url}">{e(bm.title)}</a> <span class="ma">{e(bm.id)}</span></aside>')
        if nl:
            cc = [theo_id.get((lg, k)) for k, v in GHEP.items() if v == b.id]
            cc = [x for x in cc if x and x.dang]
            if cc:
                body += (f'<aside class="box ghep no-print"><strong>{"Do it with your child" if en else "Làm cùng con"}:</strong><ul class="small">'
                         + ''.join(f'<li><a href="{x.url}">{e(x.title)}</a> <span class="ma">{e(x.id)}</span> · {e(str(x.meta.get("tuoi", "")).replace("-", "–"))} {"yrs" if en else "tuổi"}</li>' for x in cc)
                         + '</ul></aside>')
        if b.dang and b.id in luoi_thuc_an.BAI:
            body += luoi_thuc_an.noi(en)
        if b.dang and b.id in rung_3d.BAI:
            body += rung_3d.noi(en)
        if b.dang:
            body += truoc_sau(b, en)
        alt = b.cap.url if b.cap and b.cap in dang else None
        trang(out, b.url, b.title, str(m.get('mo_ta', b.title)), body, b.lang, alt, preview=preview, nhap=not b.dang)
        da_co.add(b.url)

    def dong_bai(items, en, lam_vi='Làm được', lam_en='You can'):
        s = ''
        for ma, t_vi, l_vi, t_en, l_en in items:
            bb = theo_id.get(('en' if en else 'vi', ma))
            t = e(t_en if en else t_vi)
            ten = f'<a href="{bb.url}">{t}</a>' if bb else t
            if bb and not bb.dang:
                ten += f' <span class="tag soon">{"draft" if en else "nháp"}</span>'
            s += (f'<li><span class="ma">{e(ma)}</span><span>{ten}<span class="lam">'
                  f'{lam_en if en else lam_vi}: {e(l_en if en else l_vi)}</span></span></li>')
        return f'<ul class="ds-bai">{s}</ul>'

    def so_dang(mas):
        return sum(1 for x in mas if theo_id.get(('vi', x)) and theo_id[('vi', x)].dang)

    # ---- Phần 1: Nhà mình và thiên nhiên ----
    for n in nhom:
        bodies = []
        for en in (False, True):
            k = (lambda a, b_: b_ if en else a)
            s = (f'<p class="eyebrow"><a href="{P["nm"][en]}">{k("Nhà mình và thiên nhiên", "Home and nature")}</a> · '
                 f'{k("Nhóm", "Group")} {n["so"]}</p><h1>{e(n[k("ten", "ten_en")])}</h1>'
                 f'<p class="lead">{e(n[k("mo_ta", "mo_ta_en")])}</p>'
                 '<p class="small muted">' + k('Danh sách là <strong>dự kiến</strong>. Mỗi bài được đọc duyệt riêng trước khi đăng; bài có link là bài đã đăng.',
                                               'This list is <strong>planned</strong>. Each article is reviewed on its own before publishing; linked titles are published.')
                 + '</p>' + dong_bai(n['bai'], en, 'Bạn làm được', 'You can'))
            bodies.append(s)
        hai(n['duong_dan'], (n['ten'], n['ten_en']), (n['mo_ta'], n['mo_ta_en']), bodies, cur=False)

    def the_nhom(n, en):
        d = so_dang([x[0] for x in n['bai']])
        tt = (f'{d} published' if d else 'In preparation') if en else (f'{d} bài đã đăng' if d else 'Đang soạn')
        return (f'<a class="card" href="{n["duong_dan"][en]}"><h3>{n["so"]}. {e(n["ten_en" if en else "ten"])}</h3>'
                f'<p class="small">{e(n["mo_ta_en" if en else "mo_ta"])}</p><span class="tag soon">{tt}</span></a>')

    hai('nm', ('Nhà mình và thiên nhiên', 'Home and nature'),
        ('Bốn nhóm bài cho người lớn: đi từ sức khỏe, nguồn nước, không khí và chi phí của gia đình, rồi mới mở rộng.',
         'Four groups of articles for adults: starting from family health, water, air and costs, then widening out.'),
        ('<h1>Nhà mình và thiên nhiên</h1><p class="lead">Không hô khẩu hiệu. Mỗi bài bắt đầu từ một việc trong nhà: '
         'sức khỏe, nguồn nước, không khí, chi phí. Rồi mới mở ra bức tranh lớn hơn.</p>'
         '<div class="mach nhom-nl">' + ''.join(the_nhom(n, False) for n in nhom) + '</div>'
         '<div class="card"><h3>Một bài trông thế nào?</h3><ul class="small"><li>Tóm tắt 3 dòng, gắn với nhà mình.</li>'
         '<li>Bằng chứng nói gì, kèm nhãn Đã xác nhận / Suy luận và nguồn.</li><li>Hay hiểu sai.</li>'
         '<li>Làm gì tuần này: 3 việc, có ít nhất 1 việc không tốn tiền.</li><li>Khi học cùng con: nối sang bài cho trẻ.</li></ul></div>'
         f'<p><a href="{P["at"][0]}">Góc an toàn</a> dùng chung cho mọi bài. <a href="/ghep-bai/">Bảng ghép bài</a>: mỗi bài người lớn đi với bài nào của con.</p>',
         '<h1>Home and nature</h1><p class="lead">No slogans. Each article starts from something in your home: health, '
         'water, air, costs. Then it opens out to the bigger picture.</p>'
         '<div class="mach nhom-nl">' + ''.join(the_nhom(n, True) for n in nhom) + '</div>'
         '<div class="card"><h3>What does an article look like?</h3><ul class="small"><li>A 3-line summary tied to your home.</li>'
         '<li>What the evidence says, labelled Verified / Inference with sources.</li><li>Common misunderstandings.</li>'
         '<li>This week: 3 actions, at least 1 of them free.</li><li>With your child: a link to a children\'s lesson.</li></ul></div>'
         f'<p>The <a href="{P["at"][1]}">safety corner</a> applies to every article. <a href="/en/matching/">Matching table</a>: which children\'s lessons go with each article.</p>'))

    # ---- Phần 2: Học cùng con ----
    for m in mach:
        bodies = []
        for en in (False, True):
            k = (lambda a, b_: b_ if en else a)
            s = (f'<p class="eyebrow"><a href="{P["hcc"][en]}">{k("Học cùng con", "Learn with your child")}</a> · '
                 f'{k("Bậc", "Level")} {e(m[k("bac", "bac_en")])}</p><h1>{e(m[k("ten", "ten_en")])}</h1>'
                 f'<p class="lead">{e(m[k("gioi_thieu", "gioi_thieu_en")])}</p>')
            if m.get('cap'):
                s += ('<p class="small muted">' + k('Danh sách là <strong>dự kiến</strong>. Bài có link là bài đã đăng.',
                                                   'This list is <strong>planned</strong>. Linked titles are published.') + '</p>')
                for c in m['cap']:
                    s += f'<h2 class="cap-h">{e(c[k("ten", "ten_en")])}</h2>' + dong_bai(c['bai'], en, 'Con làm được', 'Your child can')
            else:
                s += '<div class="box"><p>' + k('Mạch này đang soạn. Thứ tự làm xem ở trang Lộ trình.',
                                               'This strand is in preparation. See the Roadmap for the order of work.') + \
                     f' <a href="{P["lt"][en]}">{k("Lộ trình", "Roadmap")}</a></p></div>'
            if m['slug'] == 'he-sinh-thai':
                s += luoi_thuc_an.noi(en) + rung_3d.noi(en)
            s += (f'<p class="small">{k("Trước mỗi buổi ngoài trời, đọc", "Before any outdoor session, read the")} '
                  f'<a href="{P["at"][en]}">{k("Góc an toàn", "safety corner")}</a>.</p>')
            bodies.append(s)
        hai((murl(m, False), murl(m, True)), (m['ten'], m['ten_en']), (m['mo_ta'], m['mo_ta_en']), bodies, cur=False)

    def the_mach(m, en):
        d = so_dang([x[0] for c in m.get('cap', []) for x in c['bai']])
        tt = (f'{d} published' if d else 'In preparation') if en else (f'{d} bài đã đăng' if d else 'Đang soạn')
        return (f'<a class="card {m["lop"]}" href="{murl(m, en)}"><h3>{e(m["ten_en" if en else "ten"])}</h3>'
                f'<p class="small">{e(m["mo_ta_en" if en else "mo_ta"])}</p><p class="small muted">'
                f'{"Level" if en else "Bậc"} {e(m["bac_en" if en else "bac"])}</p><span class="tag soon">{tt}</span></a>')

    def bang_ghep(en):
        lg = 'en' if en else 'vi'
        k = (lambda a_, b_: b_ if en else a_)
        hang = ''
        for nmid in sorted({v for v in GHEP.values()}, key=lambda z: int(z.split('-')[1])):
            bm = theo_id.get((lg, nmid))
            if not (bm and bm.dang):
                continue
            con = [theo_id.get((lg, kk)) for kk, v in GHEP.items() if v == nmid]
            con = [x for x in con if x and x.dang]
            hang += (f'<tr><td><a href="{bm.url}">{e(bm.title)}</a> <span class="ma">{e(nmid)}</span></td><td><ul class="small">'
                     + ''.join(f'<li><a href="{x.url}">{e(x.title)}</a> <span class="ma">{e(x.id)}</span> · {e(str(x.meta.get("tuoi", "")).replace("-", "–"))}</li>' for x in con)
                     + '</ul></td></tr>')
        return (f'<h1>{k("Ghép bài: bố mẹ đọc, con làm", "Matching: parents read, children do")}</h1>'
                f'<p class="lead">{k("Mỗi dòng là một chủ đề: bên trái là bài bố mẹ đọc trước, bên phải là các bài làm cùng con. Số tuổi ở cuối mỗi bài.", "Each row is one topic: on the left the article parents read first, on the right the lessons to do with your child, with ages.")}</p>'
                f'<table class="ghep-bang"><thead><tr><th>{k("Bố mẹ đọc trước", "Parents read first")}</th><th>{k("Làm cùng con", "Do with your child")}</th></tr></thead><tbody>{hang}</tbody></table>'
                f'<p class="small muted">{k("Ứng dụng có thể đọc cặp ghép này trong", "Apps can read these pairs in")} <a href="/lessons.json">/lessons.json</a> ({k("trường", "fields")} bo_me, cung_con).</p>')

    hai(('/ghep-bai/', '/en/matching/'), ('Ghép bài: bố mẹ đọc, con làm', 'Matching: parents read, children do'),
        ('Bảng ghép mỗi bài người lớn với các bài làm cùng con cùng chủ đề.', 'Each adult article matched with the children\'s lessons on the same topic.'),
        [bang_ghep(False), bang_ghep(True)], cur=False)

    hai('hcc', ('Học cùng con', 'Learn with your child'),
        ('Bài 20 phút để bố mẹ dẫn con quan sát, chăm sóc và hiểu thiên nhiên Việt Nam.',
         '20-minute lessons for parents to help children observe, care for and understand nature in Vietnam.'),
        ('<h1>Học cùng con</h1><p class="lead">Mỗi buổi 20 phút, vật liệu có sẵn trong nhà. Con chạm, nhìn, đo trước; '
         'tên gọi và kiến thức đến sau.</p><p class="box"><strong>Tìm bài bố mẹ đọc trước cho từng bài của con:</strong> <a href="/ghep-bai/">Bảng ghép bài</a>.</p><div class="mach">' + ''.join(the_mach(m, False) for m in mach) + '</div>'
         '<div class="two"><div class="card"><h3>Một bài trông thế nào?</h3><ul class="small"><li>Vừa một trang A4, 20–25 phút, có bản 10 phút.</li>'
         '<li>Một mục tiêu đo được: con làm được gì sau buổi học.</li><li>Câu hỏi cho con, kèm câu trả lời mẫu cho bố mẹ.</li>'
         '<li>Ô an toàn và biến thể "ban công, cửa sổ" cho ngày mưa.</li></ul></div>'
         '<div class="card"><h3>Vì sao bắt đầu bằng làm và cảm?</h3><p class="small">Một nghiên cứu năm 2017 cho thấy tiếp xúc, cảm xúc, '
         'ý nghĩa, lòng trắc ẩn và vẻ đẹp dự báo mức gắn bó với thiên nhiên; hoạt động thuần kiến thức thì không. '
         '<span class="nhan xac-nhan">Đã xác nhận</span> <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5423657">Lumber, Richardson, Sheffield 2017, PLOS ONE</a></p></div></div>',
         '<h1>Learn with your child</h1><p class="lead">20 minutes a session, with things you already have. Your child touches, '
         'looks and measures first; names and facts come after.</p><p class="box"><strong>Find the parents\' article for each lesson:</strong> <a href="/en/matching/">Matching table</a>.</p><div class="mach">' + ''.join(the_mach(m, True) for m in mach) + '</div>'
         '<div class="two"><div class="card"><h3>What does a lesson look like?</h3><ul class="small"><li>One A4 page, 20–25 minutes, with a 10-minute version.</li>'
         '<li>One measurable goal: what your child can do afterwards.</li><li>Questions for your child, with model answers for parents.</li>'
         '<li>A safety box and a "balcony or window" version for rainy days.</li></ul></div>'
         '<div class="card"><h3>Why start with doing and feeling?</h3><p class="small">A 2017 study found that contact, emotion, '
         'meaning, compassion and beauty predicted nature connectedness, while knowledge-based activities did not. '
         '<span class="nhan xac-nhan">Verified</span> <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5423657">Lumber, Richardson, Sheffield 2017, PLOS ONE</a></p></div></div>'))

    # ---- Góc an toàn ----
    hai('at', ('Góc an toàn', 'Safety corner'),
        ('Quy tắc an toàn dùng chung cho mọi bài ngoài trời và trong nhà.', 'Safety rules shared by every outdoor and indoor lesson.'),
        ('<h1>Góc an toàn</h1><p class="lead">Đọc một lần trước buổi đầu tiên. Mỗi bài có thêm ô an toàn riêng.</p>'
         '<div class="box o-an-toan"><h2>Nước trước tiên</h2><p>WHO Việt Nam cho biết đuối nước vẫn là nguyên nhân tử vong hàng đầu ở trẻ em, '
         'nhất là 5–14 tuổi. Năm 2021 cả nước có 4.019 ca tử vong do đuối nước, 40% là trẻ dưới 14 tuổi. '
         '<span class="nhan xac-nhan">Đã xác nhận</span> <a href="https://www.who.int/vietnam/news/detail/25-07-2025-drowning-rates-not-reducing-fast-enough--says-the-moh--who-and-partners-on-world-drowning-prevention-day">WHO Việt Nam, 25/07/2025</a></p>'
         '<ul><li>Bài cho lớp 1–3 không có bước nào ở mép nước.</li><li>Gần ao, hồ, suối, biển, ruộng: người lớn đứng giữa con và mặt nước, trong tầm với.</li>'
         '<li>Xô, chậu, lu nước có bé nhỏ trong nhà: đổ hết hoặc đậy kín sau buổi học.</li></ul></div>'
         '<h2>Con vật và cây lạ</h2><ul><li>Nhìn, không bắt, không cầm: rắn, rết, ong, sâu róm, nhện, con vật bị thương.</li>'
         '<li>Không nếm lá, quả, nấm hái ngoài trời.</li><li>Rửa tay bằng xà phòng sau khi chạm đất, cây, con vật.</li></ul>'
         '<h2>Thời tiết</h2><ul><li>Trời nắng gắt hoặc có giông sét: chuyển sang bản "ban công, cửa sổ".</li><li>Mang nước uống, mũ.</li></ul>'
         '<h2>Trong nhà</h2><ul><li>Không dùng điện lưới, pin lithium, nước sôi, lửa, hoá chất tẩy rửa trong bài cho trẻ.</li>'
         '<li>Kéo, dao cắt chai: người lớn làm. Vật nhỏ, pin cúc áo để xa bé dưới 3 tuổi.</li></ul>'
         '<h2>Ứng dụng và vị trí</h2><p>Trẻ dưới 13 tuổi dùng sổ giấy. Nếu con lớn dùng ứng dụng nhận dạng loài, bố mẹ đi cùng và tắt chia sẻ vị trí.</p>',
         '<h1>Safety corner</h1><p class="lead">Read once before the first session. Each lesson has its own safety box too.</p>'
         '<div class="box o-an-toan"><h2>Water first</h2><p>WHO Viet Nam reports that drowning remains a leading cause of death among children, '
         'particularly those aged 5 to 14. In 2021 Viet Nam recorded 4,019 drowning deaths, 40% of them children under 14. '
         '<span class="nhan xac-nhan">Verified</span> <a href="https://www.who.int/vietnam/news/detail/25-07-2025-drowning-rates-not-reducing-fast-enough--says-the-moh--who-and-partners-on-world-drowning-prevention-day">WHO Viet Nam, 25 July 2025</a></p>'
         '<ul><li>Lessons for grades 1–3 have no steps at the water\'s edge.</li><li>Near ponds, lakes, streams, the sea or rice fields: an adult stands between the child and the water, within arm\'s reach.</li>'
         '<li>Buckets, basins and water jars with a toddler at home: empty or cover them after the lesson.</li></ul></div>'
         '<h2>Animals and unknown plants</h2><ul><li>Look, do not catch or hold: snakes, centipedes, bees, hairy caterpillars, spiders, injured animals.</li>'
         '<li>Never taste leaves, fruit or mushrooms picked outdoors.</li><li>Wash hands with soap after touching soil, plants or animals.</li></ul>'
         '<h2>Weather</h2><ul><li>Strong sun or thunderstorms: switch to the "balcony or window" version.</li><li>Bring water and a hat.</li></ul>'
         '<h2>Indoors</h2><ul><li>No mains electricity, lithium batteries, boiling water, flames or cleaning chemicals in children\'s lessons.</li>'
         '<li>Scissors and knives for cutting bottles: adults only. Keep small items and button batteries away from under-3s.</li></ul>'
         '<h2>Apps and location</h2><p>Children under 13 use a paper notebook. If an older child uses a species app, a parent goes with them and turns off location sharing.</p>'))

    # ---- Trang chủ ----
    def bat_dau(en):
        k = (lambda a, b_: b_ if en else a)
        o = [(n['duong_dan'][en], f'{n["so"]}. ' + n[k('ten', 'ten_en')], k('Người lớn', 'Adults')) for n in nhom]
        o += [(murl(mach[0], en), mach[0][k('ten', 'ten_en')], k('Học cùng con · đợt 1', 'With your child · batch 1')),
              (P['at'][en], k('Góc an toàn', 'Safety corner'), k('Đọc trước buổi đầu', 'Read before the first session'))]
        return ('<section class="band"><div class="rong"><h2>' + k('Bắt đầu từ đâu?', 'Where to start?') + '</h2><div class="bat-dau">'
                + ''.join(f'<a class="card" href="{u}"><strong>{e(t)}</strong><span class="small muted">{e(d)}</span></a>' for u, t, d in o)
                + luoi_thuc_an.the(en) + rung_3d.the(en) + '</div></div></section>')
    chu = {}
    for en in (False, True):
        k = (lambda a, b_: b_ if en else a)
        chu[en] = ('<section class="band hero-cay"><div class="rong"><div>'
                   f'<p class="eyebrow">{k("Tự học miễn phí · song ngữ", "Free self-study · bilingual")}</p>'
                   f'<h1>{k("Bảo vệ thiên nhiên, bắt đầu từ nhà mình", "Caring for nature starts at home")}</h1>'
                   '<p class="lead">' + k('Giữ thiên nhiên là giữ sức khỏe, nguồn nước, không khí và túi tiền của chính gia đình mình. '
                                          'Không hô khẩu hiệu: mỗi bài là một việc làm được trong tuần, và một buổi 20 phút ra ngoài cùng con.',
                                          'Caring for nature means caring for your own family\'s health, water, air and budget. No slogans: '
                                          'each article is something you can do this week, plus a 20-minute session outdoors with your child.') + '</p>'
                   f'<div class="cta"><a class="btn primary" href="{P["nm"][en]}">{k("Nhà mình và thiên nhiên", "Home and nature")}</a>'
                   f'<a class="btn" href="{P["hcc"][en]}">{k("Học cùng con", "Learn with your child")}</a></div></div>'
                   f'<img class="hero-logo" src="/assets/logo/baovethiennhien-logo.svg" alt="{k("Logo Bảo vệ thiên nhiên", "Bảo vệ thiên nhiên logo")}" width="280" height="300">'
                   '</div></section>' + bat_dau(en) +
                   '<section class="band dai-cay"><div class="rong">' + hinh_nha(nhom, mach, en) + '</div></section>'
                   '<section class="band"><div class="rong"><div class="two"><div class="card"><h3>' + k('Cách chúng tôi làm', 'How we work') + '</h3><ul class="small">'
                   + k('<li>Không bịa số liệu, nghiên cứu, đường link. Thông tin có nhãn Đã xác nhận (kèm nguồn) hoặc Suy luận.</li>'
                       '<li>Nguồn ưu tiên: văn bản pháp luật, WHO và cơ quan nhà nước, nghiên cứu có bình duyệt.</li>'
                       '<li>Không hù dọa: chỗ nào bằng chứng còn yếu, bài nói rõ.</li><li>Bài cho người lớn được đọc duyệt riêng từng bài.</li>',
                       '<li>No made-up figures, studies or links. Claims are labelled Verified (with source) or Inference.</li>'
                       '<li>Preferred sources: laws, WHO and government agencies, peer-reviewed research.</li>'
                       '<li>No scare stories: where evidence is weak, the article says so.</li><li>Adult articles are each reviewed before publishing.</li>')
                   + '</ul></div><div class="card"><h3>' + k('Site này không làm gì', 'What this site does not do') + '</h3><ul class="small">'
                   + k('<li>Không quảng cáo, không cookie, không theo dõi, không tài khoản.</li><li>Không bán hàng, không giới thiệu sản phẩm.</li>'
                       '<li>Không đưa tên, ảnh trẻ em lên site.</li>',
                       '<li>No ads, cookies, tracking or accounts.</li><li>No selling or product recommendations.</li>'
                       '<li>No children\'s names or photos.</li>') + '</ul></div></div></div></section>')
    hai('home', ('Bảo vệ thiên nhiên – baovethiennhien.com', 'Caring for nature – baovethiennhien.com'),
        ('Tự học miễn phí: giữ thiên nhiên là giữ sức khỏe, nguồn nước, không khí và chi phí của gia đình; bài 20 phút học cùng con.',
         'Free self-study: caring for nature means caring for your family\'s health, water, air and costs; 20-minute lessons with your child.'),
        (chu[False], chu[True]), toan=True)

    # ---- Lộ trình ----
    def lo_trinh(en):
        k = (lambda a, b_: b_ if en else a)
        s = (f'<h1>{k("Lộ trình", "Roadmap")}</h1><p class="lead">' + k('Kế hoạch tổng thể. Mốc thời gian là dự kiến.', 'The overall plan. Dates are planned, not promised.') + '</p>'
             '<ol class="buoc">' + k(
                 '<li><strong>Hạ tầng, logo, giao diện</strong> – 12/2026.</li>'
                 '<li><strong>Đợt 1</strong>: 4 bài Đất, nước, trời (lớp 4–5) và 4 bài nhóm 1 Góc nhìn nền tảng – đã đăng 12/2026.</li>'
                 '<li><strong>Nhóm 2–4</strong> cho người lớn: ăn uống và tiêu dùng, quanh nhà và nơi làm việc, thói quen dài hạn – đã đăng 12/2026.</li>'
                 '<li><strong>Đợt đầu của 6 mạch còn lại</strong> (Sổ thiên nhiên, Nhân ái với động vật, Loài đặc trưng Việt Nam, Hệ sinh thái, Nhà mình nhẹ tay, Nhà khoa học công dân) – đã đăng 12/2026, chưa dạy thử.</li>'
                 '<li><strong>Đợt 3</strong>: bậc tiếp theo của 6 mạch (lớp 4–5, 6–9 và 10–12) và 4 bài người lớn về nắng nóng, làm mát nhà, mưa ngập, cây xanh – đã đăng 12/2026, chưa dạy thử.</li>'
                 '<li><strong>Đợt 4</strong>: 12 bài lớp 1–3 cho Đất nước trời, Hệ sinh thái và Loài đặc trưng (voi, vượn má vàng, tê tê, bò tót) – đã đăng 12/2026, chưa dạy thử.</li>'
                 '<li><strong>Dạy thử tại nhà</strong> từ 01/2027, sửa bài theo kết quả; sau đó viết các bậc tiếp theo của mỗi mạch.</li>',
                 '<li><strong>Infrastructure, logo, design</strong> – December 2026.</li>'
                 '<li><strong>Batch 1</strong>: 4 Earth, water, sky lessons (grades 4–5) and 4 Foundations articles – published December 2026.</li>'
                 '<li><strong>Groups 2–4</strong> for adults: food and shopping, around home and work, lasting habits – published December 2026.</li>'
                 '<li><strong>First batch of the other 6 strands</strong> (Nature notebook, Kindness to animals, Species of Vietnam, Ecosystems, A gentle home, Citizen scientists) – published December 2026, not yet tried at home.</li>'
                 '<li><strong>Batch 3</strong>: the next levels of the 6 strands (grades 4–5, 6–9 and 10–12) and 4 adult articles on heat, cooling the home, flooding and trees – published December 2026, not yet tried at home.</li>'
                 '<li><strong>Batch 4</strong>: 12 lessons for grades 1–3 in Earth, water and sky, Ecosystems and Vietnam species (elephant, gibbon, pangolin, gaur) – published December 2026, not yet tried at home.</li>'
                 '<li><strong>Home trials</strong> from January 2027, then revise lessons; after that, the next levels of each strand.</li>') + '</ol>')
        s += f'<h2 class="lt-mach">{k("Phần 1 – Nhà mình và thiên nhiên", "Part 1 – Home and nature")}</h2>'
        for n in nhom:
            s += f'<h3 class="cap-h">{n["so"]}. <a href="{n["duong_dan"][en]}">{e(n[k("ten", "ten_en")])}</a></h3>' + dong_bai(n['bai'], en, 'Bạn làm được', 'You can')
        s += f'<h2 class="lt-mach">{k("Phần 2 – Học cùng con", "Part 2 – Learn with your child")}</h2>'
        for m in mach:
            s += (f'<h3 class="cap-h">{m["so"]}. <a href="{murl(m, en)}">{e(m[k("ten", "ten_en")])}</a></h3>'
                  f'<p class="small muted">{k("Bậc", "Level")} {e(m[k("bac", "bac_en")])} · {e(m[k("mo_ta", "mo_ta_en")])}</p>')
            for c in m.get('cap', []):
                s += dong_bai(c['bai'], en, 'Con làm được', 'Your child can')
        s += ('<h2>' + k('Cơ sở', 'Basis') + '</h2><ul>' + k(
            '<li>5 lối vào gắn bó với thiên nhiên: tiếp xúc, cảm xúc, ý nghĩa, lòng trắc ẩn, vẻ đẹp (Lumber và cộng sự, 2017).</li>'
            '<li>Giáo dục vì sự phát triển bền vững: UNESCO, ESD for 2030 (2020).</li>'
            '<li>Pháp luật: Luật Đa dạng sinh học 20/2008/QH12 (sửa bởi Luật 146/2025/QH15); Luật Bảo vệ môi trường 72/2020/QH14 (Điều 75, 79 về phân loại chất thải rắn sinh hoạt); Luật Chăn nuôi 32/2018/QH14 (Điều 69–72, đối xử nhân đạo với vật nuôi). Mỗi bài ghi ngày tra cứu.</li>',
            '<li>Five pathways to nature connectedness: contact, emotion, meaning, compassion, beauty (Lumber et al., 2017).</li>'
            '<li>Education for sustainable development: UNESCO, ESD for 2030 (2020).</li>'
            '<li>Vietnamese law: Biodiversity Law 20/2008/QH12 (amended by Law 146/2025/QH15); Law on Environmental Protection 72/2020/QH14 (Articles 75 and 79 on household waste sorting); Animal Husbandry Law 32/2018/QH14 (Articles 69–72 on humane treatment). Each article states when sources were checked.</li>')
              + '</ul><p class="small muted">' + k('Cập nhật: 17/12/2026.', 'Updated: 17 December 2026.') + '</p>')
        return s
    hai('lt', ('Lộ trình', 'Roadmap'), ('Kế hoạch tổng thể của baovethiennhien.com.', 'The overall plan for baovethiennhien.com.'),
        (lo_trinh(False), lo_trinh(True)))

    # ---- Mô hình lưới thức ăn ----
    lta = [{b.id: (b.url, e(b.title)) for b in dang if b.dang and b.lang == lg} for lg in ('vi', 'en')]
    hai(luoi_thuc_an.DUONG, [t['ten'] for t in luoi_thuc_an.T], [t['mo'] for t in luoi_thuc_an.T], [luoi_thuc_an.than(i, lta[i]) for i in (0, 1)], cur=False)

    # ---- Trò chơi 3D Rừng ngập mặn (trang tĩnh) ----
    rung_3d.chep(out)
    da_co.add(rung_3d.DUONG)

    # ---- Tìm bài ----
    chi_muc = {lg: [{'u': luoi_thuc_an.DUONG[i], 't': t['ten'], 'd': t['mo'], 'g': t['the'][2], 'm': ''},
                   {'u': rung_3d.DUONG, 't': rung_3d.THE[i][0], 'd': rung_3d.THE[i][1], 'g': rung_3d.THE[i][2], 'm': ''}]
               for i, (lg, t) in enumerate(zip(('vi', 'en'), luoi_thuc_an.T))}
    for b in dang:
        if b.dang:
            chi_muc[b.lang].append({'u': b.url, 't': b.title, 'd': str(b.meta.get('mo_ta', '')), 'g': b.mach, 'm': b.id})
    for lang in chi_muc:
        with open(os.path.join(out, f'chi-muc-{lang}.json'), 'w', encoding='utf-8') as f:
            json.dump(chi_muc[lang], f, ensure_ascii=False)
    hai('tk', ('Tìm bài', 'Search'), ('Tìm bài theo tên hoặc chủ đề.', 'Find articles by title or topic.'),
        ('<h1>Tìm bài</h1><div id="tim" data-chi-muc="/chi-muc-vi.json" data-don-vi="bài" data-het="Không thấy bài nào.">'
         '<label for="o-tim">Gõ tên bài hoặc chủ đề (không cần dấu)</label><input id="o-tim" type="search" autocomplete="off">'
         '<p id="kq-dem" class="small muted"></p><ul id="kq-tim" class="ds-bai"></ul></div>',
         '<h1>Search</h1><div id="tim" data-chi-muc="/chi-muc-en.json" data-don-vi="results" data-het="No results.">'
         '<label for="o-tim">Type a title or topic</label><input id="o-tim" type="search" autocomplete="off">'
         '<p id="kq-dem" class="small muted"></p><ul id="kq-tim" class="ds-bai"></ul></div>'))

    hai('gt', ('Giới thiệu', 'About'), ('Bảo vệ thiên nhiên là gì, ai viết, viết thế nào.', 'What this site is, who writes it and how.'),
        ('<h1>Giới thiệu</h1><p class="lead">baovethiennhien.com là trang tự học miễn phí của Peter Tran, cùng nhóm với '
         'hocsauhocrong.com và daynentang.com.</p><h2>Hai phần</h2><ul>'
         '<li><strong>Nhà mình và thiên nhiên</strong>: cho người lớn, đi từ sức khỏe, nguồn nước, không khí và chi phí gia đình.</li>'
         '<li><strong>Học cùng con</strong>: bài 20 phút để bố mẹ dẫn con quan sát, chăm sóc và hiểu thiên nhiên Việt Nam.</li></ul>'
         '<h2>Cách viết</h2><ul><li>Viết từng đợt 4 bài. Bài chưa dạy thử ghi rõ "chưa dạy thử".</li>'
         '<li>Không bịa số liệu, nghiên cứu, đường link. Thông tin có nhãn Đã xác nhận (kèm nguồn) hoặc Suy luận.</li>'
         '<li>Chỉ diễn giải luật hiện hành và hướng dẫn chính thức; không bình luận chính sách.</li>'
         '<li>Hình đều tự vẽ. Mỗi bài có bản tiếng Việt và tiếng Anh; bản tiếng Việt là bản gốc.</li></ul>'
         '<h2>Có dùng AI</h2><p>Bài được soạn với sự hỗ trợ của công cụ AI. Peter Tran đọc duyệt và chịu trách nhiệm nội dung.</p>',
         '<h1>About</h1><p class="lead">baovethiennhien.com is a free self-study site by Peter Tran, a sister site of '
         'hocsauhocrong.com and daynentang.com.</p><h2>Two parts</h2><ul>'
         '<li><strong>Home and nature</strong>: for adults, starting from family health, water, air and costs.</li>'
         '<li><strong>Learn with your child</strong>: 20-minute lessons for parents to help children observe, care for and understand nature in Vietnam.</li></ul>'
         '<h2>How articles are written</h2><ul><li>Written in batches of 4. Lessons not yet tried at home say so.</li>'
         '<li>No made-up figures, studies or links. Claims carry labels: Verified (with source) or Inference.</li>'
         '<li>Only current law and official guidance are explained; no policy commentary.</li>'
         '<li>All pictures are hand-drawn. Every article has a Vietnamese and an English version; the Vietnamese one is the original.</li></ul>'
         '<h2>Use of AI</h2><p>Articles are drafted with the help of AI tools. Peter Tran reviews them and is responsible for the content.</p>'))

    hai('ngp', ('Nguồn và giấy phép', 'Sources and license'), ('Giấy phép nội dung và cách dùng lại bài.', 'Content license and reuse.'),
        (f'<h1>Nguồn và giấy phép</h1><p>Nội dung dùng giấy phép <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a>: '
         f'được chia sẻ và chuyển thể, ghi tên Peter Tran và {TEN}, không dùng vào mục đích thương mại, giữ cùng giấy phép.</p>'
         '<p>Logo và tên "Bảo vệ thiên nhiên" giữ mọi quyền. Phông Baloo 2 và Be Vietnam Pro dùng giấy phép SIL OFL, tự host.</p>'
         '<p>Ảnh và dữ liệu loài của người khác chỉ dùng khi giấy phép cho phép (CC0, CC BY hoặc phạm vi công cộng) và ghi nguồn. '
         'Còn lại, bài chỉ dẫn link. Nguồn của từng bài ghi ở cuối bài.</p>'
         '<h2>Cho ứng dụng</h2><p>Danh sách bài đã đăng ở dạng máy đọc: <a href="/lessons.json">/lessons.json</a>.</p>',
         f'<h1>Sources and license</h1><p>Content is licensed under <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a>: '
         f'you may share and adapt it, credit Peter Tran and {TEN}, not use it commercially, and keep the same license.</p>'
         '<p>The logo and the name "Bảo vệ thiên nhiên" are all rights reserved. Baloo 2 and Be Vietnam Pro fonts are under the SIL OFL, self-hosted.</p>'
         '<p>Other people\'s photos and species data are used only when the license allows (CC0, CC BY or public domain), with credit. '
         'Otherwise articles only link to them. Each article lists its sources.</p>'
         '<h2>For apps</h2><p>Machine-readable list of published lessons: <a href="/lessons.json">/lessons.json</a>.</p>'), cur=False)

    hai('rt', ('Quyền riêng tư', 'Privacy'), ('Site không thu thập dữ liệu.', 'This site collects no data.'),
        ('<h1>Quyền riêng tư</h1><p>Site không có tài khoản, không cookie, không quảng cáo, không công cụ theo dõi, không bình luận. '
         'Ô tìm bài lọc ngay trên máy bạn, không gửi từ khoá đi đâu.</p><p>Site chạy trên Cloudflare Pages. Như mọi máy chủ web, '
         'Cloudflare có thể ghi nhật ký kỹ thuật (địa chỉ IP, thời điểm) để vận hành và chống tấn công.</p>',
         '<h1>Privacy</h1><p>No accounts, cookies, ads, tracking tools or comments. Search runs on your device; nothing is sent.</p>'
         '<p>The site runs on Cloudflare Pages. Like any web server, Cloudflare may keep technical logs (IP address, time) to operate the service and block attacks.</p>'), cur=False)

    trang(out, '/404.html', 'Không tìm thấy trang / Page not found', 'Trang không tồn tại.',
          '<h1>Không tìm thấy trang</h1><p>Trang này không có hoặc đã đổi địa chỉ.</p>'
          '<p><a class="btn primary" href="/">Về trang chủ</a></p><h2 lang="en">Page not found</h2>'
          '<p lang="en"><a class="btn" href="/en/">English home page</a></p>', 'vi', None, None, preview)
    with open(os.path.join(out, '_headers'), 'w', encoding='utf-8') as f:
        f.write(HEADERS + ('  X-Robots-Tag: noindex, nofollow\n' if preview else ''))
    with open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write('User-agent: *\nDisallow: /\n' if preview else f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    homnay = dt.date.today().isoformat()
    with open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{homnay}</lastmod></url>\n' for u in sorted(da_co))
                + '</urlset>\n')
    ghi_lessons_json(out, dang)
    return dang


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    a = ap.parse_args()
    out = os.path.join(GOC, '_preview' if a.preview else 'public')
    try:
        dang = build(out, a.preview)
    except LoiNoiDung as err:
        print('DỪNG BUILD:', err, file=sys.stderr)
        sys.exit(1)
    print(f'Đã build {len(dang)} bài -> {out}')


if __name__ == '__main__':
    main()
