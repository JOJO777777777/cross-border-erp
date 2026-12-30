# 跨境智造 ERP · Cross-Border ERP

一套开箱即用的**跨境电商全渠道管理系统**，覆盖多平台订单、商品、多仓库存、采购、物流、财务核算与数据分析，并内置 **Amazon SP-API / Mercado Libre 官方接口同步** 与 **AI Agent 智能运营中心**。电脑浏览器与手机均可直接使用，多端共享同一份数据库。

> 在线体验：<https://aef38f145a5f70b40.app.workbuddy.host/?sharecode=GU2QG35M57>

---

## 核心特性

### 十个业务模块

| 模块       | 功能                                                                                   |
| -------- | ------------------------------------------------------------------------------------ |
| 工作台      | 本月营收 / 净利润 / 毛利率 / 环比、14 天趋势图、平台占比、待发货与低库存预警、AI 简报                                   |
| AI Agent | 实时经营巡检、自然语言问答、一键执行运营动作、执行审计、大模型可选接入                                                  |
| 订单管理     | Amazon / TikTok Shop / Shopee / Temu / eBay / 独立站 / 美客多订单，增删改查、状态流转、一键发货、利润拆解、CSV 导出 |
| 商品管理     | SKU、类目、采购成本、售价、毛利率与总库存                                                               |
| 库存管理     | FBA / 海外仓 / 国内仓多仓管理、在途、安全库存预警、入库 / 出库 / 调拨与流水                                        |
| 采购管理     | 供应商、采购单、预计到货、确认入库自动补库存                                                               |
| 物流发货     | 承运商、追踪号、运输中 / 已签收、批量发货                                                               |
| 财务核算     | 按实时汇率折算人民币，核算营收、采购成本、平台佣金、运费、广告与仓储费用、净利润                                             |
| 数据分析     | 近 6 个月营收毛利趋势、热销商品排行、目的国与平台分布                                                         |
| 系统设置     | 15 种币种汇率、平台与佣金率、平台 API 接入、Agent 模型配置、JSON 备份 / 恢复、重置演示数据                             |

### 真实业务联动

- 新增订单自动扣减对应 SKU 与仓库的可用库存；取消订单自动退回
- 采购单确认入库自动补充库存并写入库存流水
- 一键发货自动生成物流单与发货时间
- 财务按订单币种汇率、佣金率与费用记录实时重算利润
- 所有数据通过 REST API 读写 SQLite，电脑与手机实时同步

### 平台 API 接入（真实 / 模拟双模式）

两个平台均提供 **免凭证模拟模式**，无需开发者账号即可体验完整同步流程；切换真实模式后直连官方接口。

- **Amazon SP-API**（`amazon.py`）
  - 按现行官方规范：LWA Refresh Token 换取 Access Token、Tokens API 自动申请 RDT（受限数据令牌）、AWS SigV4 仅对 2023-10-02 前注册的老账号可选
  - 对接 Orders API v0（订单与商品明细）、FBA Inventory API v1（可售 / 在途库存）
  - 按 `AMZ-` 订单号去重，同步时自动扣减库存并记录同步日志
- **Mercado Libre**（`mercadolibre.py`）
  - 完整 OAuth 2.0 授权码流程、一键生成授权链接与回调、Refresh Token 自动轮换保存
  - 8 个拉美站点（MLM / MLB / MLA / MLC / MCO / MPE / MLU / MEC）与 7 种本地币种
  - 对接 `/users/me`、`/orders/search`、`/orders/{id}`（含 `sale_fee` 折算佣金率）、`/items` 在售库存
  - 按站点自动建仓并初始化备货，订单按订单号去重

### AI Agent 运营中心（`agent.py`）

- **主动巡检**：基于实时订单、库存、财务数据自动识别断货风险、发货积压、毛利异常、费用占比、爆款与滞销、平台同步提醒，按紧急程度排序
- **自然语言问答**：内置离线意图引擎，零配置即可回答营收 / 利润 / 环比、补货测算、平台排行、热销商品、待发货、经营诊断等问题
- **白名单动作执行**：自动生成补货采购单、批量发货、同步 Amazon / 美客多订单、库存校准、记录费用，全部写入执行审计记录
- **可选大模型**：支持任意 OpenAI 兼容接口（如腾讯混元 `https://api.hunyuan.cloud.tencent.com/v1` + `hunyuan-turbo`、DeepSeek），调用失败自动降级到内置引擎

---

## 技术栈

| 层   | 技术                                                                    |
| --- | --------------------------------------------------------------------- |
| 前端  | 原生 HTML5 / CSS3 / JavaScript（无构建步骤）、自绘 SVG 图表、PWA manifest、响应式布局与深色模式 |
| 后端  | Python 3 + Flask + requests                                           |
| 数据库 | SQLite（单文件，零外部依赖），16 张业务表                                             |
| 部署  | 任意支持 Python 的服务器 / 容器，单进程即可运行                                         |

---

## 快速开始

### 1. 安装依赖

```bash
pip3 install flask requests
```

### 2. 启动服务

```bash
python3 server.py
```

默认监听 `0.0.0.0:3000`，可通过环境变量修改端口：

```bash
PORT=8080 python3 server.py
```

### 3. 访问

