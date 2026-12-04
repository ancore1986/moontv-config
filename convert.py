import json, re, urllib.request

# 从 LunaTV-config 仓库拉取源配置（GitHub Actions 在境外，直连 raw 最稳）
SOURCE = "https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.json"
ALPHA = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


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


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode('utf-8'))

    api = data.get('api_site', {}) or {}
    # 把 api_site 的 key 规范化为 TVBox 可用的字符（域名 -> 下划线形式）
    data['api_site'] = {re.sub(r'[^A-Za-z0-9_-]', '_', k): v for k, v in api.items()}

    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('config.json', 'w', encoding='utf-8').write(txt)
    open('config.txt', 'w').write(b58(txt.encode('utf-8')))
    print('sources:', len(data['api_site']))


if __name__ == '__main__':
    main()
