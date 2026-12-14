import json, sys, urllib.request

# 牛虎 TVBox 单仓配置（GitHub Actions 在境外，直连 raw 最稳）
SOURCE = "https://raw.githubusercontent.com/niubihu1/tvbox/main/1.json"
MIN_SITES = 100  # 上游异常保护：低于这个数视为拉取失败，拒绝写入


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))

    if not isinstance(data, dict):
        sys.exit("上游返回的不是 JSON 对象，拒绝写入")
    sites = data.get("sites")
    if not isinstance(sites, list):
        sys.exit("上游缺少 sites 字段，拒绝写入")
    if len(sites) < MIN_SITES:
        sys.exit(f"上游异常：只拿到 {len(sites)} 个站（阈值 {MIN_SITES}），拒绝写入")

    # 清空直播，只保留点播
    data["lives"] = []

    txt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    open("tvbox.json", "w", encoding="utf-8").write(txt)
    print("sites:", len(sites), "| lives cleared")


if __name__ == "__main__":
    main()
