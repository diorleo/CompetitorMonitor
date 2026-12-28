# MOZA Competitor Price Monitor

赛车模拟和飞行模拟产品价格对比可视化工具 — 对比 MOZA 与主要竞争对手的产品价格。

## 功能特性

- 📊 **多维度价格对比** — Wheel Base / Steering Wheel / Pedals / Bundle / Flight Sim 全品类
- 🏆 **竞争力洞察** — 自动计算 $/Nm 价值比、价格区间、品牌定位
- 📥 **导出 CSV** — 一键导出所有产品数据
- 🔄 **每月自动检查** — GitHub Actions 定时运行价格更新脚本

## 项目结构

```
CompeteMonitor/
├── index.html           # 主页面（深色主题，Chart.js 可视化）
├── data/
│   └── prices.js      # 价格数据文件（由 GitHub Actions 自动更新）
├── scripts/
│   └── update_prices.py  # 价格更新脚本
├── .github/
│   └── workflows/
│       └── update-prices.yml  # 每月定时任务
└── README.md
```

## 本地运行

```bash
# 启动本地服务器
python3 -m http.server 8080
# 访问 http://localhost:8080
```

## 价格数据来源

所有价格均来自各品牌官方网站（USD）：
- MOZA: us.mozaracing.com
- Fanatec: fanatec.com
- Simagic: simagic-usa.myshopify.com
- Logitech: logitechg.com
- Thrustmaster: eshop.thrustmaster.com
- PXN: us.e-pxn.com
- Thermaltake: thermaltakeusa.com
- Honeycomb: flyhoneycomb.com

## 自动更新

GitHub Actions 每月 1 日自动运行 `scripts/update_prices.py`：
- 脚本运行后如有价格变更，自动提交并推送
- 可手动触发：**Actions** → **Monthly Price Update** → **Run workflow**

## 部署

项目部署在 [Render](https://render.com/)（免费静态网站托管）：
1. Fork/Clone 此仓库
2. 在 Render 创建 Static Site
3. 连接 GitHub 仓库
4. 每次 push 自动部署

## 许可

MIT License


## 自动检查配置与数据质量

1. 在 GitHub 仓库 Settings → Secrets and variables → Actions 中添加 `BROWSER_ACT_API_KEY`（BrowserAct 账号的 API key）。工作流自动安装固定版本 `browser-act-cli==1.6.4` 并配置身份。
2. 如使用 Render Deploy Hook，可添加 `RENDER_DEPLOY_HOOK_URL`；更新价格提交后可触发部署。
3. 在 Actions 手动运行 Monthly Price Update 进行首次端到端验证。第三方来源不可用时保留旧报价；程序不把无匹配、抓取错误、冲突价格当成成功更新。
4. 页面显示最后记录价格的月份及最近检查的匹配覆盖率，未匹配的报价不是新验证价格。
5. 本地运行 `python scripts/update_prices.py --dry-run --brand MOZA` 前需安装并配置 BrowserAct。也可以通过 `BROWSER_ACT_BIN` 指定可执行文件。

### 离线回归测试

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

测试覆盖公开静态路由、模糊匹配、价格合法性及失败时不写文件。实时价格检查需要可用 API key 和来源访问权限。
