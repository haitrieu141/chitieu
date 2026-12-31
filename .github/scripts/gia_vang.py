"""Lấy giá vàng (đồng/chỉ) từ trang của các tiệm, ghi vào gia-vang.json để app đọc."""
import datetime, html, json, re, sys, urllib.request

OUT = 'gia-vang.json'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; chitieu-gia-vang/1.0)'}
MONEY = r'(\d{1,3}(?:\.\d{3})+)'


def page(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return html.unescape(r.read().decode('utf-8', 'replace')).replace('\xa0', ' ')


def num(s):
    return int(s.replace('.', ''))


def purity(name):
    """Tên loại vàng trên trang → mã loại dùng trong app."""
    n = name.lower()
    if 'ngoài' in n or 'trang sức' in n or 'nữ trang' in n:
        return None
    if '999.9' in n or '9999' in n:
        return '9999'
    m = re.search(r'\b(98|97|96|610)\b', n)
    return m.group(1) if m else None


def collect(rows):
    out = {}
    for name, buy, sell in rows:
        k, b, s = purity(name), num(buy), num(sell)
        if k and k not in out and 3_000_000 < b <= s < 100_000_000 and s < b * 1.2:   # số lạ thì bỏ
            out[k] = {'buy': b, 'sell': s}
    if '9999' not in out:
        raise ValueError('không đọc được giá vàng 9999')
    return out


def stamp(h, mi, d, mo, y):
    return f'{y}-{mo}-{d}T{int(h):02d}:{mi}:00+07:00'


def kim_khanh():
    s = page('https://kimkhanhviethung.vn/tra-cuu-gia-vang.html')
    rows = re.findall(r'loaivang=\d+[^>]*>([^<]+)</a>\s*</td>\s*<td>' + MONEY + r'<.*?<td>' + MONEY + '<', s, re.S)
    d, mo, y, h, mi = re.search(r'Ngày cập nhật:\s*(\d\d)/(\d\d)/(\d{4})\s+(\d{1,2}):(\d\d)', s).groups()
    return {'updated': stamp(h, mi, d, mo, y), 'prices': collect(rows)}


def ngoc_thinh():
    s = page('https://ngocthinh-jewelry.vn/pages/bang-gia-vang')
    rows = re.findall(r'headerindex1">([^<]+)</div>\s*<div class="stylecus headerindex2">\s*' + MONEY +
                      r'\s*</div>\s*<div class="stylecus headerindex3">\s*' + MONEY, s)
    h, mi, d, mo, y = re.search(r'CẬP NHẬT LÚC</b>\s*(\d{1,2}):(\d\d)\s+(\d\d)/(\d\d)/(\d{4})', s).groups()
    return {'updated': stamp(h, mi, d, mo, y), 'prices': collect(rows)}


SHOPS = {'kim khanh viet hung': ('Kim Khánh Việt Hùng', kim_khanh), 'ngoc thinh': ('Ngọc Thịnh', ngoc_thinh)}


def main():
    try:
        with open(OUT, encoding='utf-8') as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {'shops': {}}
    shops = {}
    for key, (name, get) in SHOPS.items():
        try:
            shops[key] = {'name': name, **get()}
            print(name, shops[key])
        except Exception as e:                       # tiệm nào lỗi thì giữ giá cũ của tiệm đó
            print(f'::warning::{name}: {e}')
            if key in old['shops']:
                shops[key] = old['shops'][key]
    if not shops:
        sys.exit('Không lấy được giá của tiệm nào')
    if shops != old['shops']:
        now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
        with open(OUT, 'w', encoding='utf-8') as f:
            json.dump({'fetched': now.isoformat(timespec='seconds'), 'shops': shops}, f, ensure_ascii=False, indent=1)
            f.write('\n')


if __name__ == '__main__':
    main()
