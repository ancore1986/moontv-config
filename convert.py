import json, re, sys, urllib.request

# 从 LunaTV-config 仓库拉取源配置（GitHub Actions 在境外，直连 raw 最稳）
SOURCE = "https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.json"
ALPHA = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
MIN_RATIO = 0.5  # 相对上次产物，源数腰斩视为上游异常，拒绝写入


def b58(b):
    if not b:
        return ''
    n = int.from_bytes(b, 'big')
    s = ''
    while n:
        n, r = divmod(n, 58)
        s = ALPHA[r] + s
    for x in b:
        if x == 0:
            s = '1' + s
        else:
            break
    return s


def normalize_keys(api):
    """点号等非法字符转下划线，撞名加后缀，一个源都不丢"""
    out = {}
    for k, v in api.items():
        base = re.sub(r'[^A-Za-z0-9_-]', '_', k.lower()) or 's'
        nk, i = base, 1
        while nk in out:
            nk = f'{base}_{i}'
            i += 1
        if nk != base:
            print(f'key 撞名：{k} -> {nk}', file=sys.stderr)
        out[nk] = v
    return out


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode('utf-8'))

    if not isinstance(data, dict):
        sys.exit('上游返回的不是 JSON 对象，拒绝写入')
    api = data.get('api_site')
    if not isinstance(api, dict):
        sys.exit('上游缺少 api_site 字段，拒绝写入')

    data['api_site'] = normalize_keys(api)
    n = len(data['api_site'])
    try:
        prev = len(json.load(open('config.json', encoding='utf-8')).get('api_site') or {})
    except Exception:
        prev = 0
    if n == 0 or (prev and n < prev * MIN_RATIO):
        sys.exit(f'上游异常：源数 {prev} -> {n}，拒绝写入')

    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('config.json', 'w', encoding='utf-8').write(txt)
    open('config.txt', 'w').write(b58(txt.encode('utf-8')))
    print('sources:', n)


if __name__ == '__main__':
    main()
