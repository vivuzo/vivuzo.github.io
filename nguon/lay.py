#!/usr/bin/env python3
"""Lấy bản phát hành mới và gioi-thieu.json từ các kho của tổ chức vivuzo. Kho Cut đang riêng tư nên giữ dữ liệu đã lưu."""
import glob, json, os, urllib.error, urllib.request
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CHU = 'vivuzo'
GIU = ('id', 'chu', 'kho', 'ten', 'viec', 'mo_ta', 'may', 'dang_lam', 'huong_dan', 'tai')

def tai(url):
    h = {'User-Agent': 'vivuzo-web'}
    if url.startswith('https://api.github.com/') and os.environ.get('GITHUB_TOKEN'): h['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r: return json.loads(r.read(2_000_000))

def kiem(a, i):
    """Nội dung sai cấu trúc thì dừng, không đưa trang hỏng lên web."""
    if a.get('id') != i or any(not isinstance(a.get(k), str) or not a[k].strip() for k in ('ten', 'viec', 'mo_ta', 'may')): raise ValueError(f'{i}: gioi-thieu.json thiếu mục')
    if any(not x.get('ten') or not isinstance(x.get('buoc'), list) for x in a.get('huong_dan', [])): raise ValueError(f'{i}: mục huong_dan sai cấu trúc')

ph = json.load(open('phat-hanh.json', encoding='utf-8'))
for f in sorted(glob.glob('ung-dung/*.json')):
    a = json.load(open(f, encoding='utf-8')); k = a.get('kho')
    if a.get('chu') != CHU: continue
    try:
        moi = tai(f'https://raw.githubusercontent.com/{CHU}/{k}/HEAD/gioi-thieu.json'); kiem(moi, a['id'])
        moi = {x: moi[x] for x in GIU if x in moi}; moi.update(chu=CHU, kho=k)
        json.dump(moi, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    except urllib.error.HTTPError as x:
        if x.code != 404: raise
    ds = tai(f'https://api.github.com/repos/{CHU}/{k}/releases?per_page=30')
    ph[k] = [dict(the=r['tag_name'], ngay=r['published_at'], tep=[dict(ten=t['name'], link=t['browser_download_url']) for t in r['assets']]) for r in ds if not r['draft'] and not r['prerelease']]
json.dump(ph, open('phat-hanh.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
