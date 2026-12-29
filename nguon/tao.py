#!/usr/bin/env python3
"""Dựng web vivuzo.com bằng 3 thứ tiếng, ra ngay thư mục gốc của kho. Chữ ở chu.json, bài chia sẻ ở bai.json,
nội dung ứng dụng ở ung-dung/, bản tải ở phat-hanh.json (lay.py cập nhật). Ảnh, font, trang.css là tệp tĩnh ở gốc kho.
Chữ dành cho máy tìm kiếm ở tim-kiem.json. sitemap.xml, robots.txt cũng do tệp này sinh ra.
Không sửa tay **/index.html."""
import html, json, os, re
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import hinh as H

GOC_WEB = 'https://vivuzo.com/'
EMAIL = 'support@vivuzo.com'
NN = ['vi', 'en', 'id']
# id trong nguon/ung-dung -> (đường dẫn, tên Vivuzo, màu, hình)
APP = {
    'trong-veo': ('play', 'Vivuzo Play', '#6D4AE8', '<path d="M196 156 L372 256 L196 356 Z" fill="#fff" stroke="#fff" stroke-width="36" stroke-linejoin="round"/>'),
    'lien-mach': ('cut', 'Vivuzo Cut', '#C8431F', '<g fill="none" stroke="#fff" stroke-width="30" stroke-linecap="round"><circle cx="170" cy="190" r="46"/><circle cx="170" cy="322" r="46"/><path d="M208 218L384 344M208 294L384 168"/></g>'),
    'ghi-dau': ('stamp', 'Vivuzo Stamp', '#0A6F6C', '<g fill="none" stroke="#fff" stroke-width="28" stroke-linejoin="round"><path d="M118 190H178L206 150H306L334 190H394V366H118Z"/><circle cx="256" cy="274" r="56"/></g>'),
    'nhe-tenh': ('clean', 'Vivuzo Clean', '#1A7A3D', '<path fill="#fff" d="M224 120C240 216 264 240 360 256C264 272 240 296 224 392C208 296 184 272 88 256C184 240 208 216 224 120ZM372 288C379 330 390 341 432 348C390 355 379 366 372 408C365 366 354 355 312 348C354 341 365 330 372 288Z"/>'),
}
e = lambda s: html.escape(str(s), quote=True)

def bieu_tuong(mau, hinh):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="115" fill="{mau}"/><g transform="translate(46 46) scale(.82)">{hinh}<circle cx="404" cy="108" r="34" fill="#FFC53D"/></g></svg>'
LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="26" fill="#FF6A45"/><path d="M22 32L42 70C47 80 55 79 59 68C64 54 68 45 74 39" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/><circle cx="80" cy="23" r="8" fill="#FFC53D"/></svg>'
def ban_tai(a, ph):
    """Bản mới nhất cho từng máy, cùng quy tắc với tao-trang.py."""
    kq = []
    for t in a.get('tai') or [dict(may='Android', tep=r'\.apk$'), dict(may='Windows', tep=r'\.(exe|msi)$')]:
        if t['may'] in a.get('dang_lam', {}): continue
        for r in sorted(ph.get(a.get('kho'), []), key=lambda r: r['ngay'], reverse=True):
            if not re.search(t.get('the', ''), r['the']): continue
            f = next((x for x in r['tep'] if re.search(t['tep'], x['ten'], re.I) and x['link'].startswith('https://github.com/vivuzo/')), None)
            if f: kq.append((t['may'], (re.search(r'\d+(\.\d+)*', r['the']) or [r['the']])[0], f['link'])); break
    return kq

# Khách vào trang gốc (tiếng Việt) lần đầu: đoán theo múi giờ rồi ngôn ngữ máy. Đã tự bấm chọn ngôn ngữ thì theo lựa chọn đó.
# Windows ở Việt Nam hay báo múi giờ Asia/Bangkok nên xét thêm danh sách ngôn ngữ. Máy tìm kiếm không bị chuyển.
NHO = "try{localStorage.setItem('vivuzo-nn','%s')}catch(e){}"
DOAN = r"""<script>(function(){var c=%s,l,z='',n=navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||''];
if(/(google|bing|yandex|duckduck|apple|twitter|telegram|linkedin|petal)bot|crawl|spider|facebookexternalhit|google-inspectiontool|googleother/i.test(navigator.userAgent))return;
if(document.referrer.indexOf(location.origin+'/')==0)return;
try{l=localStorage.getItem('vivuzo-nn')}catch(e){}
try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
if(!l){var d=String(n[0]).slice(0,2).toLowerCase();
if(/^Asia\/(Ho_Chi_Minh|Saigon)$/.test(z))l='vi';else if(/^Asia\/(Jakarta|Pontianak|Makassar|Ujung_Pandang|Jayapura)$/.test(z))l='id';
else if(d=='vi'||z=='Asia/Bangkok'&&/(^|,)vi/i.test(n.join()))l='vi';else l=d=='id'||d=='in'?'id':'en'}
if(c.indexOf(l)>0)location.replace(%s+l+'/'+%s+location.search+location.hash)})()</script>"""

