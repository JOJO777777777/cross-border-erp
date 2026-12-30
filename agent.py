#!/usr/bin/env python3
"""AI Agent 运营引擎：经营诊断、自然语言问答、可选大模型接入与可执行动作"""
import datetime
import json
import requests
from collections import defaultdict

EXCLUDED_STATUS = ("已取消", "退款")


class AgentError(Exception):
    pass


def _num(v, default=0):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return default


def _money(v, digits=2):
    return f"¥{_num(v):,.{digits}f}"


def load_settings(conn):
    out = {}
    for r in conn.execute("SELECT key, value FROM settings").fetchall():
        try:
            out[r["key"]] = json.loads(r["value"])
        except Exception:
            out[r["key"]] = r["value"]
    return out


def build_metrics(conn):
    """从 ERP 实时数据构建经营指标快照"""
    settings = load_settings(conn)
    fx = settings.get("fx") or {}
    companies_fx = lambda c: _num(fx.get(c), 1.0)

    products = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM products").fetchall()}
    warehouses = {r["id"]: dict(r) for r in conn.execute("SELECT * FROM warehouses").fetchall()}
    suppliers = [dict(r) for r in conn.execute("SELECT * FROM suppliers ORDER BY id").fetchall()]
    orders = [dict(r) for r in conn.execute("SELECT * FROM orders").fetchall()]
    inventory = [dict(r) for r in conn.execute("SELECT * FROM inventory").fetchall()]
    expenses = [dict(r) for r in conn.execute("SELECT * FROM expenses").fetchall()]
    purchases = [dict(r) for r in conn.execute("SELECT * FROM purchases").fetchall()]

    today = datetime.date.today()
    month = today.strftime("%Y-%m")
    prev = (today.replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")

    def order_finance(o):
        rate = companies_fx(o.get("currency"))
        revenue = _num(o.get("qty")) * _num(o.get("unit_price")) * rate
        p = products.get(o.get("product_id")) or {}
        cost = _num(o.get("qty")) * _num(p.get("cost"))
        commission = revenue * _num(o.get("commission_rate"))
        shipping = _num(o.get("shipping_fee")) * rate
        return {"revenue": revenue, "cost": cost, "commission": commission, "shipping": shipping,
                "profit": revenue - cost - commission - shipping}

    valid = [o for o in orders if o.get("status") not in EXCLUDED_STATUS]
    m_orders = [o for o in valid if str(o.get("created_at", ""))[:7] == month]
    p_orders = [o for o in valid if str(o.get("created_at", ""))[:7] == prev]
    m_rev = sum(order_finance(o)["revenue"] for o in m_orders)
    m_gross = sum(order_finance(o)["profit"] for o in m_orders)
    m_exp = sum(_num(e.get("amount")) * companies_fx(e.get("currency")) for e in expenses if str(e.get("date", ""))[:7] == month)
    m_profit = m_gross - m_exp
    p_rev = sum(order_finance(o)["revenue"] for o in p_orders)
    growth = ((m_rev - p_rev) / p_rev * 100) if p_rev else 0.0
    margin = (m_profit / m_rev * 100) if m_rev else 0.0

    by_platform = defaultdict(lambda: {"revenue": 0.0, "profit": 0.0, "orders": 0})
    by_product = defaultdict(lambda: {"qty": 0, "revenue": 0.0, "profit": 0.0, "sku": "", "name": ""})
    daily = defaultdict(float)
    for o in valid:
        f = order_finance(o)
        pf = by_platform[o.get("platform") or "未知"]
        pf["revenue"] += f["revenue"]
        pf["profit"] += f["profit"]
        pf["orders"] += 1
        p = products.get(o.get("product_id")) or {}
        pr = by_product[o.get("product_id")]
        pr["qty"] += int(_num(o.get("qty")))
        pr["revenue"] += f["revenue"]
        pr["profit"] += f["profit"]
        pr["sku"] = p.get("sku", "")
        pr["name"] = p.get("name", "")
        daily[str(o.get("created_at", ""))[:10]] += f["revenue"]

    # 近 30 天日均销量（按 SKU）
    since = (today - datetime.timedelta(days=30)).isoformat()
    recent_qty = defaultdict(int)
    for o in valid:
        if str(o.get("created_at", ""))[:10] >= since:
            recent_qty[o.get("product_id")] += int(_num(o.get("qty")))

    inv_by_product = defaultdict(int)
    for i in inventory:
        inv_by_product[i.get("product_id")] += max(0, int(_num(i.get("available"))))

    low_stock = []
    overstock = []
    for pid, p in products.items():
        avail = inv_by_product.get(pid, 0)
        safety = 20
        daily_sell = recent_qty.get(pid, 0) / 30.0
        days_left = (avail / daily_sell) if daily_sell > 0 else 999
        if avail <= safety or (daily_sell > 0 and days_left < 14):
            low_stock.append({"product_id": pid, "sku": p["sku"], "name": p["name"],
                              "available": avail, "daily_sell": round(daily_sell, 2),
                              "days_left": round(days_left, 1), "safety": safety})
        elif daily_sell > 0 and 90 < days_left < 1000:
            overstock.append({"product_id": pid, "sku": p["sku"], "name": p["name"],
                              "available": avail, "days_left": round(days_left, 1)})

    pending = [o for o in orders if o.get("status") == "待发货"]
    cancelled = [o for o in orders if o.get("status") in ("已取消", "退款")]
    sync_states = {}
    for r in conn.execute("SELECT * FROM amazon_config").fetchall():
        sync_states["Amazon"] = r["last_sync_at"] or ""
    for r in conn.execute("SELECT * FROM mercadolibre_config").fetchall():
        sync_states["Mercado Libre"] = r["last_sync_at"] or ""

    return {
        "month": month, "prev_month": prev, "today": today.isoformat(),
        "fx": fx, "products": products, "warehouses": warehouses, "suppliers": suppliers,
        "orders": orders, "inventory": inventory, "expenses": expenses, "purchases": purchases,
        "valid_orders": valid, "month_orders": m_orders,
        "revenue": round(m_rev, 2), "profit": round(m_profit, 2), "gross_profit": round(m_gross, 2),
        "expense": round(m_exp, 2), "margin": round(margin, 1), "growth": round(growth, 1),
        "prev_revenue": round(p_rev, 2), "order_count": len(m_orders),
        "avg_order_value": round(m_rev / len(m_orders), 2) if m_orders else 0,
        "platforms": sorted([{"platform": k, **v} for k, v in by_platform.items()], key=lambda x: -x["revenue"]),
        "top_products": sorted(list(by_product.values()), key=lambda x: -x["revenue"])[:8],
        "daily": dict(sorted(daily.items())[-14:]),
        "low_stock": sorted(low_stock, key=lambda x: x["days_left"])[:10],
        "overstock": sorted(overstock, key=lambda x: -x["days_left"])[:8],
        "pending_orders": pending, "problem_orders": cancelled,
        "sync_states": sync_states,
    }


def _suggest_purchase(metrics, sku_info):
    pid = sku_info["product_id"]
    p = metrics["products"].get(pid) or {}
    daily = max(sku_info["daily_sell"], 0.5)
    qty = max(20, min(300, int(round(daily * 30 - sku_info["available"]))))
    wid = None
    for i in metrics["inventory"]:
        if i.get("product_id") == pid:
            wid = i.get("warehouse_id")
            break
    supplier = (metrics["suppliers"] or [{}])[0]
    return {
        "type": "create_purchase",
        "label": f"生成补货采购单（{qty} 件）",
        "payload": {
            "product_id": pid, "warehouse_id": wid, "supplier_id": supplier.get("id"),
            "qty": qty, "unit_cost": p.get("cost", 0), "currency": "CNY",
            "eta": (datetime.date.today() + datetime.timedelta(days=int(supplier.get("lead_time") or 15))).isoformat(),
        },
    }


def briefing(conn):
    """主动巡检：输出高优先级经营建议（每条都可一键执行）"""
    m = build_metrics(conn)
    actions = []

    if m["low_stock"]:
        top = m["low_stock"][0]
        actions.append({
            "id": "low_stock", "level": "high", "tag": "库存预警",
            "title": f"{top['sku']} 预计 {top['days_left']} 天断货",
            "detail": f"当前可售 {top['available']} 件，近 30 天日均 {top['daily_sell']} 件，共 {len(m['low_stock'])} 个 SKU 低于安全线。",
            "action": _suggest_purchase(m, top),
        })

    if len(m["pending_orders"]) >= 3:
        actions.append({
            "id": "pending_ship", "level": "high", "tag": "履约待办",
            "title": f"{len(m['pending_orders'])} 笔订单待发货",
            "detail": "待发货订单积压会影响平台时效评分，可批量生成物流单并发货。",
            "action": {"type": "ship_pending_orders", "label": "一键批量发货", "payload": {"limit": 20}},
        })

    if m["revenue"] > 0 and m["margin"] < 15:
        actions.append({
            "id": "low_margin", "level": "high", "tag": "利润风险",
            "title": f"本月毛利率仅 {m['margin']}%",
            "detail": f"营收 {_money(m['revenue'])}，费用 {_money(m['expense'])}，净利润 {_money(m['profit'])}。建议检查广告投放、佣金率与定价。",
            "action": None,
        })

    if m["expense"] > 0 and m["revenue"] > 0 and m["expense"] / m["revenue"] > 0.25:
        actions.append({
            "id": "high_expense", "level": "medium", "tag": "费用异常",
            "title": f"本月费用占营收 {m['expense'] / m['revenue'] * 100:.1f}%",
            "detail": f"各类费用合计 {_money(m['expense'])}，高于 25% 参考线，建议到财务核算页拆解广告与仓储成本。",
            "action": None,
        })

    if m["top_products"]:
        best = m["top_products"][0]
        actions.append({
            "id": "top_product", "level": "info", "tag": "爆款洞察",
            "title": f"{best['sku']} 贡献营收 {_money(best['revenue'])}",
            "detail": f"近 30 天售出 {best['qty']} 件，贡献毛利 {_money(best['profit'])}，建议优先保障该 SKU 库存与广告预算。",
            "action": None,
        })

    problem = len(m["problem_orders"])
    if problem >= 5:
        actions.append({
            "id": "returns", "level": "medium", "tag": "售后关注",
            "title": f"累计 {problem} 笔取消 / 退款订单",
            "detail": "退款与取消率偏高时建议核查商品描述、库存准确率及物流时效。",
            "action": None,
        })

    if m["overstock"]:
        os = m["overstock"][0]
        actions.append({
            "id": "overstock", "level": "info", "tag": "积压提醒",
            "title": f"{os['sku']} 库存可支撑 {os['days_left']} 天",
            "detail": f"当前库存 {os['available']} 件，动销偏慢，可考虑组合促销或降低补货量。",
            "action": None,
        })

    def _stale(t):
        if not t:
            return True
        try:
            return (datetime.datetime.now() - datetime.datetime.strptime(str(t)[:19], "%Y-%m-%d %H:%M:%S")).days >= 1
        except ValueError:
            return True

    stale = [p for p, t in m["sync_states"].items() if _stale(t)]
    if stale:
        actions.append({
            "id": "platform_sync", "level": "info", "tag": "数据同步",
            "title": f"{'、'.join(stale)} 建议同步最新订单",
            "detail": "平台订单与库存同步可保持 ERP 数据实时准确，避免超卖与漏单。",
            "action": {"type": "sync_platform", "label": f"同步 {stale[0]}", "payload": {"platform": stale[0]}},
        })

    level_order = {"high": 0, "medium": 1, "info": 2}
    actions.sort(key=lambda x: level_order[x["level"]])
    return {"metrics_summary": {
        "month": m["month"], "revenue": m["revenue"], "profit": m["profit"],
        "margin": m["margin"], "growth": m["growth"], "order_count": m["order_count"],
        "pending": len(m["pending_orders"]), "low_stock": len(m["low_stock"]),
    }, "actions": actions[:6]}


def _data_brief(m):
    """给大模型的精简数据快照（控制 token）"""
    return {
        "月份": m["month"], "本月营收CNY": m["revenue"], "本月净利润CNY": m["profit"],
        "毛利率%": m["margin"], "营收环比%": m["growth"], "本月订单数": m["order_count"],
        "客单价CNY": m["avg_order_value"], "本月费用CNY": m["expense"],
        "待发货订单": len(m["pending_orders"]), "取消退款订单": len(m["problem_orders"]),
        "平台表现": [{"平台": x["platform"], "营收": round(x["revenue"], 2), "利润": round(x["profit"], 2), "订单": x["orders"]} for x in m["platforms"]],
        "热销商品": [{"SKU": x["sku"], "名称": x["name"], "销量": x["qty"], "营收": round(x["revenue"], 2), "毛利": round(x["profit"], 2)} for x in m["top_products"]],
        "低库存SKU": [{"SKU": x["sku"], "可售": x["available"], "日均销量": x["daily_sell"], "可售天数": x["days_left"]} for x in m["low_stock"]],
        "积压SKU": [{"SKU": x["sku"], "可售": x["available"], "可售天数": x["days_left"]} for x in m["overstock"]],
        "汇率": m["fx"],
    }


def _local_answer(question, m, brief, conn=None):
    q = (question or "").strip().lower()
    if any(k in q for k in ("库存", "缺货", "补货", "断货", "安全库存", "备货")):
        if not m["low_stock"]:
            return "目前所有 SKU 库存均高于安全线，暂无断货风险。如需按近 30 天销量重新测算，可稍后再问。"
        lines = [f"当前有 {len(m['low_stock'])} 个 SKU 需要关注，按近 30 天日均销量估算："]
        for x in m["low_stock"][:5]:
            lines.append(f"• {x['sku']}（{x['name']}）：可售 {x['available']} 件，日均 {x['daily_sell']} 件，约 {x['days_left']} 天售罄")
        lines.append("建议优先给最紧急的 SKU 生成补货采购单，或在「库存管理」中调拨现货。")
        return "\n".join(lines)
    if any(k in q for k in ("平台", "亚马逊", "美客多", "amazon", "mercado")):
        if not m["platforms"]:
            return "当前还没有有效订单数据。"
        lines = ["各平台营收与利润排行（人民币）："]
        for x in m["platforms"][:6]:
            lines.append(f"• {x['platform']}：{x['orders']} 单，营收 {_money(x['revenue'])}，毛利 {_money(x['profit'])}")
        top = m["platforms"][0]
        lines.append(f"最赚钱的是 {top['platform']}，建议把资源向其倾斜，同时关注低利润平台的佣金与物流成本。")
        return "\n".join(lines)
    if any(k in q for k in ("利润", "毛利", "赚钱", "亏", "成本", "费用", "佣金")):
        return (f"{m['month']} 月营收 {_money(m['revenue'])}，营销/平台等额外费用 {_money(m['expense'])}，"
                f"净利润 {_money(m['profit'])}，毛利率 {m['margin']}%。订单毛利已扣除采购成本、平台佣金与运费；"
                f"最高毛利商品为 {m['top_products'][0]['sku'] if m['top_products'] else '暂无'}。"
                f"{'毛利率低于 15%，建议排查高佣金与广告投放。' if m['margin'] < 15 else '利润水平健康，可继续放大爆款投入。'}")
    if any(k in q for k in ("热销", "爆款", "销量", "排行", "商品", "sku")):
        if not m["top_products"]:
            return "暂无商品销售数据。"
        lines = ["按营收排序的热销商品："]
        for x in m["top_products"][:5]:
            lines.append(f"• {x['sku']} {x['name']}：{x['qty']} 件，营收 {_money(x['revenue'])}，毛利 {_money(x['profit'])}")
        return "\n".join(lines)
    if any(k in q for k in ("发货", "待发", "物流", "履约", "订单")):
        return (f"当前待发货 {len(m['pending_orders'])} 笔，累计取消/退款 {len(m['problem_orders'])} 笔，"
                f"本月有效订单 {m['order_count']} 笔，客单价 {_money(m['avg_order_value'])}。"
                + ("建议点击「一键批量发货」清理积压。" if len(m["pending_orders"]) >= 3 else "履约状态正常。"))
    if any(k in q for k in ("销售", "营收", "业绩", "本月", "环比", "增长", "概况", "总结")):
        return (f"{m['month']} 月经营概况：营收 {_money(m['revenue'])}（环比 {m['growth']:+.1f}%），"
                f"净利润 {_money(m['profit'])}，毛利率 {m['margin']}%，订单 {m['order_count']} 笔，"
                f"客单价 {_money(m['avg_order_value'])}。待发货 {len(m['pending_orders'])} 笔，低库存预警 {len(m['low_stock'])} 个 SKU。")
    if any(k in q for k in ("汇率", "币种", "美元", "比索", "雷亚尔")):
        cur = m["fx"]
        return "当前汇率（1 单位外币折合人民币）：" + "，".join(f"{k}={v}" for k, v in list(cur.items())[:12]) + "。可在「系统设置 → 汇率设置」中调整。"
    if any(k in q for k in ("建议", "怎么办", "优化", "诊断", "运营", "风险", "巡检")):
        acts = briefing(conn)["actions"] if conn is not None else []
        lines = ["基于实时数据的经营诊断："]
        for i, a in enumerate(acts[:4], 1):
            lines.append(f"{i}. [{a['tag']}] {a['title']} —— {a['detail']}")
        return "\n".join(lines)
    return ("我可以基于 ERP 实时数据回答经营问题，例如：\n"
            "• 本月营收和利润怎么样？\n• 哪些 SKU 快断货了，需要补多少？\n"
            "• 哪个平台最赚钱？\n• 有哪些待发货订单？\n• 给我一份经营诊断建议\n"
            f"\n当前概览：{m['month']} 月营收 {_money(m['revenue'])}，净利润 {_money(m['profit'])}，低库存 {len(m['low_stock'])} 个 SKU。")


def llm_chat(question, m, llm_conf, timeout=35):
    """OpenAI 兼容接口（支持腾讯混元 / DeepSeek / OpenAI 等）"""
    base = (llm_conf.get("base_url") or "").strip().rstrip("/")
    key = (llm_conf.get("api_key") or "").strip()
    model = (llm_conf.get("model") or "").strip()
    if not (base and key and model and "••••" not in key):
        raise AgentError("未配置完整的大模型参数（API 地址 / Key / 模型名）")
    url = base + ("/chat/completions" if not base.endswith("/chat/completions") else "")
    system = (
        "你是跨境电商 ERP 的资深运营 Agent。只依据下面提供的实时经营数据回答问题，"
        "用简体中文、简洁专业、给出具体数字与可执行建议，绝不编造数据。\n\n"
        "实时数据(JSON)：\n" + json.dumps(_data_brief(m), ensure_ascii=False)
    )
    resp = requests.post(url, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, json={
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": question}],
        "temperature": 0.3,
        "max_tokens": 900,
    }, timeout=timeout)
    if resp.status_code >= 400:
        raise AgentError(f"大模型请求失败 ({resp.status_code})：{resp.text[:220]}")
    data = resp.json()
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise AgentError("大模型返回格式异常")
    return str(text).strip()


def answer(question, m, llm_conf, conn):
    """优先用大模型，未配置或出错时自动降级为内置离线引擎"""
    q = (question or "").strip()
    if not q:
        return "请输入你想询问的经营问题。"
    configured = all((llm_conf.get(k) for k in ("base_url", "api_key", "model"))) and "••••" not in (llm_conf.get("api_key") or "")
    if configured:
        try:
            return llm_chat(q, m, llm_conf)
        except Exception as e:
            return _local_answer(q, m, None, conn) + f"\n\n（大模型调用失败，已自动切换内置引擎：{str(e)[:120]}）"
    return _local_answer(q, m, None, conn)


def test_llm(llm_conf):
    base = (llm_conf.get("base_url") or "").strip().rstrip("/")
    key = (llm_conf.get("api_key") or "").strip()
    model = (llm_conf.get("model") or "").strip()
    if not (base and key and model and "••••" not in key):
        raise AgentError("请先填写完整的 API 地址、API Key 与模型名")
    url = base + ("/chat/completions" if not base.endswith("/chat/completions") else "")
    resp = requests.post(url, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"}, json={
        "model": model, "messages": [{"role": "user", "content": "只回复两个字：正常"}], "max_tokens": 20,
    }, timeout=25)
    if resp.status_code >= 400:
        raise AgentError(f"模型连接失败 ({resp.status_code})：{resp.text[:220]}")
    data = resp.json()
    try:
        reply = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise AgentError("模型返回格式异常")
    return {"ok": True, "message": "模型连接成功：" + str(reply).strip()[:60], "model": model}


