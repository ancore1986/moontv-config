import json, re, sys, urllib.request

# 从 LunaTV-config 仓库拉取源配置（GitHub Actions 在境外，直连 raw 最稳）
SOURCE = "https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.json"
ALPHA = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
MIN_SOURCES = 20  # 上游异常保护：低于这个数视为拉取失败，拒绝写入
PROBE_TIMEOUT = 6  # 同名冲突时的探测超时（秒）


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


def is_alive(url):
    """探测 CMS 源是否活：能返回合法 JSON 就算活（宽松判定，降低误杀）"""
    if not url:
        return False
    for path in ('?ac=list', '?ac=videolist&pg=1'):
        try:
            req = urllib.request.Request(url + path, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=PROBE_TIMEOUT) as r:
                json.loads(r.read(200000).decode('utf-8', 'replace'))
            return True
        except Exception:
            continue
    return False


def normalize_keys(api):
    """规范化 key。同名冲突时探测有效性，淘汰死源；全探不通则全部保留"""
    groups = {}
    for k, v in api.items():
        nk = re.sub(r'[^A-Za-z0-9_-]', '_', k) or 's'
        groups.setdefault(nk, []).append((k, v))

    out = {}
    for nk, items in groups.items():
        if len(items) > 1:
            probes = [(it, is_alive((it[1] or {}).get('api', ''))) for it in items]
            alive = [it for it, ok in probes if ok]
            dead_names = [it[0] for it, ok in probes if not ok]
            if alive:
                print(f'同名冲突 {nk}: 保留 {[a[0] for a in alive]}，淘汰 {dead_names}', file=sys.stderr)
                items = alive
            else:
                print(f'同名冲突 {nk}: {len(items)} 个全部探测失败，全部保留（疑似网络问题）', file=sys.stderr)
        for i, (_, v) in enumerate(items):
            out[nk if i == 0 else f'{nk}_{i}'] = v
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
    if n < MIN_SOURCES:
        sys.exit(f'上游异常：只拿到 {n} 个源（阈值 {MIN_SOURCES}），拒绝写入')

    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('config.json', 'w', encoding='utf-8').write(txt)
    open('config.txt', 'w').write(b58(txt.encode('utf-8')))
    print('sources:', n)


if __name__ == '__main__':
    main()