SO_DO = []  # (đường dẫn, ngôn ngữ, các ngôn ngữ) của mọi trang đã dựng, dùng cho sitemap.xml

def url_nn(n, duoi): return GOC_WEB + ('' if n == 'vi' else n + '/') + duoi

def du_lieu(duong, nn):
    """Dữ liệu có cấu trúc cho máy tìm kiếm: tên web ở trang chủ, đường dẫn cấp trang ở trang con."""
    d = ({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': t, 'item': u} for i, (t, u) in enumerate(duong, 1)]} if duong
         else {'@type': 'WebSite', 'name': 'Vivuzo', 'url': GOC_WEB, 'inLanguage': nn})
    return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', **d}, ensure_ascii=False).replace('<', '\\u003c') + '</script>'

def khung(C, nn, duoi, sau, tieu_de, mo_ta, than, anh='chia-se.jpg', cac_nn=NN, tim=None, duong=()):
    """duoi: đường dẫn trang trong một ngôn ngữ ('' hoặc 'play/'); sau: số cấp để về gốc vivuzo/.
    tieu_de, mo_ta: chữ khi chia sẻ. tim: (tiêu đề, mô tả) cho máy tìm kiếm. duong: các cấp trang [(tên, địa chỉ)]."""
    SO_DO.append((duoi, nn, cac_nn)); td, mt = tim or (tieu_de, mo_ta)
    g = '../' * sau or './'; t = C[nn]
    url = lambda n: url_nn(n, duoi)
    doi = ''.join(f'<a href="{g}{"" if n == "vi" else n + "/"}{duoi}" lang="{n}" hreflang="{n}" onclick="{NHO % n}"{" aria-current=true" if n == nn else ""}>{n.upper()}<span class="an"> {C[n]["ten_nn"]}</span></a>' for n in cac_nn)
    nha = g + ('' if nn == 'vi' else nn + '/')
    chuyen = ''.join(f'<a href="{nha}{d}/"{" aria-current=page" if duoi == d + "/" else ""}><img src="{g}anh/{d}.svg" alt="" width="24" height="24">{ten.split()[-1]}</a>' for d, ten, _, _ in APP.values())
    return f'''<!DOCTYPE html>
<html lang="{nn}">
<head>
<meta charset="utf-8">{DOAN % (json.dumps(cac_nn), json.dumps(g), json.dumps(duoi)) if nn == 'vi' else ''}
<title>{e(td)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(mt)}">
<meta name="theme-color" content="#BDEBFF">
<link rel="canonical" href="{url(nn)}">
{''.join(f'<link rel="alternate" hreflang="{n}" href="{url(n)}">' for n in cac_nn)}{f'<link rel="alternate" hreflang="x-default" href="{url("en")}">' if "en" in cac_nn else ""}
{du_lieu(duong, nn)}
<meta property="og:title" content="{e(tieu_de)}"><meta property="og:description" content="{e(mo_ta)}"><meta property="og:url" content="{url(nn)}"><meta property="og:image" content="{GOC_WEB}anh/{anh}">
<link rel="icon" type="image/svg+xml" href="{g}anh/vivuzo.svg">
<link rel="stylesheet" href="{g}trang.css">
</head>
<body>
<a class="bo-qua" href="#nd">{t['bo_qua']}</a>
<header><a class="hieu" href="{nha}"><img src="{g}anh/vivuzo.svg" alt="" width="36" height="36">vivuzo</a><nav class="nn" aria-label="Language">{doi}</nav><nav class="ds" aria-label="{e(t['ung_dung'])}">{chuyen}</nav></header>
<main id="nd">
{than}
</main>
<footer><p>{t['gop_y']}</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></footer>
</body>
</html>
'''

def nut(t, a, b):
    n = ''.join(f'<a class="nut" href="{e(l)}">{t["tai"]} {m} <small>{e(s)}</small></a>' for m, s, l in b)
    return f'<div class="cac-nut">{n or f"<span class=cho>{t["thu"]}</span>"}</div>'

def ghi(p, t):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True); open(p, 'w', encoding='utf-8').write(t)

