# moontv-config

自动维护 MoonTVPlus 与 TVBox 的订阅配置。数据源为 [LunaTV-config](https://github.com/hafrey1/LunaTV-config) 与 [牛虎 tvbox](https://github.com/niubihu1/tvbox)，由 GitHub Actions 每 6 小时更新一次。

## 产物与订阅地址

| 文件 | 用途 | 订阅地址 |
|------|------|----------|
| `config.txt` | MoonTVPlus 订阅（Base58，28 个源） | `https://raw.githubusercontent.com/ancore1986/moontv-config/main/config.txt` |
| `tvbox.json` | TVBox 纯净点播（明文 JSON，195 个站，无直播） | `https://gh-proxy.org/https://raw.githubusercontent.com/ancore1986/moontv-config/main/tvbox.json` |

备用线路（把域名换成 jsDelivr）：`https://cdn.jsdelivr.net/gh/ancore1986/moontv-config@main/<文件名>`

## 文件说明

| 文件 | 作用 |
|------|------|
| `convert.py` | 拉 LunaTV `jin18.json`，把域名 key 转为下划线格式，生成 `config.json` / `config.txt` |
| `convert_tvbox.py` | 拉牛虎 `1.json`，清空 `lives`（直播），生成 `tvbox.json` |
| `.last-run` | 每日心跳日期，防止仓库 60 天无活动被 GitHub 停用定时任务 |

## 手动触发

仓库 → Actions → **Update MoonTVPlus Config** → Run workflow

## 更新节奏

- 定时：每 6 小时（UTC 0/6/12/18 点，北京时间 8/14/20/次日 2 点）
- 心跳：每天写一次 `.last-run`，保证仓库始终有活动
- 只有内容变化时才产生 commit（无变化不提交）

> ⚠️ 所有源均为第三方公开采集站，合法性、可用性不由本项目控制，仅供个人测试，请勿传播或商用。