def execute_action(conn, action_type, payload, handlers=None):
    """白名单工具执行，所有操作记录审计日志"""
    handlers = handlers or {}
    payload = payload or {}
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        if action_type == "create_purchase":
            pid = payload.get("product_id")
            p = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if not p:
                raise AgentError("商品不存在")
            qty = max(1, int(_num(payload.get("qty"), 30)))
            cost = _num(payload.get("unit_cost"), p["cost"])
            wid = payload.get("warehouse_id") or (conn.execute("SELECT id FROM inventory WHERE product_id=? LIMIT 1", (pid,)).fetchone() or {}).get("id")
            if not wid:
                wid = conn.execute("SELECT id FROM warehouses ORDER BY id LIMIT 1").fetchone()["id"]
            sid = payload.get("supplier_id") or (conn.execute("SELECT id FROM suppliers ORDER BY id LIMIT 1").fetchone() or {}).get("id")
            order_no = "PO-AGENT-" + datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            conn.execute(
                "INSERT INTO purchases(order_no,supplier_id,product_id,warehouse_id,qty,unit_cost,currency,status,eta,created_at) VALUES(?,?,?,?,?,?,?,'待到货',?,?)",
                (order_no, sid, pid, wid, qty, cost, payload.get("currency") or "CNY", payload.get("eta") or "", ts),
            )
            result = f"已生成补货采购单 {order_no}：{p['sku']} × {qty} 件，预计成本 {_money(cost * qty)}"

        elif action_type == "ship_pending_orders":
            limit = max(1, min(50, int(_num(payload.get("limit"), 20))))
            rows = conn.execute("SELECT * FROM orders WHERE status='待发货' ORDER BY id LIMIT ?", (limit,)).fetchall()
            if not rows:
                raise AgentError("当前没有待发货订单")
            for o in rows:
                tracking = "ML" + datetime.datetime.now().strftime("%y%m%d%H%M%S") + str(o["id"])[-3:]
                conn.execute("UPDATE orders SET status='已发货', tracking_no=?, carrier=?, shipped_at=? WHERE id=?",
                             (tracking, "DHL Express", ts, o["id"]))
                conn.execute("INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,created_at) VALUES(?,?,?,?,?,?,?)",
                             (o["id"], tracking, "DHL Express", o["shipping_fee"], "运输中", ts, ts))
            result = f"已批量发货 {len(rows)} 笔订单并生成物流单"

        elif action_type == "sync_platform":
            platform = payload.get("platform") or "Amazon"
            handler = handlers.get(platform)
            if not handler:
                raise AgentError("暂不支持同步该平台")
            r = handler(conn)
            result = r.get("message") or "同步完成"

        elif action_type == "adjust_inventory":
            iid = payload.get("inventory_id")
            row = conn.execute("SELECT * FROM inventory WHERE id=?", (iid,)).fetchone()
            if not row:
                raise AgentError("库存记录不存在")
            target = max(0, int(_num(payload.get("available"), row["available"])))
            diff = target - int(row["available"] or 0)
            conn.execute("UPDATE inventory SET available=?, updated_at=? WHERE id=?", (target, ts, iid))
            if diff:
                conn.execute("INSERT INTO stock_logs(product_id,warehouse_id,change,type,note,created_at) VALUES(?,?,?,?,?,?)",
                             (row["product_id"], row["warehouse_id"], diff, "Agent库存调整", payload.get("reason") or "AI Agent 建议执行", ts))
            result = f"库存已校准：{row['available']} → {target}（变动 {diff:+d}）"

        elif action_type == "create_expense":
            title = (payload.get("title") or "").strip() or "Agent 记录费用"
            amount = _num(payload.get("amount"))
            if amount <= 0:
                raise AgentError("费用金额必须大于 0")
            conn.execute("INSERT INTO expenses(title,type,platform,amount,currency,date,note,created_at) VALUES(?,?,?,?,?,?,?,?)",
                         (title, payload.get("type") or "广告费", payload.get("platform") or "", amount,
                          payload.get("currency") or "USD", payload.get("date") or datetime.date.today().isoformat(),
                          "AI Agent 记录", ts))
            result = f"已记录费用「{title}」{amount} {payload.get('currency') or 'USD'}"

        else:
            raise AgentError("不支持的 Agent 动作：" + str(action_type))

        conn.execute("INSERT INTO agent_actions(action_type,params,result,status,created_at) VALUES(?,?,?,'success',?)",
                     (action_type, json.dumps(payload, ensure_ascii=False), result, ts))
        conn.commit()
        return {"ok": True, "result": result}

    except Exception as e:
        conn.execute("INSERT INTO agent_actions(action_type,params,result,status,created_at) VALUES(?,?,?,'failed',?)",
                     (action_type, json.dumps(payload, ensure_ascii=False), str(e), ts))
        conn.commit()
        raise
