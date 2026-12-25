# moontv-config

自动维护两套影视聚合订阅：

- **MoonTVPlus** → `config.txt`（Base58 编码）
- **TVBox** → `tvbox.json`（明文 JSON，点播 + 1 路内网 IPTV 直播）

数据源为 [LunaTV-config](https://github.com/hafrey1/LunaTV-config) 与 [牛虎 tvbox](https://github.com/niubihu1/tvbox)，由 GitHub Actions 每天自动拉取、转换、提交。

---

## 为什么需要这个仓库

TVBox 对采集源的 `key` 有字符限制：**含点号的 key（如 `iqiyizyapi.com`）会导致源加载失败**。而 LunaTV-config 的原始配置里，key 大多是域名格式，直接喂给 TVBox 会大面积失效。

本仓库做两件事：

1. 把 key 统一转成下划线格式（`iqiyizyapi_com`），TVBox 就能认了；
2. 定时跟随上游源列表自动更新，不用手动维护。上游只提供 API 健康报告、不自动剔除失败源，本仓库也不做可用性探测。

---

## 产物与订阅地址

| 文件 | 用途 | 订阅地址（主用） |
|------|------|------------------|
| `config.txt` | MoonTVPlus 订阅（Base58） | `https://raw.githubusercontent.com/ancore1986/moontv-config/main/config.txt` |
| `tvbox.json` | TVBox（明文 JSON，点播 + 1 路内网 IPTV 直播） | `https://gh-proxy.org/https://raw.githubusercontent.com/ancore1986/moontv-config/main/tvbox.json` |

**备用线路**（任选其一，同一文件换条线路拉到的内容完全相同）：

| 线路 | `config.txt`（MoonTVPlus） | `tvbox.json`（TVBox） |
|------|---------------------------|----------------------|
| jsDelivr | `https://cdn.jsdelivr.net/gh/ancore1986/moontv-config@main/config.txt` | `https://cdn.jsdelivr.net/gh/ancore1986/moontv-config@main/tvbox.json` |
| gh-proxy | `https://gh-proxy.org/https://raw.githubusercontent.com/ancore1986/moontv-config/main/config.txt` | `https://gh-proxy.org/https://raw.githubusercontent.com/ancore1986/moontv-config/main/tvbox.json` |
| raw 直连（需能访问 GitHub） | `https://raw.githubusercontent.com/ancore1986/moontv-config/main/config.txt` | `https://raw.githubusercontent.com/ancore1986/moontv-config/main/tvbox.json` |

> **说明**
> - MoonTVPlus 需要的是 **Base58 编码**的 `config.txt`；
> - TVBox 需要的是**明文 JSON** 的 `tvbox.json`（由 TVBox 自行解析）；
> - `config.json` 是 `config.txt` 解码后的明文（内容完全相同），只用于人工排查/校验，**不用填进客户端**；
> - `tvbox.json` 里的 IPTV 直播地址是内网地址（`192.168.100.1`），仅家庭局域网可用。

---

## 工作原理

```
LunaTV-config/jin18.json ──> convert.py ──> config.json + config.txt ──> MoonTVPlus
牛虎 tvbox/1.json ─────────> convert_tvbox.py ──> tvbox.json ──> TVBox
```

两个脚本都只用标准库（`json` / `re` / `urllib`），GitHub Actions 的 `ubuntu-latest` 自带 Python 3，无需安装依赖。

**convert.py**

- 拉 `jin18.json`
- 把 `api_site` 的 key 做 `[^A-Za-z0-9_-] -> _` 规范化（先转小写，点号转下划线，撞名加 `_1` 后缀）
- 源数为 0、或不到上次产物的一半时拒绝写入
- 上游没有 `custom_category` 时补一份默认分类（电影 16 + 电视剧 10，见 `CATEGORIES` 常量）
- 输出 `config.json`（明文）和 `config.txt`（Base58）

**convert_tvbox.py**

- 拉牛虎 `1.json`（约 190–200 个站点，原始还带一份直播源列表）
- 把 `lives` 换成自己的直播订阅（`LIVE` 常量，默认 1 路内网 IPTV）
- 站点数为 0、或不到上次产物的一半时拒绝写入
- 输出 `tvbox.json`

---

## 文件说明

| 文件 | 作用 |
|------|------|
| `convert.py` | LunaTV → `config.json` / `config.txt` |
| `convert_tvbox.py` | 牛虎 → `tvbox.json`（点播 + 直播） |
| `.github/workflows/update-config.yml` | 定时任务定义（cron + Convert / Convert TVBox / Heartbeat / Commit 4 个步骤） |
| `.last-run` | 每日心跳日期，防止 60 天无活动被 GitHub 停用定时任务 |
| `config.json` / `config.txt` / `tvbox.json` | 自动生成的产物，**不要手改** |

---

## 如何修改

### 换数据源

改对应脚本顶部的 `SOURCE`：

- `convert.py` → `jin18.json` 可换成 `jingjian.json`（约 50 源）或 `LunaTV-config.json`（约 70 源）
- `convert_tvbox.py` → 可换成牛虎的 `tv8.json`（多仓）或其他 TVBox 配置

### 改更新频率

改 `.github/workflows/update-config.yml` 里的 cron：

```yaml
- cron: '0 3 * * *'      # 每天一次，UTC 03:00（当前）
# - cron: '0 */12 * * *'  # 每 12 小时
# - cron: '0 */6 * * *'   # 每 6 小时
```

### 加更多源

两个脚本各自只拉一个 `SOURCE`。要合并多个源，得自己在对应脚本里多拉一份，再把 `api_site`（或 `sites`）merge 进去。注意 MoonTVPlus 只支持 `type:1` 的 CMS 源，Spider 源（依赖 JAR）不支持。

### 本地手动运行

```bash
python convert.py
python convert_tvbox.py
```

Python 3 即可，无第三方依赖；脚本会在当前目录生成/覆盖 `config.json`、`config.txt`、`tvbox.json`。

---

## 验证方法

1. 打开 **Actions** → 最近一次运行，看是否 **Success**；
2. 点 **Convert** 步骤，看到 `sources: <数字>`（当前 28）说明转换成功；
3. 浏览器直接打开产物地址：
   - `config.json` 里 key 应为 `iqiyizyapi_com` 这种格式；
   - `tvbox.json` 里 `lives` 应为 1 路 IPTV（不想要直播就把 `LIVE` 改成 `[]`）。

---

## 常见问题

**Q：MoonTVPlus 拉取配置失败？**

A：先确认服务器/软路由能访问订阅地址。`raw.githubusercontent.com` 和 `*.workers.dev` 在国内常被污染，优先用 jsDelivr 或 gh-proxy 线路。另外「拉取配置代理」若填了 `127.0.0.1:7890` 这类地址，从路由器/服务器视角可能不可达，先清空试试。

**Q：TVBox 加载后源全是空的、搜索无结果？**

A：多半是 key 格式问题。检查 `tvbox.json` 里的 key 是否还带点号——带点号的 key 会被 TVBox 静默丢弃。

**Q：Actions 突然不跑了？**

A：GitHub 会在仓库 60 天无活动时停用定时任务。本仓库有每日心跳（`.last-run`），一般不会触发；万一被停，去 Actions 页面点一次 **Enable workflow**。

**Q：订阅地址固定，内容会自己更新吗？客户端每次打开都会重新拉吗？**

A：地址不变，变的是文件内容——每天 UTC 03:00 重写产物。客户端：FongMi / 蜂蜜版每次冷启动（进程被杀后打开）会重新请求订阅地址，从后台切回不刷新；TVBoxOSC 默认每次进入首页重新拉取。只想离线用可把 `tvbox.json` 下到本地用 `file://` 路径，但那样不会自动更新。

**Q：MoonTVPlus 网页端正常，但它输出的 TVBox 订阅没源 / 搜不到？**

A：MoonTVPlus 的 TVBox 输出会原样透传 `api_site` 的 key。如果它的「配置订阅」填的是上游原始地址（如 `pz.v88.qzz.io/?format=2&source=jin18`），key 全是带点号的域名，TVBox 会静默丢弃，结果就是 0 个源。把 MoonTVPlus 的「配置订阅」换成仓库这份 `config.txt` 并保存，TVBox 输出里的 key 就会变成下划线格式，能正常搜索。

**Q：TVBox 的直播源在哪改？**

A：`convert_tvbox.py` 顶部的 `LIVE` 常量。默认是家里内网的 IPTV（`http://192.168.100.1:1905/interface.m3u`，EPG 为同端口的 `playback.xml`），外网/别人访问不到；要换就改里面的 `url` 和 `epg`，不要直播把 `LIVE` 设为 `[]`。上游牛虎 `1.json` 自带的 14 路直播没有保留（其中 5 路是 `127.0.0.1:35457` 本地飞羊，要装飞羊服务）。

---

## 更新节奏

- **定时**：每天一次（UTC 03:00，即北京时间 11:00）。上游 LunaTV-config 本身就是每日更新，没必要更密
- **心跳**：每天写一次 `.last-run`，保证仓库始终有活动，不被 GitHub 停用
- **提交策略**：每天的心跳 `.last-run` 会变化，所以每天至少一条 commit；产物内容有变化时一并提交，没变化则只有 `.last-run` 变动

---

## 免责声明

- 本项目不制作、不存储任何音视频内容，仅对第三方公开接口做格式转换与聚合；
- 所有源均为第三方采集站，合法性、可用性不由本项目控制；
- 仅供个人技术研究与测试，请勿传播、商用或用于任何侵权用途。

---

## 许可

本仓库未声明开源许可证（默认保留所有权利），仅供个人学习研究与自用；转载或复用前请自行确认第三方上游与源站的条款。
