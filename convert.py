import json, re, sys, urllib.request

# 从 LunaTV-config 仓库拉取源配置（GitHub Actions 在境外，直连 raw 最稳）
SOURCE = "https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.json"
ALPHA = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
MIN_SOURCES = 20  # 上游异常保护：低于这个数视为拉取失败，拒绝写入


def b58(b):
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
    return s or '1'


def normalize_keys(api):
    """规范化 key，并保证互不冲撞（撞名会静默丢源，必须加后缀）"""
    out = {}
    for k, v in api.items():
        base = re.sub(r'[^A-Za-z0-9_-]', '_', k) or 's'  # 纯中文 key 会整条抹成下划线，兜底
        nk, i = base, 1
        while nk in out:
            nk = f'{base}_{i}'
            i += 1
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

    # 把 api_site 的 key 规范化为 TVBox 可用字符（域名 -> 下划线形式）
    data['api_site'] = normalize_keys(api)
    n = len(data['api_site'])
    if n < MIN_SOURCES:
        sys.exit(f'上游异常：只拿到 {n} 个源（阈值 {MIN_SOURCES}），拒绝写入')

    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('config.json', 'w', encoding='utf-8').write(txt)
    open('config.txt', 'w').write(b58(txt.encode('utf-8')))
    print('sources:', n)


if __name__ == '__main__':
    main()
