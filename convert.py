import json, re, sys, urllib.request

SOURCE = "https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.json"
ALPHA = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


def b58(b):
    n, s = int.from_bytes(b, 'big'), ''
    while n:
        n, r = divmod(n, 58)
        s = ALPHA[r] + s
    return '1' * (len(b) - len(b.lstrip(b'\0'))) + s


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    api = data.get('api_site') if isinstance(data, dict) else None
    if not isinstance(api, dict):
        sys.exit('上游缺少 api_site，拒绝写入')

    sites = {}
    for k, v in api.items():
        base, i = re.sub(r'[^A-Za-z0-9_-]', '_', k.lower()) or 's', 1
        key = base
        while key in sites:
            key = f'{base}_{i}'
            i += 1
        sites[key] = v

    try:
        prev = len(json.load(open('config.json', encoding='utf-8'))['api_site'])
    except Exception:
        prev = 0
    if not sites or (prev and len(sites) * 2 < prev):
        sys.exit(f'上游异常：{prev} -> {len(sites)}，拒绝写入')

    data['api_site'] = sites
    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('config.json', 'w', encoding='utf-8').write(txt)
    open('config.txt', 'w').write(b58(txt.encode()))
    print('sources:', len(sites))


if __name__ == '__main__':
    main()
