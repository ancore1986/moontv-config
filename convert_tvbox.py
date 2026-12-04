import json, urllib.request

# 牛虎 TVBox 单仓配置（GitHub Actions 在境外，直连 raw 最稳）
SOURCE = "https://raw.githubusercontent.com/niubihu1/tvbox/main/1.json"


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))

    # 清空直播，只保留点播
    data["lives"] = []

    txt = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    open("tvbox.json", "w", encoding="utf-8").write(txt)
    print("sites:", len(data.get("sites", [])), "| lives cleared")


if __name__ == "__main__":
    main()