# Ảnh chụp thật trong anh/man. Cut, Clean chưa có ảnh sạch thì chỉ dùng hình vẽ, không bịa ảnh màn hình.
ANH = {'ghi-dau': ['trangchu', 'chup', 'baocao', 'album'], 'trong-veo': ['thu-vien', 'can-am']}

def co_anh(p):
    b = open(p, 'rb').read(30)
    if b[12:16] == b'VP8 ': return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff
    if b[12:16] == b'VP8L': v = int.from_bytes(b[21:25], 'little'); return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1

def day_anh(i, ten, g):
    ds = [(x, co_anh(f'anh/man/{i}/{x}.webp')) for x in ANH.get(i, []) if os.path.exists(f'anh/man/{i}/{x}.webp')]
    if not ds: return ''
    return f'<div class="man{" ngang" if ds[0][1][0] > ds[0][1][1] else ""}" tabindex="0" role="region" aria-label="{e(ten)}">' + ''.join(f'<img src="{g}anh/man/{i}/{x}.webp" alt="{e(ten)} {n}" width="{w}" height="{h}" loading="lazy">' for n, (x, (w, h)) in enumerate(ds, 1)) + '</div>'

def ds_bai(bai, TK, i, nn, g, bo=''):
    """Liên kết tới các bài hướng dẫn của một ứng dụng."""
    x = ''.join(f'<li><a href="{g}bai/{b["duong"]}/">{e(TK["bai"][b["duong"]][nn]["tim"][0])}</a></li>' for b in bai if b['app'] == i and nn in b and b['duong'] != bo)
    return f'<section><h2>{e(TK["chu"][nn]["theo_viec"])}</h2><ul>{x}</ul></section>' if x else ''

def trang_bai(C, A, ph, b, bai, TK):
    """Trang cho từng bài đăng fanpage. Ảnh 1200x630 ở vivuzo/anh/bai/, Facebook lấy làm ảnh xem trước."""
    i = b['app']; d, ten, *_ = APP[i]; cac_nn = [n for n in NN if n in b]
    for nn in cac_nn:
        t, c, k = C[nn], b[nn], TK['bai'][b['duong']][nn]; goc_nn = '' if nn == 'vi' else nn + '/'; s = 2 if nn == 'vi' else 3; g = '../' * s
        anh = f'bai/{b["duong"]}-{nn}.jpg'
        than = f'<section class="mo {d}"><div class="hai"><div><h1>{e(c["ten"])}</h1><p>{e(c["mo_ta"])}</p>{nut(t, A[i], ban_tai(A[i], ph))}<p class="may">{e(C["app"][i][nn]["may"])}</p></div><img class="ve" src="{g}anh/{anh}" alt="" width="1200" height="630"></div></section><div class="trong chi-tiet {d}"><section><h2>{ten}</h2><ul>' + ''.join(f'<li>{e(x)}</li>' for x in c['y']) + f'</ul></section><section><h2>{e(k["cach"])}</h2><ol>' + ''.join(f'<li>{e(x)}</li>' for x in k['buoc']) + f'</ol></section><section><h2>{e(TK["chu"][nn]["hoi_dap"])}</h2>' + ''.join(f'<h3>{e(h)}</h3><p>{e(x)}</p>' for h, x in k['hoi']) + f'</section>{ds_bai(bai, TK, i, nn, g + goc_nn, b["duong"])}<p><a href="{g}{goc_nn}{d}/">{t["xem"]}: {ten} →</a></p></div>'
        ghi(f'{goc_nn}bai/{b["duong"]}/index.html', khung(C, nn, f'bai/{b["duong"]}/', s, f'{c["ten"]} · {ten}', c['mo_ta'], than, anh, cac_nn, k['tim'],
            [('Vivuzo', url_nn(nn, '')), (ten, url_nn(nn, d + '/')), (k['tim'][0], url_nn(nn, f'bai/{b["duong"]}/'))]))

def dong_chu(s):
    """Chữ trong một dòng: mã, in đậm, liên kết, ảnh."""
    s = e(s)
    s = re.sub(r'`([^`]+)`', lambda m: f'<code>{m[1]}</code>', s)
    s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: f'<img src="../../anh/hd/{m[2]}" alt="{m[1]}" loading="lazy">', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{m[2]}">{m[1]}</a>', s)
    return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)

