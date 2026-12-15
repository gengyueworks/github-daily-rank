# Automation 1786565219629 执行记录（GitHub 周榜周报）

## 2026-12-08（周二 05:59）
- `scraper.py weekly` 抓取 14 个仓库 → data/weekly/2026-12-07.json（周一命名）。
- `translate_missing.py`：周榜补译 13 条 description_zh，无缺译残留；当日日榜（12-08.json）补译 0 条。
- `build.py` 重新生成 site/weekly/2026-12-07.html、site/daily/2026-12-08.html、site/index.html、site/tags/index.html。
- 本周（周一 2026-12-07 起）已收录 2 天日榜（12-07、12-08）。
- 注意：build.py 的 load_week_dailies() 以"当天所在周的周一 → 今天"取每日数据，周一运行时仅 1 天。

## 2026-12-14（周一 14:43）
- `scraper.py weekly` 抓 19 个仓库 → data/weekly/2026-12-14.json。
- `translate_missing.py` 补译 18 条（周榜全量），日榜补译 0 条；无残留。
- 核对发现 5 条缓存旧译文与更新后的英文描述不符（context-mode / orca / unsloth / OpenCLI / archify）→ 已重写，并同步 zh_cache.json、translate_missing.py 的 MY_ZH、inject_zh.py 的 ZH 源表，避免重抓回退。
- `build.py` 重新生成 site/weekly/2026-12-14.html、site/daily/2026-12-14.html、site/index.html、site/tags/index.html 等。
- 本周（周一 2026-12-14 起）仅收录 1 天日榜（12-14，周一当天），build.py 文案自动显示"本周刚启动，仅收录 1 天"。
- 站点公开地址：https://gengyueworks.github.io/github-daily-rank/weekly/2026-12-14.html （需 deploy_ghpages.sh 部署后生效，本次未部署）。