- 电脑：`http://127.0.0.1:3000`
- 手机：与电脑处于同一局域网时，访问 `http://<电脑局域网IP>:3000`
- 首次启动自动建表并写入演示数据（160 笔订单、12 个 SKU、5 个仓库、30 条库存记录等）

### 4. 手机添加到主屏幕

用手机浏览器打开部署后的 HTTPS 链接 → 菜单「添加到主屏幕」，即可像原生 App 一样全屏使用（底部 Tab 导航、卡片式列表、全屏表单、深色模式）。

---

## 目录结构

```text
.
├── server.py                 # Flask 主服务：数据库、通用 CRUD、业务动作与全部 API
├── amazon.py                 # Amazon SP-API 客户端与模拟数据源
├── mercadolibre.py           # Mercado Libre OAuth 客户端与模拟数据源
├── agent.py                  # AI Agent 指标快照、巡检、问答与工具执行
├── .gitignore                # 忽略运行时数据库与缓存
└── static/
    ├── index.html            # 页面骨架与 PWA 引用
    ├── app.js                # 前端 SPA：10 个视图、图表、表单与交互
    ├── app.css               # 响应式样式、桌面侧边栏 / 手机底部导航
    ├── manifest.json         # PWA 配置
    ├── icon-192.png          # PWA 图标
    └── icon-512.png          # PWA 图标
```

运行时会自动生成 `data/erp.db`，该文件已加入 `.gitignore`，不会随代码提交。

---

## API 概览

| 分类       | 接口                                                                                           |
| -------- | -------------------------------------------------------------------------------------------- |
| 系统       | `GET /api/health`、`GET /api/data`、`POST /api/settings`                                       |
| 通用 CRUD  | `GET/POST /api/<table>`、`PUT/DELETE /api/<table>/<id>`                                       |
| 业务动作     | `POST /api/action/<name>`（入库、发货、调拨、备份恢复、重置演示数据等）                                             |
| Amazon   | `/api/amazon/config`、`/test`、`/sync`、`/sync_inventory`、`/logs`                               |
| 美客多      | `/api/mercadolibre/config`、`/auth_url`、`/callback`、`/test`、`/sync`、`/sync_inventory`、`/logs` |
| AI Agent | `/api/agent/config`、`/test`、`/briefing`、`/chat`、`/action`、`/history`                         |

验证后端是否正常接入：

```bash
curl http://127.0.0.1:3000/api/health
curl http://127.0.0.1:3000/api/data
```

---

## 接入真实平台凭证

所有凭证仅保存在服务端数据库，返回给前端时统一脱敏（如 `••••9999`），不会出现在 `/api/data` 明文中。

### Amazon SP-API

1. 使用**专业卖家账号**登录 Seller Central →「Partner Network / Develop Apps」注册私人开发者资料并勾选订单与库存相关角色
2. 创建 App Client（Production），在 LWA credentials 中获取 `Client identifier` 与 `Client secret`
3. 对应用执行自我授权，获得 `Atzr|` 开头的 `Refresh Token`
4. 在「系统设置 → Amazon 平台接入」切换到真实模式，填入三项凭证与 Marketplace ID（美国 `ATVPDKIKX0DER`、英国 `A1F83G8C2ARO7P`、德国 `A1PA6795UKMFR9`、日本 `AP6VNFYHPZ7TO`），点「测试连接」
5. 若 2023-10-02 前注册的老账号要求 SigV4，再补充可选的 AWS Access Key / Secret

> 订单与商品明细属于受限操作，系统会自动调用 Tokens API 申请 RDT；若返回 403，需在开发者资料中补充 PII 相关角色并重新审核。

### Mercado Libre

1. 在 [开发者中心](https://developers.mercadolibre.com.mx/) 创建应用，勾选 **Read / Write / Offline access**
2. Redirect URI 填写部署地址：`https://<你的域名>/api/mercadolibre/callback`
3. 将 App ID（Client ID）与 Client Secret 填入「系统设置 → Mercado Libre 平台接入」，选择站点后点「获取授权链接」完成店铺授权，令牌自动保存与轮换

### AI Agent 大模型（可选）

在「系统设置 → AI Agent 配置」填入任意 OpenAI 兼容接口的 Base URL、API Key 与模型名即可切换大模型；留空则使用内置离线引擎。

---

## 安全说明

- 平台与大模型凭证仅存服务端，前端一律只接收脱敏值；支持一键清除凭证
- Agent 动作执行采用白名单机制，禁止任意代码执行
- 生产环境部署建议置于 HTTPS 反向代理（Nginx / Caddy）之后，并及时修改演示数据、限制访问来源
- 本项目为自用 / 演示定位，未内置多用户权限体系；如需多人协作，建议补充账号认证与角色权限

---

## 后续可扩展方向

- 接入 TikTok Shop、Shopee、Temu、eBay 等更多平台 API
- Agent 定时巡检与主动推送（邮件 / 企微 / 飞书）
- 自动调价、广告投放联动、智能补货预测
- 多用户账号体系与细粒度权限、操作审计增强
- 迁移至 PostgreSQL / MySQL 以支撑更大数据量

---

## 许可证

MIT License —— 可自由使用与修改，欢迎按需二次开发。
