import json, sys, urllib.request

SOURCE = "https://raw.githubusercontent.com/niubihu1/tvbox/main/1.json"


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read())
    sites = data.get('sites') if isinstance(data, dict) else None
    if not isinstance(sites, list) or not sites:
        sys.exit('上游缺少 sites 或为空，拒绝写入')

    try:
        prev = len(json.load(open('tvbox.json', encoding='utf-8'))['sites'])
    except Exception:
        prev = 0
    if prev and len(sites) * 2 < prev:
        sys.exit(f'上游异常：站点数 {prev} -> {len(sites)}，拒绝写入')

    data['lives'] = []
    txt = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    open('tvbox.json', 'w', encoding='utf-8').write(txt)
    print('sites:', len(sites))


if __name__ == '__main__':
    main()