def markdown(vb):
    """Đủ dùng cho nguon/huong-dan: đoạn, ## đề mục, danh sách, bảng, ảnh. Trả về (đoạn mở đầu, [(đề mục, nội dung)])."""
    phan = [['', []]]
    for khoi in re.split(r'\n\s*\n|\n(?=## )', vb.strip()):
        dong = khoi.strip().split('\n')
        if dong[0].startswith('## '):
            phan.append([dong[0][3:], []]); dong = dong[1:]
        ra = phan[-1][1]
        while dong and dong[0]:
            loai = 'ol' if re.match(r'\d+\. ', dong[0]) else 'ul' if dong[0].startswith('- ') else 'table' if dong[0].startswith('|') else 'p'
            mau = {'ol': r'\d+\. ', 'ul': r'- ', 'table': r'\|', 'p': r'(?!\d+\. |- |\|)'}[loai]
            n = next((i for i, d in enumerate(dong) if not re.match(mau, d)), len(dong))
            nhom, dong = dong[:n], dong[n:]
            if loai == 'table':
                o = [[dong_chu(c.strip()) for c in d.strip('|').split('|')] for d in nhom]
                hang = lambda h, the: '<tr>' + ''.join(f'<{the}>{c}</{the}>' for c in h) + '</tr>'
                ra.append('<div class="bang"><table><thead>' + hang(o[0], 'th') + '</thead><tbody>' + ''.join(hang(h, 'td') for h in o[2:]) + '</tbody></table></div>')
            elif loai == 'p':
                chu = dong_chu(' '.join(nhom))
                ra.append(f'<div class="hinh">{chu}</div>' if nhom[0].startswith('![') else f'<p>{chu}</p>')
            else:
                ra.append(f'<{loai}>' + ''.join(f'<li>{dong_chu(re.sub("^" + mau, "", d))}</li>' for d in nhom) + f'</{loai}>')
    return ''.join(phan[0][1]), [(ten, ''.join(nd)) for ten, nd in phan[1:]]

def trang_hd(C, d, ten, TK):
    mo, phan = markdown(open(f'nguon/huong-dan/{d}.md', encoding='utf-8').read())
    t = C['vi']
    muc = ''.join(f'<li><a href="#m{i}">{e(x)}</a></li>' for i, (x, _) in enumerate(phan, 1))
    than = (f'<div class="trong hd {d}"><h1><img src="../../anh/{d}.svg" alt="" width="48" height="48">{e(t["huong_dan_ten"])} {ten}</h1>{mo}<nav class="muc" aria-label="{e(t["muc_luc"])}"><ul>{muc}</ul></nav>'
            + ''.join(f'<section id="m{i}"><h2>{e(x)}</h2>{nd}</section>' for i, (x, nd) in enumerate(phan, 1))
            + f'<p><a href="../">← {ten}</a></p></div>')
    ghi(f'{d}/huong-dan/index.html', khung(C, 'vi', f'{d}/huong-dan/', 2, f'{t["huong_dan_ten"]} {ten}', f'{t["huong_dan_ten"]} {ten}', than, cac_nn=['vi'], tim=TK['huong_dan'][d],
        duong=[('Vivuzo', GOC_WEB), (ten, url_nn('vi', d + '/')), (t['huong_dan_ten'], url_nn('vi', f'{d}/huong-dan/'))]))

def huong_dan(a, ten_muc):
    return f'<section id="huong-dan"><h2>{ten_muc}</h2>' + ''.join(f'<h3>{e(x["ten"])}</h3><ol>' + ''.join(f'<li>{e(y)}</li>' for y in x['buoc']) + '</ol>' for x in a['huong_dan']) + '</section>'

