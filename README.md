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

1. 月度任务默认只使用公开 Shopify 商品目录，首先验证店铺当前币种为 USD，并只提取有库存、明确且唯一对应历史 SKU 的报价。
2. 如使用 Render Deploy Hook，可添加 `RENDER_DEPLOY_HOOK_URL`；更新价格提交后可触发部署。
3. 本地只读验收：`python scripts/update_prices.py --public-only --dry-run --timeout 25`。可附加 `--brand MOZA` 限定品牌。未匹配、冲突或无法访问的报价保留原值。
4. 其他来源仍可在已授权、版本兼容的 BrowserAct 环境中单独配置运行（不加 `--public-only`）。BrowserAct CLI 1.6.4 在本次验收环境中需要额外的版本握手，未通过线上采集验证，不应视为自动化采集成功。
5. 页面标注最后记录价格的月份及最近检查覆盖率，未匹配的报价不是新验证价格。公开来源零匹配时任务失败，不写价格文件。
6. 图表库 Chart.js 4.4.7 及 MIT 许可随仓库提供，不再依赖浏览器连接第三方 CDN。

### 离线回归测试

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

测试覆盖公开静态路由、模糊匹配、价格合法性及失败时不写文件。公开商品目录的实时检查无需 API key；其他来源需要合法的访问权限及兼容的凭证。

### P0 来源升级

- Simagic 改用官方 `simagic.com` USD 商品目录；Thermaltake 更新有效目录；VKB 改用当前 US 官网 `vkbsimcontrollers.com`，旧型号尚无可靠对应时维持旧记录。
- Fanatec 读取官方商品列表公开 JSON-LD 单一 USD 报价；Virpil 读取 US 官方商品详情页的明确 USD Offer（不依赖跨币种目录）。仅对源标题、商品 handle、变体等经核对的记录增加明确映射，DD 与 DD+ 不混淆。
- 公开来源的 advertised price 不等同于到手价；仅 Shopify 可售变体或明确未标注库存的官方 USD 报价参与匹配。无匹配、冲突报价、未获授权的来源保持历史值。
- Render 可用 `/healthz` 验证静态资源和报价文件可用性。

### P1：发布质量门禁与可观测性

- 价格更新前验证目录的两组商品数组、SKU 唯一性与有效价格；更新后验证商品身份、备注及已接受的价格变更，拒绝额外改变或漏更新。
- 仅存在互相冲突的报价时不发布新数据、不更新时间；部分失败时仅发布无冲突且可匹配的报价。检查范围内的覆盖率和冲突数单独统计，不把历史价格视为现价。
- 新增只读 `/api/coverage`，提供目录 SKU 数量、记录价格月份、最新检查状态；没有检查记录时明确标记为未验证。`/healthz` 同时验证价格目录可解析。
- 自动更新工作流在发布前检查 JavaScript 语法，并保留结构化更新审计（30 天，只有公开目录报价及变更记录，不包含原始网页或凭证）。

### P3: validated product identity and source coverage

The collector uses exact reviewed official handle/title/variant mappings in
addition to the existing strict product identity matcher. It does not map newer
generations, accessories, refurbished stock, different platforms or ambiguous
multi-variant kits to an older catalog entry. Official USD Asetek US product
detail pages are now supported. Logitech range/aggregate prices are still not
eligible as single prices.

For Shopify offers the coverage report now retains the product detail URL and
the numeric variant identifier when the public catalog supplies it. Per-brand
coverage additionally reports extracted candidate counts, source configuration
and classified source failures. Unverified or conflicting rows keep their
previous recorded price and remain explicitly marked unverified/conflict.

No new service, paid API, proxy or dependency is required. Real trials should
run against a copy of the production catalog before publishing; the existing
catalog guard rejects unexpected changes and preserves all product entries.

### P4 运行可靠性

- `GET /api/operational-status` 区分总商品、已验证产品、冲突及最近核验时间；40 天为月度更新时效阈值。未核验价格仍保留原值，不标为新价格。
- 全部报价采集失败时保留价格文件，并输出失败审计（dry-run 不写入）。月度工作流上传审计并核对生产 JS 文件哈希；Render 已启用 main 自动部署，旧部署钩子仅保留为手动操作，不重复自动触发。若部署迟迟未同步，检查实际部署状态再手动操作。

### P6: offline snapshot verification

`python scripts/verify_snapshot.py /private/prices.js --sha256 EXPECTED_SHA256`
checks the complete SKU ledger, verification scope, brand totals, actual stored
price and evidence metadata without executing JavaScript or making network
requests. `/api/coverage` and `/api/operational-status` also expose the snapshot
checksum and distinguish not-checked from checked-but-unverified products.
A malformed or inconsistent verification ledger returns 503 on the data status
endpoints, rather than reporting incorrect coverage. Keep archives private.

### P7 verified market analysis
`GET /api/market-analysis` groups the validated current snapshot by brand, category and brand/category. Coverage and conflict counts are explicit; min/median/max USD prices use verified products only (null without evidence). The digest and check timestamp identify the snapshot. These statistics cover observed products, not the whole market.
