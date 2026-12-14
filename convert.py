import json, re, sys, urllib.request

SOURCE = "https://raw.githubusercontent.com/hafrey1/LunaTV-config/refs/heads/main/jin18.json"
ALPHA = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'

# 上游没有 custom_category 时补一份（type -> 查询词），可按需增删
CATEGORIES = {
    'movie': ['热门', '最新', '经典', '豆瓣高分', '冷门佳片', '华语', '欧美', '韩国',
              '日本', '动作', '喜剧', '爱情', '科幻', '悬疑', '恐怖', '治愈'],
    'tv': ['热门', '美剧', '英剧', '韩剧', '日剧', '国产剧', '港剧', '日本动画',
           '综艺', '纪录片'],
}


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
    if not data.get('custom_category'):
        data['custom_category'] = [{'name': q, 'type': t, 'query': q}
                                   for t, qs in CATEGORIES.items() for q in qs]

    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('config.json', 'w', encoding='utf-8').write(txt)
    open('config.txt', 'w').write(b58(txt.encode()))
    print('sources:', len(sites), '| categories:', len(data['custom_category']))


if __name__ == '__main__':
    main()