def main():
    C = json.load(open('nguon/chu.json', encoding='utf-8'))
    ph = json.load(open('nguon/phat-hanh.json'))
    TK = json.load(open('nguon/tim-kiem.json', encoding='utf-8'))
    bai = json.load(open('nguon/bai.json', encoding='utf-8'))
    A = {i: json.load(open(f'nguon/ung-dung/{i}.json', encoding='utf-8')) for i in APP}
    ghi(f'anh/vivuzo.svg', LOGO)
    for i, (d, ten, mau, hinh) in APP.items(): ghi(f'anh/{d}.svg', bieu_tuong(mau, hinh))
    ghi(f'anh/canh.svg', H.canh_chinh(APP))
    for d, *_ in APP.values(): ghi(f'anh/canh-{d}.svg', H.canh(d))
    for nn in NN:
        t = C[nn]; goc_nn = '' if nn == 'vi' else nn + '/'; sau = 0 if nn == 'vi' else 1
        g = '../' * sau or './'
        the = ''.join(f'<li class="{d}"><img class="ve" src="{g}anh/canh-{d}.svg" alt="" width="400" height="300"><div class="chu"><h2><img src="{g}anh/{d}.svg" alt="" width="44" height="44"><a href="{d}/">{ten}</a></h2><p class="viec">{e(C["app"][i][nn]["viec"])}</p><p>{e(C["app"][i][nn]["mo_ta"])}</p><p class="may">{e(C["app"][i][nn]["may"])}</p>{nut(t, A[i], ban_tai(A[i], ph))}<a class="xem" href="{d}/">{t["xem"]}<span class="an"> {ten}</span> →</a></div></li>' for i, (d, ten, mau, _) in APP.items())
        than = f'<section class="bia"><h1>{e(t["khau_hieu"])}</h1><p>{e(t["mo_ta_web"])}</p><img src="{g}anh/canh.svg" alt="" width="2400" height="440"></section><section class="trong"><h2 class="an">{t["ung_dung"]}</h2><ul class="the">{the}</ul></section>'
        ghi(f'{goc_nn}index.html', khung(C, nn, '', sau, f'Vivuzo · {t["khau_hieu"]}', t['mo_ta_web'], than, tim=TK['chu'][nn]['trang_chu']))
        for i, (d, ten, mau, _) in APP.items():
            a, c = A[i], C['app'][i][nn]; s = sau + 1; g = '../' * s
            ds = lambda k: f'<section class="{k}"><h2>{t[k]}</h2><ul>' + ''.join(f'<li>{e(x)}</li>' for x in c[k]) + '</ul></section>'
            cu = '' if a['ten'] == ten else f'<p class="may">{t["hien_ten"]} <strong>{e(a["ten"])}</strong>.</p>'
            iphone = f'<p class="may">{t["dang_lam"]}</p>' if 'iPhone' in a.get('dang_lam', {}) else ''
            rieng = nn == 'vi' and os.path.exists(f'nguon/huong-dan/{d}.md')
            co_hd = nn == 'vi' and not rieng and a.get('huong_dan')
            hd = f'<p><a href="{"huong-dan/" if rieng else "#huong-dan"}">{t["huong_dan"]} →</a></p>' if rieng or co_hd else ''
            than = f'<section class="mo {d}"><div class="hai"><div><h1><img src="{g}anh/{d}.svg" alt="" width="56" height="56">{ten}</h1><p class="viec">{e(c["viec"])}</p><p>{e(c["mo_ta"])}</p>{nut(t, a, ban_tai(a, ph))}<p class="may">{e(c["may"])}</p>{iphone}{cu}{hd}</div><img class="ve" src="{g}anh/canh-{d}.svg" alt="" width="400" height="300"></div></section><div class="trong chi-tiet {d}">{day_anh(i, ten, g)}{ds("chuc_nang")}{ds("hop_voi")}{ds("luu_y")}{huong_dan(a, t["huong_dan"]) if co_hd else ""}{ds_bai(bai, TK, i, nn, g + goc_nn)}<p><a href="{g}{goc_nn}">← {t["ve"]}</a></p></div>'
            ghi(f'{goc_nn}{d}/index.html', khung(C, nn, d + '/', s, f'{ten} · {c["viec"]}', c['mo_ta'], than, tim=TK['trang'][d][nn], duong=[('Vivuzo', url_nn(nn, '')), (ten, url_nn(nn, d + '/'))]))
    for d, ten, *_ in APP.values():
        if os.path.exists(f'nguon/huong-dan/{d}.md'): trang_hd(C, d, ten, TK)
    for b in bai: trang_bai(C, A, ph, b, bai, TK)
    ghi('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(
        f'<url><loc>{url_nn(nn, duoi)}</loc>' + ''.join(f'<xhtml:link rel="alternate" hreflang="{n}" href="{url_nn(n, duoi)}"/>' for n in cac if len(cac) > 1)
        + (f'<xhtml:link rel="alternate" hreflang="x-default" href="{url_nn("en", duoi)}"/>' if 'en' in cac else '') + '</url>\n' for duoi, nn, cac in SO_DO) + '</urlset>\n')
    ghi('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {GOC_WEB}sitemap.xml\n')
    print(f'Vivuzo: {len(NN) * (1 + len(APP))} trang, {len(NN)} ngôn ngữ, {len(bai)} bài chia sẻ')

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); main()
