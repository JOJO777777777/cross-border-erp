#!/usr/bin/env python3
"""跨境电商 ERP 系统后端服务 (Flask + SQLite)"""
import os
import json
import random
import sqlite3
import datetime
from flask import Flask, request, jsonify, send_from_directory
import amazon
import mercadolibre
import agent

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("ERP_DB_PATH", os.path.join(BASE_DIR, "data", "erp.db"))
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "static"), static_url_path="")

TABLES = {
    "products": ["id", "sku", "name", "category", "platform", "cost", "price", "currency", "weight", "status", "created_at"],
    "warehouses": ["id", "name", "code", "type", "country", "created_at"],
    "inventory": ["id", "product_id", "warehouse_id", "available", "inbound", "safety", "updated_at"],
    "stock_logs": ["id", "product_id", "warehouse_id", "change", "type", "note", "created_at"],
    "suppliers": ["id", "name", "contact", "country", "lead_time", "created_at"],
    "purchases": ["id", "order_no", "supplier_id", "product_id", "warehouse_id", "qty", "unit_cost", "currency", "status", "eta", "created_at"],
    "orders": ["id", "order_no", "platform", "buyer", "country", "product_id", "warehouse_id", "qty", "unit_price", "currency", "shipping_fee", "commission_rate", "status", "tracking_no", "carrier", "note", "created_at", "shipped_at"],
    "shipments": ["id", "order_id", "tracking_no", "carrier", "shipping_fee", "status", "shipped_at", "delivered_at", "created_at"],
    "expenses": ["id", "title", "type", "platform", "amount", "currency", "date", "note", "created_at"],
    "settings": ["id", "key", "value", "updated_at"],
    "sync_logs": ["id", "platform", "action", "mode", "total", "imported", "skipped", "message", "created_at"],
    "amazon_config": ["id", "key", "mode", "client_id", "client_secret", "refresh_token", "aws_access_key", "aws_secret_key",
                      "region", "endpoint", "marketplace_id", "seller_id", "last_sync_at", "updated_at"],
    "mercadolibre_config": ["id", "key", "mode", "client_id", "client_secret", "access_token", "refresh_token",
                            "site_id", "seller_id", "redirect_uri", "last_sync_at", "updated_at"],
    "agent_config": ["id", "key", "mode", "base_url", "api_key", "model", "updated_at"],
    "agent_messages": ["id", "role", "question", "answer", "engine", "created_at"],
    "agent_actions": ["id", "action_type", "params", "result", "status", "created_at"],
}

SECRET_FIELDS = ("client_secret", "refresh_token", "aws_secret_key", "aws_access_key", "client_id")
ML_SECRET_FIELDS = ("client_secret", "access_token", "refresh_token", "client_id")
AGENT_SECRET_FIELDS = ("api_key",)


def mask_secret(s):
    s = s or ""
    return ("••••" + s[-4:]) if len(s) > 4 else ("••••" if s else "")


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today():
    return datetime.date.today().isoformat()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def rows_to_dicts(rows):
    return [dict(r) for r in rows]


def init_schema(conn):
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sku TEXT NOT NULL UNIQUE, name TEXT NOT NULL, category TEXT DEFAULT '',
        platform TEXT DEFAULT '', cost REAL DEFAULT 0, price REAL DEFAULT 0,
        currency TEXT DEFAULT 'USD', weight REAL DEFAULT 0,
        status TEXT DEFAULT '在售', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS warehouses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, code TEXT NOT NULL UNIQUE, type TEXT DEFAULT '海外仓',
        country TEXT DEFAULT '', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL, warehouse_id INTEGER NOT NULL,
        available INTEGER DEFAULT 0, inbound INTEGER DEFAULT 0, safety INTEGER DEFAULT 10,
        updated_at TEXT DEFAULT '',
        UNIQUE(product_id, warehouse_id)
    );
    CREATE TABLE IF NOT EXISTS stock_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER NOT NULL, warehouse_id INTEGER NOT NULL,
        change INTEGER DEFAULT 0, type TEXT DEFAULT '', note TEXT DEFAULT '', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, contact TEXT DEFAULT '', country TEXT DEFAULT '',
        lead_time INTEGER DEFAULT 15, created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_no TEXT NOT NULL, supplier_id INTEGER, product_id INTEGER, warehouse_id INTEGER,
        qty INTEGER DEFAULT 0, unit_cost REAL DEFAULT 0, currency TEXT DEFAULT 'CNY',
        status TEXT DEFAULT '待到货', eta TEXT DEFAULT '', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_no TEXT NOT NULL UNIQUE, platform TEXT NOT NULL, buyer TEXT DEFAULT '',
        country TEXT DEFAULT '', product_id INTEGER, warehouse_id INTEGER,
        qty INTEGER DEFAULT 1, unit_price REAL DEFAULT 0, currency TEXT DEFAULT 'USD',
        shipping_fee REAL DEFAULT 0, commission_rate REAL DEFAULT 0,
        status TEXT DEFAULT '待发货', tracking_no TEXT DEFAULT '', carrier TEXT DEFAULT '',
        note TEXT DEFAULT '', created_at TEXT DEFAULT '', shipped_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS shipments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER, tracking_no TEXT DEFAULT '', carrier TEXT DEFAULT '',
        shipping_fee REAL DEFAULT 0, status TEXT DEFAULT '运输中',
        shipped_at TEXT DEFAULT '', delivered_at TEXT DEFAULT '', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL, type TEXT DEFAULT '广告费', platform TEXT DEFAULT '',
        amount REAL DEFAULT 0, currency TEXT DEFAULT 'USD', date TEXT DEFAULT '',
        note TEXT DEFAULT '', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key TEXT NOT NULL UNIQUE, value TEXT NOT NULL, updated_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS sync_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        platform TEXT DEFAULT 'Amazon', action TEXT DEFAULT '', mode TEXT DEFAULT 'mock',
        total INTEGER DEFAULT 0, imported INTEGER DEFAULT 0, skipped INTEGER DEFAULT 0,
        message TEXT DEFAULT '', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS amazon_config (
        id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT NOT NULL UNIQUE,
        mode TEXT DEFAULT 'mock', client_id TEXT DEFAULT '', client_secret TEXT DEFAULT '',
        refresh_token TEXT DEFAULT '', aws_access_key TEXT DEFAULT '', aws_secret_key TEXT DEFAULT '',
        region TEXT DEFAULT 'us-east-1', endpoint TEXT DEFAULT 'NA',
        marketplace_id TEXT DEFAULT 'ATVPDKIKX0DER', seller_id TEXT DEFAULT '',
        last_sync_at TEXT DEFAULT '', updated_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS mercadolibre_config (
        id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT NOT NULL UNIQUE,
        mode TEXT DEFAULT 'mock', client_id TEXT DEFAULT '', client_secret TEXT DEFAULT '',
        access_token TEXT DEFAULT '', refresh_token TEXT DEFAULT '',
        site_id TEXT DEFAULT 'MLM', seller_id TEXT DEFAULT '', redirect_uri TEXT DEFAULT '',
        last_sync_at TEXT DEFAULT '', updated_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS agent_config (
        id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT NOT NULL UNIQUE,
        mode TEXT DEFAULT 'auto', base_url TEXT DEFAULT '', api_key TEXT DEFAULT '',
        model TEXT DEFAULT '', updated_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS agent_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT DEFAULT 'user', question TEXT DEFAULT '',
        answer TEXT DEFAULT '', engine TEXT DEFAULT 'local', created_at TEXT DEFAULT ''
    );
    CREATE TABLE IF NOT EXISTS agent_actions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, action_type TEXT DEFAULT '', params TEXT DEFAULT '',
        result TEXT DEFAULT '', status TEXT DEFAULT 'success', created_at TEXT DEFAULT ''
    );
    """)
    conn.execute("INSERT OR IGNORE INTO amazon_config(key, mode, region, endpoint, marketplace_id, updated_at) VALUES('default', 'mock', 'us-east-1', 'NA', 'ATVPDKIKX0DER', ?)", (now(),))
    conn.execute("INSERT OR IGNORE INTO mercadolibre_config(key, mode, site_id, updated_at) VALUES('default', 'mock', 'MLM', ?)", (now(),))
    conn.execute("INSERT OR IGNORE INTO agent_config(key, mode, updated_at) VALUES('default', 'auto', ?)", (now(),))
    conn.commit()


def default_settings():
    return {
        "fx": {"CNY": 1.0, "USD": 7.24, "EUR": 7.86, "GBP": 9.22, "JPY": 0.048, "CAD": 5.28, "AUD": 4.78, "SGD": 5.42,
               "MXN": 1.28, "BRL": 1.30, "ARS": 0.0072, "CLP": 0.0075, "COP": 0.0018, "PEN": 1.98, "UYU": 0.18},
        "platforms": ["Amazon", "Mercado Libre", "TikTok Shop", "Shopee", "Temu", "eBay", "独立站"],
        "currencies": ["CNY", "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "SGD", "MXN", "BRL", "ARS", "CLP", "COP", "PEN", "UYU"],
        "commission": {"Amazon": 0.15, "Mercado Libre": 0.16, "TikTok Shop": 0.08, "Shopee": 0.06, "Temu": 0.05, "eBay": 0.12, "独立站": 0.02},
        "company": "跨境智造 ERP",
    }


def ensure_settings_migration(conn):
    """为已有数据库补齐新增币种、平台与佣金配置"""
    defaults = default_settings()
    ts = now()
    for key, default_val in defaults.items():
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        if row:
            try:
                cur = json.loads(row["value"])
            except Exception:
                cur = default_val
            changed = False
            if isinstance(default_val, dict) and isinstance(cur, dict):
                for k, v in default_val.items():
                    if k not in cur:
                        cur[k] = v
                        changed = True
            elif isinstance(default_val, list) and isinstance(cur, list):
                for v in default_val:
                    if v not in cur:
                        cur.append(v)
                        changed = True
            if changed:
                conn.execute("UPDATE settings SET value=?, updated_at=? WHERE key=?", (json.dumps(cur, ensure_ascii=False), ts, key))
        else:
            conn.execute("INSERT INTO settings(key, value, updated_at) VALUES(?,?,?)", (key, json.dumps(default_val, ensure_ascii=False), ts))
    conn.commit()


def seed_demo(conn):
    if conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] > 0:
        return
    ts = now()
    # 默认设置
    for k, v in default_settings().items():
        conn.execute("INSERT OR REPLACE INTO settings(key, value, updated_at) VALUES(?,?,?)", (k, json.dumps(v, ensure_ascii=False), ts))

    products = [
        ("ELE-BT01", "无线降噪蓝牙耳机 Pro", "消费电子", "Amazon", 68, 39.9, "USD", 0.18, "在售"),
        ("ELE-PB20", "20000mAh 快充移动电源", "消费电子", "Amazon", 52, 32.5, "USD", 0.42, "在售"),
        ("HOM-LD12", "智能 RGB 灯带 5M", "家居照明", "TikTok Shop", 26, 22.9, "USD", 0.31, "在售"),
        ("HOM-DF08", "便携桌面加湿器", "家居生活", "Shopee", 32, 18.6, "USD", 0.35, "在售"),
        ("OUT-YG05", "瑜伽拉力带套装", "运动户外", "Temu", 19, 14.9, "USD", 0.28, "在售"),
        ("BAB-BT03", "婴儿硅胶辅食勺套装", "母婴用品", "Shopee", 14, 12.8, "USD", 0.12, "在售"),
        ("PET-GR09", "自动宠物饮水机", "宠物用品", "独立站", 75, 49.9, "USD", 0.85, "在售"),
        ("ELE-KB07", "机械键盘 87 键热插拔", "消费电子", "eBay", 115, 59.9, "USD", 0.92, "在售"),
        ("HOM-CL04", "收纳整理箱三件套", "家居生活", "Temu", 28, 16.9, "USD", 0.65, "在售"),
        ("OUT-BK11", "轻便防水双肩背包", "运动户外", "Amazon", 46, 29.9, "USD", 0.55, "在售"),
        ("BEA-MS02", "便携电动洁面仪", "美妆个护", "TikTok Shop", 34, 24.5, "USD", 0.16, "在售"),
        ("ELE-WC06", "磁吸无线充电支架", "消费电子", "独立站", 38, 26.9, "USD", 0.22, "在售"),
    ]
    conn.executemany(
        "INSERT INTO products(sku,name,category,platform,cost,price,currency,weight,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
        [p + (ts,) for p in products],
    )
    pids = [r[0] for r in conn.execute("SELECT id FROM products ORDER BY id").fetchall()]

    warehouses = [
        ("美西 FBA 仓", "US-WEST", "FBA", "美国"),
        ("美东 FBA 仓", "US-EAST", "FBA", "美国"),
        ("欧洲 FBA 仓", "EU-DE", "FBA", "德国"),
        ("日本海外仓", "JP-OUT", "海外仓", "日本"),
        ("深圳国内仓", "CN-SZ", "国内仓", "中国"),
    ]
    conn.executemany(
        "INSERT INTO warehouses(name,code,type,country,created_at) VALUES(?,?,?,?,?)",
        [w + (ts,) for w in warehouses],
    )
    wids = [r[0] for r in conn.execute("SELECT id FROM warehouses ORDER BY id").fetchall()]

    suppliers = [
        ("深圳华创电子科技有限公司", "陈经理 138-0012-8890", "中国", 12),
        ("东莞优品家居制造厂", "李经理 0769-8866-2031", "中国", 18),
        ("宁波户外运动用品有限公司", "王经理 0574-8821-5510", "中国", 20),
        ("广州美妆供应链有限公司", "周经理 020-8765-3328", "中国", 10),
    ]
    conn.executemany(
        "INSERT INTO suppliers(name,contact,country,lead_time,created_at) VALUES(?,?,?,?,?)",
        [s + (ts,) for s in suppliers],
    )
    sids = [r[0] for r in conn.execute("SELECT id FROM suppliers ORDER BY id").fetchall()]

    random.seed(20261229)
    # 库存：每个商品 2 个仓，少量低库存预警
    for idx, pid in enumerate(pids):
        wh_list = [wids[0], wids[2]] if idx % 2 == 0 else [wids[1], wids[3]]
        for j, wid in enumerate(wh_list):
            avail = random.randint(4, 18) if (idx in (2, 5, 8) and j == 0) else random.randint(45, 260)
            inbound = random.randint(0, 120) if random.random() < 0.45 else 0
            safety = 30
            conn.execute(
                "INSERT INTO inventory(product_id,warehouse_id,available,inbound,safety,updated_at) VALUES(?,?,?,?,?,?)",
                (pid, wid, avail, inbound, safety, ts),
            )
    # 给国内仓也放部分库存
    for pid in pids[:6]:
        conn.execute(
            "INSERT OR REPLACE INTO inventory(product_id,warehouse_id,available,inbound,safety,updated_at) VALUES(?,?,?,?,?,?)",
            (pid, wids[4], random.randint(80, 300), random.randint(0, 100), 20, ts),
        )

    platforms = ["Amazon", "TikTok Shop", "Shopee", "Temu", "eBay", "独立站"]
    countries = ["美国", "英国", "德国", "法国", "日本", "加拿大", "澳大利亚", "新加坡", "马来西亚"]
    buyers = ["James Wilson", "Emily Carter", "Lukas Weber", "Yuki Tanaka", "Sophie Martin", "Oliver Brown", "Anna Smith", "Daniel Kim", "Chloe Dubois", "Michael Lee"]
    carriers = ["DHL Express", "FedEx", "UPS", "4PX 递四方", "燕文物流", "USPS"]
    statuses = ["已完成"] * 84 + ["已发货"] * 26 + ["待发货"] * 34 + ["已取消"] * 8 + ["退款"] * 8

    today_d = datetime.date.today()
    for i in range(160):
        days_ago = random.randint(0, 59)
        d = today_d - datetime.timedelta(days=days_ago)
        created = d.strftime("%Y-%m-%d") + " " + f"{random.randint(8,22):02d}:{random.randint(0,59):02d}:{random.randint(0,59):02d}"
        platform = random.choice(platforms)
        pid = random.choice(pids)
        p = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        status = statuses[i] if days_ago > 2 else random.choice(["待发货", "已发货", "已完成", "待发货"])
        qty = random.choices([1, 2, 3, 4, 5], weights=[55, 25, 12, 5, 3])[0]
        ship_fee = round(random.uniform(2.5, 12.0), 2)
        commission = default_settings()["commission"].get(platform, 0.1)
        pref_currency = "EUR" if platform == "eBay" and random.random() < 0.3 else "USD"
        price = round(p["price"] * (1 + random.uniform(-0.04, 0.18)), 2)
        if pref_currency == "EUR":
            price = round(price * 0.92, 2)
        wh = wids[random.randint(0, 3)]
        tracking = f"{random.choice(['DHL','FX','UP','YT'])}{random.randint(10000000, 99999999)}" if status in ("已发货", "已完成") else ""
        carrier = random.choice(carriers) if tracking else ""
        shipped_at = (d + datetime.timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S") if tracking else ""
        order_no = f"{platform[:3].upper().replace(' ', '')}-{d.strftime('%y%m%d')}-{1000 + i}"
        conn.execute(
            """INSERT INTO orders(order_no,platform,buyer,country,product_id,warehouse_id,qty,unit_price,currency,
               shipping_fee,commission_rate,status,tracking_no,carrier,note,created_at,shipped_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (order_no, platform, random.choice(buyers), random.choice(countries), pid, wh, qty, price, pref_currency,
             ship_fee, commission, status, tracking, carrier, "", created, shipped_at),
        )
        if tracking:
            oid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            conn.execute(
                "INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,delivered_at,created_at) VALUES(?,?,?,?,?,?,?,?)",
                (oid, tracking, carrier, ship_fee, "已签收" if status == "已完成" else "运输中", shipped_at,
                 shipped_at if status == "已完成" else "", ts),
            )

    # 采购单
    for i in range(8):
        pid = pids[i]
        sid = sids[i % len(sids)]
        wid = wids[0] if i % 2 == 0 else wids[4]
        eta = (today_d + datetime.timedelta(days=random.randint(3, 25))).isoformat()
        status = "已入库" if i < 3 else ("运输中" if i < 6 else "待到货")
        order_no = f"PO-{today_d.strftime('%Y%m%d')}-{i+1:03d}"
        conn.execute(
            """INSERT INTO purchases(order_no,supplier_id,product_id,warehouse_id,qty,unit_cost,currency,status,eta,created_at)
               VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (order_no, sid, pid, wid, random.randint(100, 400), conn.execute("SELECT cost FROM products WHERE id=?", (pid,)).fetchone()[0],
             "CNY", status, eta, ts),
        )

    # 运营费用
    exp_types = ["广告费", "仓储费", "物流费", "平台年费", "工具软件费"]
    for i in range(12):
        d = (today_d - datetime.timedelta(days=random.randint(0, 45))).isoformat()
        conn.execute(
            "INSERT INTO expenses(title,type,platform,amount,currency,date,note,created_at) VALUES(?,?,?,?,?,?,?,?)",
            (f"{random.choice(platforms)} {random.choice(exp_types)}", random.choice(exp_types), random.choice(platforms),
             round(random.uniform(12, 85), 2), "USD", d, "", ts),
        )
    conn.commit()


def load_all(conn):
    data = {}
    for table in TABLES:
        data[table] = rows_to_dicts(conn.execute(f"SELECT * FROM {table} ORDER BY id").fetchall())
    settings = {}
    for row in data["settings"]:
        try:
            settings[row["key"]] = json.loads(row["value"])
        except Exception:
            settings[row["key"]] = row["value"]
    data["config"] = settings
    # 凭证脱敏，禁止明文回传前端
    for row in data.get("amazon_config", []):
        for k in SECRET_FIELDS:
            row[k] = mask_secret(row.get(k))
    for row in data.get("mercadolibre_config", []):
        for k in ML_SECRET_FIELDS:
            row[k] = mask_secret(row.get(k))
    for row in data.get("agent_config", []):
        for k in AGENT_SECRET_FIELDS:
            row[k] = mask_secret(row.get(k))
    return data


def log_stock(conn, pid, wid, change, typ, note):
    conn.execute(
        "INSERT INTO stock_logs(product_id,warehouse_id,change,type,note,created_at) VALUES(?,?,?,?,?,?)",
        (pid, wid, change, typ, note, now()),
    )


def ensure_inventory(conn, pid, wid):
    row = conn.execute("SELECT * FROM inventory WHERE product_id=? AND warehouse_id=?", (pid, wid)).fetchone()
    if not row:
        conn.execute(
            "INSERT INTO inventory(product_id,warehouse_id,available,inbound,safety,updated_at) VALUES(?,?,0,0,20,?)",
            (pid, wid, now()),
        )
        return conn.execute("SELECT * FROM inventory WHERE product_id=? AND warehouse_id=?", (pid, wid)).fetchone()
    return row


def clean_fields(table, payload):
    allowed = TABLES[table]
    return {k: v for k, v in payload.items() if k in allowed and k != "id"}


@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/manifest.json")
def manifest():
    return send_from_directory(app.static_folder, "manifest.json")


@app.route("/api/health")
def health():
    return jsonify({"ok": True, "time": now()})


@app.route("/api/data", methods=["GET"])
def api_data():
    conn = get_db()
    try:
        return jsonify(load_all(conn))
    finally:
        conn.close()


@app.route("/api/<table>", methods=["GET", "POST"])
def api_table(table):
    if table in ("settings", "amazon_config", "mercadolibre_config", "agent_config", "agent_messages", "agent_actions", "sync_logs"):
        return jsonify({"error": "请通过专用接口访问"}), 403
    if table not in TABLES:
        return jsonify({"error": "未知资源"}), 404
    conn = get_db()
    try:
        if request.method == "GET":
            return jsonify(rows_to_dicts(conn.execute(f"SELECT * FROM {table} ORDER BY id DESC").fetchall()))
        payload = request.get_json(silent=True) or {}
        fields = clean_fields(table, payload)
        if not fields:
            return jsonify({"error": "缺少有效字段"}), 400
        for key in ("created_at", "updated_at"):
            if key in TABLES[table] and key not in fields:
                fields[key] = now()

        if table == "orders":
            fields.setdefault("order_no", f"ORD-{datetime.datetime.now().strftime('%y%m%d%H%M%S')}-{random.randint(100,999)}")
            fields.setdefault("status", "待发货")
            fields.setdefault("currency", "USD")
            fields.setdefault("qty", 1)
            fields.setdefault("unit_price", 0)
            fields.setdefault("shipping_fee", 0)
            fields.setdefault("commission_rate", 0.12)
            if not fields.get("carrier") and fields.get("tracking_no"):
                fields["carrier"] = "其他物流"
            # 扣减库存
            if fields.get("product_id") and fields.get("warehouse_id") and fields["status"] != "已取消":
                inv = ensure_inventory(conn, int(fields["product_id"]), int(fields["warehouse_id"]))
                qty = int(fields.get("qty") or 1)
                conn.execute("UPDATE inventory SET available=MAX(0,available-?), updated_at=? WHERE id=?", (qty, now(), inv["id"]))
                log_stock(conn, int(fields["product_id"]), int(fields["warehouse_id"]), -qty, "订单出库", fields["order_no"])
            if fields.get("status") in ("已发货", "已完成") and not fields.get("shipped_at"):
                fields["shipped_at"] = now()

        elif table == "purchases":
            fields.setdefault("order_no", f"PO-{datetime.datetime.now().strftime('%y%m%d%H%M%S')}")
            fields.setdefault("status", "待到货")
            fields.setdefault("currency", "CNY")
            inv = ensure_inventory(conn, int(fields["product_id"]), int(fields["warehouse_id"]))
            conn.execute("UPDATE inventory SET inbound=inbound+?, updated_at=? WHERE id=?", (int(fields.get("qty") or 0), now(), inv["id"]))

        cols = ",".join(fields.keys())
        placeholders = ",".join("?" for _ in fields)
        conn.execute(f"INSERT INTO {table}({cols}) VALUES({placeholders})", list(fields.values()))
        new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

        if table == "orders" and fields.get("status") in ("已发货", "已完成") and fields.get("tracking_no"):
            conn.execute(
                "INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,created_at) VALUES(?,?,?,?,?,?,?)",
                (new_id, fields["tracking_no"], fields.get("carrier", ""), fields.get("shipping_fee", 0),
                 "已签收" if fields["status"] == "已完成" else "运输中", fields.get("shipped_at") or now(), now()),
            )
        conn.commit()
        row = conn.execute(f"SELECT * FROM {table} WHERE id=?", (new_id,)).fetchone()
        return jsonify(dict(row)), 201
    except sqlite3.IntegrityError as e:
        conn.rollback()
        return jsonify({"error": f"数据冲突或重复：{e}"}), 409
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/<table>/<int:item_id>", methods=["PUT", "DELETE"])
def api_item(table, item_id):
    if table in ("settings", "amazon_config", "mercadolibre_config", "agent_config", "agent_messages", "agent_actions", "sync_logs"):
        return jsonify({"error": "请通过专用接口访问"}), 403
    if table not in TABLES:
        return jsonify({"error": "未知资源"}), 404
    conn = get_db()
    try:
        old = conn.execute(f"SELECT * FROM {table} WHERE id=?", (item_id,)).fetchone()
        if not old:
            return jsonify({"error": "记录不存在"}), 404
        old = dict(old)
        if request.method == "DELETE":
            if table == "orders" and old["status"] != "已取消" and old.get("product_id") and old.get("warehouse_id"):
                inv = ensure_inventory(conn, old["product_id"], old["warehouse_id"])
                conn.execute("UPDATE inventory SET available=available+?, updated_at=? WHERE id=?", (int(old["qty"] or 1), now(), inv["id"]))
                log_stock(conn, old["product_id"], old["warehouse_id"], int(old["qty"] or 1), "订单删除退回", old["order_no"])
            conn.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
            if table == "orders":
                conn.execute("DELETE FROM shipments WHERE order_id=?", (item_id,))
            conn.commit()
            return jsonify({"ok": True})

        payload = request.get_json(silent=True) or {}
        fields = clean_fields(table, payload)
        if table == "orders":
            new_status = fields.get("status", old["status"])
            # 取消/恢复 库存联动
            if old["status"] != "已取消" and new_status == "已取消":
                inv = ensure_inventory(conn, old["product_id"], old["warehouse_id"])
                conn.execute("UPDATE inventory SET available=available+?, updated_at=? WHERE id=?", (int(old["qty"] or 1), now(), inv["id"]))
                log_stock(conn, old["product_id"], old["warehouse_id"], int(old["qty"] or 1), "订单取消退回", old["order_no"])
            elif old["status"] == "已取消" and new_status != "已取消":
                inv = ensure_inventory(conn, old["product_id"], old["warehouse_id"])
                conn.execute("UPDATE inventory SET available=MAX(0,available-?), updated_at=? WHERE id=?", (int(old["qty"] or 1), now(), inv["id"]))
                log_stock(conn, old["product_id"], old["warehouse_id"], -int(old["qty"] or 1), "订单恢复出库", old["order_no"])
            if new_status in ("已发货", "已完成") and not old.get("shipped_at"):
                fields["shipped_at"] = now()
            # 同步物流单
            if fields.get("tracking_no") and new_status in ("已发货", "已完成"):
                exists = conn.execute("SELECT id FROM shipments WHERE order_id=?", (item_id,)).fetchone()
                if not exists:
                    conn.execute(
                        "INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,created_at) VALUES(?,?,?,?,?,?,?)",
                        (item_id, fields["tracking_no"], fields.get("carrier", old.get("carrier", "")),
                         fields.get("shipping_fee", old.get("shipping_fee", 0)),
                         "已签收" if new_status == "已完成" else "运输中", fields.get("shipped_at") or now(), now()),
                    )
            elif fields.get("status") == "已完成":
                conn.execute("UPDATE shipments SET status='已签收', delivered_at=? WHERE order_id=?", (now(), item_id))

        if table == "purchases":
            new_status = fields.get("status", old["status"])
            if old["status"] != "已入库" and new_status == "已入库":
                inv = ensure_inventory(conn, old["product_id"], old["warehouse_id"])
                qty = int(old["qty"] or 0)
                conn.execute("UPDATE inventory SET inbound=MAX(0,inbound-?), available=available+?, updated_at=? WHERE id=?",
                             (qty, qty, now(), inv["id"]))
                log_stock(conn, old["product_id"], old["warehouse_id"], qty, "采购入库", old["order_no"])

        if not fields:
            return jsonify({"error": "缺少有效字段"}), 400
        sets = ",".join(f"{k}=?" for k in fields)
        conn.execute(f"UPDATE {table} SET {sets} WHERE id=?", list(fields.values()) + [item_id])
        conn.commit()
        row = conn.execute(f"SELECT * FROM {table} WHERE id=?", (item_id,)).fetchone()
        return jsonify(dict(row))
    except sqlite3.IntegrityError as e:
        conn.rollback()
        return jsonify({"error": f"数据冲突或重复：{e}"}), 409
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/settings", methods=["POST"])
def api_settings():
    payload = request.get_json(silent=True) or {}
    conn = get_db()
    try:
        for k, v in payload.items():
            conn.execute("INSERT OR REPLACE INTO settings(key,value,updated_at) VALUES(?,?,?)",
                         (k, json.dumps(v, ensure_ascii=False), now()))
        conn.commit()
        return jsonify({"ok": True, "config": load_all(conn)["config"]})
    finally:
        conn.close()


@app.route("/api/action/<name>", methods=["POST"])
def api_action(name):
    payload = request.get_json(silent=True) or {}
    conn = get_db()
    try:
        if name == "stock_move":
            pid = int(payload["product_id"])
            wid = int(payload["warehouse_id"])
            qty = int(payload["qty"])
            typ = payload.get("type", "手动调整")
            if qty == 0:
                return jsonify({"error": "数量不能为 0"}), 400
            inv = ensure_inventory(conn, pid, wid)
            conn.execute("UPDATE inventory SET available=MAX(0,available+?), updated_at=? WHERE id=?", (qty, now(), inv["id"]))
            log_stock(conn, pid, wid, qty, typ, payload.get("note", ""))
            conn.commit()
            return jsonify({"ok": True})
        elif name == "stock_transfer":
            src = int(payload["from_warehouse_id"])
            dst = int(payload["to_warehouse_id"])
            if src == dst:
                return jsonify({"error": "调出与调入仓库不能相同"}), 400
            pid = int(payload["product_id"])
            qty = int(payload["qty"])
            s = ensure_inventory(conn, pid, src)
            if s["available"] < qty:
                return jsonify({"error": "调出仓库存不足"}), 400
            d = ensure_inventory(conn, pid, dst)
            conn.execute("UPDATE inventory SET available=available-?, updated_at=? WHERE id=?", (qty, now(), s["id"]))
            conn.execute("UPDATE inventory SET available=available+?, updated_at=? WHERE id=?", (qty, now(), d["id"]))
            log_stock(conn, pid, src, -qty, "调拨出库", payload.get("note", ""))
            log_stock(conn, pid, dst, qty, "调拨入库", payload.get("note", ""))
            conn.commit()
            return jsonify({"ok": True})
        elif name == "ship_order":
            oid = int(payload["order_id"])
            order = conn.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
            if not order:
                return jsonify({"error": "订单不存在"}), 404
            tracking = payload.get("tracking_no") or f"TRK{datetime.datetime.now().strftime('%y%m%d%H%M%S')}"
            carrier = payload.get("carrier") or "DHL Express"
            fee = payload.get("shipping_fee", order["shipping_fee"])
            conn.execute("UPDATE orders SET status='已发货', tracking_no=?, carrier=?, shipping_fee=?, shipped_at=? WHERE id=?",
                         (tracking, carrier, fee, now(), oid))
            conn.execute("INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,created_at) VALUES(?,?,?,?,'运输中',?,?)",
                         (oid, tracking, carrier, fee, now(), now()))
            conn.commit()
            return jsonify({"ok": True, "tracking_no": tracking})
        elif name == "reset_demo":
            conn.executescript("DELETE FROM sync_logs; DELETE FROM stock_logs; DELETE FROM shipments; DELETE FROM expenses; DELETE FROM purchases; DELETE FROM orders; DELETE FROM inventory; DELETE FROM suppliers; DELETE FROM warehouses; DELETE FROM products; DELETE FROM settings;")
            seed_demo(conn)
            return jsonify({"ok": True, "data": load_all(conn)})
        elif name == "backup":
            return jsonify({"data": load_all(conn), "exported_at": now()})
        elif name == "restore":
            data = payload.get("data") or {}
            if not isinstance(data, dict) or "products" not in data:
                return jsonify({"error": "备份文件格式不正确"}), 400
            for table in reversed(list(TABLES.keys())):
                conn.execute(f"DELETE FROM {table}")
            conn.execute("DELETE FROM sqlite_sequence")
            for table in TABLES:
                cols = TABLES[table]
                items = data.get(table) or []
                for item in items:
                    fields = {k: v for k, v in item.items() if k in cols and k != "id"}
                    if fields:
                        conn.execute(f"INSERT INTO {table}({','.join(fields)}) VALUES({','.join('?' for _ in fields)})", list(fields.values()))
            conn.commit()
            return jsonify({"ok": True, "data": load_all(conn)})
        else:
            return jsonify({"error": "未知操作"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


def get_amazon_config(conn):
    row = conn.execute("SELECT * FROM amazon_config WHERE key='default'").fetchone()
    if not row:
        conn.execute("INSERT INTO amazon_config(key, mode, region, endpoint, marketplace_id, updated_at) VALUES('default','mock','us-east-1','NA','ATVPDKIKX0DER',?)", (now(),))
        conn.commit()
        row = conn.execute("SELECT * FROM amazon_config WHERE key='default'").fetchone()
    return dict(row)


def public_amazon_config(row):
    out = dict(row)
    for k in SECRET_FIELDS:
        out[k] = mask_secret(out.get(k))
    out["has_credentials"] = all(bool(row.get(k)) for k in ("client_id", "client_secret", "refresh_token"))
    return out


def add_sync_log(conn, action, mode, total, imported, skipped, message, platform="Amazon"):
    conn.execute("INSERT INTO sync_logs(platform,action,mode,total,imported,skipped,message,created_at) VALUES(?,?,?,?,?,?,?,?)",
                 (platform, action, mode, total, imported, skipped, message, now()))
    conn.commit()


def amazon_warehouse_id(conn, marketplace_id):
    code = amazon.MARKETPLACES.get(marketplace_id, ("美国", "US-WEST"))[1]
    w = conn.execute("SELECT id FROM warehouses WHERE code=?", (code,)).fetchone()
    if w:
        return w["id"]
    w = conn.execute("SELECT id FROM warehouses ORDER BY id LIMIT 1").fetchone()
    return w["id"] if w else None


def sync_amazon_orders(conn, conf):
    mode = conf.get("mode") or "mock"
    try:
        if mode == "real":
            orders = amazon.AmazonSPAPI(conf).fetch_orders_with_items(max_results=20)
        else:
            skus = [r["sku"] for r in conn.execute("SELECT sku FROM products").fetchall()]
            orders = amazon.mock_orders(skus, count=5, marketplace_id=conf.get("marketplace_id") or "ATVPDKIKX0DER")
    except Exception as e:
        raise Exception(f"拉取 Amazon 订单失败：{e}")
    imported = skipped = 0
    commission = (load_all(conn)["config"].get("commission") or {}).get("Amazon", 0.15)
    status_map = {"Pending": "待发货", "Unshipped": "待发货", "PartiallyShipped": "待发货",
                  "Shipped": "已发货", "Complete": "已完成", "Cancelled": "已取消"}
    for o in orders:
        items = o.get("items") or []
        if not items:
            skipped += 1
            continue
        for it in items:
            sku = (it.get("sku") or "").strip()
            p = conn.execute("SELECT * FROM products WHERE sku=?", (sku,)).fetchone()
            if not p:
                skipped += 1
                continue
            order_no = "AMZ-" + o["order_id"] + (f"-{sku}" if len(items) > 1 else "")
            if conn.execute("SELECT id FROM orders WHERE order_no=?", (order_no,)).fetchone():
                skipped += 1
                continue
            wid = amazon_warehouse_id(conn, o.get("marketplace_id"))
            if not wid:
                skipped += 1
                continue
            status = status_map.get(o.get("status"), "待发货")
            qty = max(1, int(it.get("qty") or 1))
            currency = it.get("currency") or o.get("currency") or "USD"
            price = float(it.get("price") or p["price"] or 0)
            created_at = str(o.get("purchase_date") or "").replace("T", " ")[:19] or now()
            shipped_at = now() if status in ("已发货", "已完成") else ""
            conn.execute(
                """INSERT INTO orders(order_no,platform,buyer,country,product_id,warehouse_id,qty,unit_price,currency,
                   shipping_fee,commission_rate,status,tracking_no,carrier,note,created_at,shipped_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (order_no, "Amazon", o.get("buyer") or "Amazon Buyer", o.get("country") or "美国",
                 p["id"], wid, qty, price, currency, 5.99, commission, status, "", "", "Amazon SP-API 同步", created_at, shipped_at),
            )
            oid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            inv = ensure_inventory(conn, p["id"], wid)
            conn.execute("UPDATE inventory SET available=MAX(0,available-?), updated_at=? WHERE id=?", (qty, now(), inv["id"]))
            log_stock(conn, p["id"], wid, -qty, "Amazon订单同步", order_no)
            if status in ("已发货", "已完成"):
                conn.execute(
                    "INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,created_at) VALUES(?,?,?,?,?,?,?)",
                    (oid, "", "Amazon FBA", 5.99, "已签收" if status == "已完成" else "运输中", shipped_at, now()),
                )
            imported += 1
    conn.execute("UPDATE amazon_config SET last_sync_at=? WHERE key='default'", (now(),))
    msg = f"{'模拟模式' if mode == 'mock' else 'SP-API 实时'}订单同步：新增 {imported} 笔，跳过 {skipped} 笔（重复或 SKU 未匹配）"
    add_sync_log(conn, "同步订单", mode, len(orders), imported, skipped, msg)
    return {"ok": True, "mode": mode, "fetched": len(orders), "imported": imported, "skipped": skipped, "message": msg}


def sync_amazon_inventory(conn, conf):
    mode = conf.get("mode") or "mock"
    skus = [r["sku"] for r in conn.execute("SELECT sku FROM products").fetchall()]
    try:
        items = amazon.AmazonSPAPI(conf).get_fba_inventory() if mode == "real" else amazon.mock_inventory(skus)
    except Exception as e:
        raise Exception(f"拉取 Amazon FBA 库存失败：{e}")
    wid = amazon_warehouse_id(conn, conf.get("marketplace_id") or "ATVPDKIKX0DER")
    updated = not_found = 0
    for it in items:
        sku = (it.get("sku") or "").strip()
        p = conn.execute("SELECT id FROM products WHERE sku=?", (sku,)).fetchone()
        if not p or not wid:
            not_found += 1
            continue
        sellable = max(0, int(it.get("sellableQuantity") or 0))
        inbound = max(0, int(it.get("inboundQuantity") or 0))
        inv = ensure_inventory(conn, p["id"], wid)
        diff = sellable - int(inv["available"] or 0)
        conn.execute("UPDATE inventory SET available=?, inbound=?, updated_at=? WHERE id=?", (sellable, inbound, now(), inv["id"]))
        if diff:
            log_stock(conn, p["id"], wid, diff, "Amazon库存同步", "FBA 可售库存校准")
        updated += 1
    msg = f"{'模拟模式' if mode == 'mock' else 'SP-API 实时'}FBA 库存同步：更新 {updated} 个 SKU，未匹配 {not_found} 个"
    add_sync_log(conn, "同步FBA库存", mode, len(items), updated, not_found, msg)
    return {"ok": True, "mode": mode, "updated": updated, "unmatched": not_found, "message": msg}


@app.route("/api/amazon/config", methods=["GET", "POST"])
def api_amazon_config():
    conn = get_db()
    try:
        conf = get_amazon_config(conn)
        if request.method == "GET":
            return jsonify(public_amazon_config(conf))
        payload = request.get_json(silent=True) or {}
        fields = {}
        if payload.get("clear_credentials"):
            fields = {k: "" for k in SECRET_FIELDS}
        else:
            for k in SECRET_FIELDS + ("seller_id",):
                if k in payload and payload[k] is not None:
                    v = str(payload[k]).strip()
                    if v and "••••" not in v:
                        fields[k] = v
        for k in ("mode", "region", "endpoint", "marketplace_id"):
            if k in payload and payload[k]:
                v = str(payload[k]).strip()
                if k == "mode" and v not in ("mock", "real"):
                    continue
                if k == "endpoint" and v.upper() not in amazon.ENDPOINTS:
                    continue
                fields[k] = v.upper() if k == "endpoint" else v
        if fields.get("endpoint") and "region" not in fields:
            fields["region"] = amazon.REGIONS.get(fields["endpoint"], conf["region"])
        fields["updated_at"] = now()
        conn.execute(f"UPDATE amazon_config SET {','.join(f'{k}=?' for k in fields)} WHERE key='default'", list(fields.values()))
        conn.commit()
        return jsonify(public_amazon_config(get_amazon_config(conn)))
    finally:
        conn.close()


@app.route("/api/amazon/test", methods=["POST"])
def api_amazon_test():
    conn = get_db()
    try:
        conf = get_amazon_config(conn)
        mode = (request.get_json(silent=True) or {}).get("mode") or conf["mode"]
        if mode == "mock":
            return jsonify({"ok": True, "mode": "mock", "message": "模拟模式已就绪，可直接同步演示订单与 FBA 库存"})
        try:
            return jsonify(amazon.AmazonSPAPI(conf).test_connection())
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/amazon/sync", methods=["POST"])
def api_amazon_sync():
    conn = get_db()
    try:
        conf = get_amazon_config(conn)
        return jsonify(sync_amazon_orders(conn, conf))
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/amazon/sync_inventory", methods=["POST"])
def api_amazon_sync_inventory():
    conn = get_db()
    try:
        conf = get_amazon_config(conn)
        return jsonify(sync_amazon_inventory(conn, conf))
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/amazon/logs", methods=["GET"])
def api_amazon_logs():
    conn = get_db()
    try:
        return jsonify(rows_to_dicts(conn.execute("SELECT * FROM sync_logs ORDER BY id DESC LIMIT 30").fetchall()))
    finally:
        conn.close()


# ---------- Mercado Libre (美客多) 平台接入 ----------
def get_ml_config(conn):
    row = conn.execute("SELECT * FROM mercadolibre_config WHERE key='default'").fetchone()
    if not row:
        conn.execute("INSERT INTO mercadolibre_config(key, mode, site_id, updated_at) VALUES('default','mock','MLM',?)", (now(),))
        conn.commit()
        row = conn.execute("SELECT * FROM mercadolibre_config WHERE key='default'").fetchone()
    return dict(row)


def public_ml_config(row):
    out = dict(row)
    for k in ML_SECRET_FIELDS:
        out[k] = mask_secret(out.get(k))
    out["has_credentials"] = all(bool(row.get(k)) for k in ("client_id", "client_secret", "refresh_token"))
    return out


def save_ml_tokens(conn, api):
    """美客多刷新令牌会轮换 refresh_token，必须持久化回写"""
    if not api or not api.new_tokens:
        return
    t = api.new_tokens
    fields = {"access_token": t.get("access_token", ""), "refresh_token": t.get("refresh_token", ""), "updated_at": now()}
    if t.get("user_id"):
        fields["seller_id"] = str(t["user_id"])
    conn.execute(f"UPDATE mercadolibre_config SET {','.join(f'{k}=?' for k in fields)} WHERE key='default'", list(fields.values()))
    conn.commit()


def ml_default_redirect():
    return request.host_url.rstrip("/") + "/api/mercadolibre/callback"


def ml_warehouse_id(conn, site_id):
    country, _, code, _, _ = mercadolibre.SITES.get(site_id, mercadolibre.SITES["MLM"])
    w = conn.execute("SELECT id FROM warehouses WHERE code=?", (code,)).fetchone()
    if w:
        return w["id"]
    cur = conn.execute("INSERT INTO warehouses(name,code,type,country,created_at) VALUES(?,?,?,?,?)",
                       (f"美客多 {country} 仓", code, "海外仓", country, now()))
    wid = cur.lastrowid
    # 新站点开仓默认备货，保证同步订单时库存扣减真实生效
    for p in conn.execute("SELECT id FROM products").fetchall():
        conn.execute(
            "INSERT OR IGNORE INTO inventory(product_id,warehouse_id,available,inbound,safety,updated_at) VALUES(?,?,80,0,20,?)",
            (p["id"], wid, now()),
        )
    conn.commit()
    return wid


def sync_mercadolibre_orders(conn, conf):
    mode = conf.get("mode") or "mock"
    site_id = conf.get("site_id") or "MLM"
    api = mercadolibre.MercadoLibreAPI(conf)
    try:
        if mode == "real":
            orders = api.fetch_orders_with_items(limit=20)
            save_ml_tokens(conn, api)
        else:
            skus = [r["sku"] for r in conn.execute("SELECT sku FROM products").fetchall()]
            orders = mercadolibre.mock_orders(skus, count=5, site_id=site_id)
    except Exception as e:
        save_ml_tokens(conn, api)
        raise Exception(f"拉取美客多订单失败：{e}")
    imported = skipped = 0
    commission = (load_all(conn)["config"].get("commission") or {}).get("Mercado Libre", 0.16)
    wid = ml_warehouse_id(conn, site_id)
    for o in orders:
        items = o.get("items") or []
        if not items:
            skipped += 1
            continue
        for it in items:
            sku = (it.get("sku") or "").strip()
            p = conn.execute("SELECT * FROM products WHERE sku=?", (sku,)).fetchone()
            if not p or not wid:
                skipped += 1
                continue
            order_no = "ML-" + o["order_id"] + (f"-{sku}" if len(items) > 1 else "")
            if conn.execute("SELECT id FROM orders WHERE order_no=?", (order_no,)).fetchone():
                skipped += 1
                continue
            status = mercadolibre.STATUS_MAP.get(o.get("status"), "待发货")
            qty = max(1, int(it.get("qty") or 1))
            currency = it.get("currency") or o.get("currency") or mercadolibre.SITES.get(site_id, mercadolibre.SITES["MLM"])[1]
            price = float(it.get("price") or p["price"] or 0)
            rate = float(it.get("commission_rate") or commission)
            created_at = str(o.get("purchase_date") or "").replace("T", " ")[:19] or now()
            shipped_at = now() if status in ("已发货", "已完成") else ""
            conn.execute(
                """INSERT INTO orders(order_no,platform,buyer,country,product_id,warehouse_id,qty,unit_price,currency,
                   shipping_fee,commission_rate,status,tracking_no,carrier,note,created_at,shipped_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (order_no, "Mercado Libre", o.get("buyer") or "Mercado Libre Buyer", o.get("country") or mercadolibre.SITES.get(site_id, mercadolibre.SITES["MLM"])[0],
                 p["id"], wid, qty, price, currency, 0, rate, status, "", "", "美客多 API 同步", created_at, shipped_at),
            )
            oid = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            inv = ensure_inventory(conn, p["id"], wid)
            conn.execute("UPDATE inventory SET available=MAX(0,available-?), updated_at=? WHERE id=?", (qty, now(), inv["id"]))
            log_stock(conn, p["id"], wid, -qty, "美客多订单同步", order_no)
            if status in ("已发货", "已完成"):
                conn.execute(
                    "INSERT INTO shipments(order_id,tracking_no,carrier,shipping_fee,status,shipped_at,created_at) VALUES(?,?,?,?,?,?,?)",
                    (oid, "", "Mercado Envíos", 0, "已签收" if status == "已完成" else "运输中", shipped_at, now()),
                )
            imported += 1
    conn.execute("UPDATE mercadolibre_config SET last_sync_at=? WHERE key='default'", (now(),))
    msg = f"{'模拟模式' if mode == 'mock' else 'OAuth 实时'}订单同步：新增 {imported} 笔，跳过 {skipped} 笔（重复或 SKU 未匹配）"
    add_sync_log(conn, "同步订单", mode, len(orders), imported, skipped, msg, "Mercado Libre")
    conn.commit()
    return {"ok": True, "mode": mode, "fetched": len(orders), "imported": imported, "skipped": skipped, "message": msg}


def sync_mercadolibre_inventory(conn, conf):
    mode = conf.get("mode") or "mock"
    site_id = conf.get("site_id") or "MLM"
    api = mercadolibre.MercadoLibreAPI(conf)
    skus = [r["sku"] for r in conn.execute("SELECT sku FROM products").fetchall()]
    try:
        items = api.fetch_inventory() if mode == "real" else mercadolibre.mock_inventory(skus)
        save_ml_tokens(conn, api)
    except Exception as e:
        save_ml_tokens(conn, api)
        raise Exception(f"拉取美客多库存失败：{e}")
    wid = ml_warehouse_id(conn, site_id)
    updated = not_found = 0
    for it in items:
        sku = (it.get("sku") or "").strip()
        p = conn.execute("SELECT id FROM products WHERE sku=?", (sku,)).fetchone()
        if not p or not wid:
            not_found += 1
            continue
        qty = max(0, int(it.get("available_quantity") or 0))
        inv = ensure_inventory(conn, p["id"], wid)
        diff = qty - int(inv["available"] or 0)
        conn.execute("UPDATE inventory SET available=?, updated_at=? WHERE id=?", (qty, now(), inv["id"]))
        if diff:
            log_stock(conn, p["id"], wid, diff, "美客多库存同步", "在售商品可售量校准")
        updated += 1
    msg = f"{'模拟模式' if mode == 'mock' else 'OAuth 实时'}库存同步：更新 {updated} 个 SKU，未匹配 {not_found} 个"
    add_sync_log(conn, "同步库存", mode, len(items), updated, not_found, msg, "Mercado Libre")
    conn.commit()
    return {"ok": True, "mode": mode, "updated": updated, "unmatched": not_found, "message": msg}


@app.route("/api/mercadolibre/config", methods=["GET", "POST"])
def api_ml_config():
    conn = get_db()
    try:
        conf = get_ml_config(conn)
        if request.method == "GET":
            return jsonify(public_ml_config(conf))
        payload = request.get_json(silent=True) or {}
        fields = {}
        if payload.get("clear_credentials"):
            fields = {k: "" for k in ML_SECRET_FIELDS}
            fields["seller_id"] = ""
        else:
            for k in ML_SECRET_FIELDS + ("seller_id", "redirect_uri", "site_id"):
                if k in payload and payload[k] is not None:
                    v = str(payload[k]).strip()
                    if v and "••••" not in v:
                        fields[k] = v
            if fields.get("site_id"):
                fields["site_id"] = fields["site_id"].upper()
                if fields["site_id"] not in mercadolibre.SITES:
                    fields["site_id"] = conf["site_id"]
        if payload.get("mode") in ("mock", "real"):
            fields["mode"] = payload["mode"]
        fields["updated_at"] = now()
        conn.execute(f"UPDATE mercadolibre_config SET {','.join(f'{k}=?' for k in fields)} WHERE key='default'", list(fields.values()))
        conn.commit()
        return jsonify(public_ml_config(get_ml_config(conn)))
    finally:
        conn.close()


@app.route("/api/mercadolibre/auth_url", methods=["POST"])
def api_ml_auth_url():
    conn = get_db()
    try:
        conf = get_ml_config(conn)
        payload = request.get_json(silent=True) or {}
        uri = (payload.get("redirect_uri") or conf.get("redirect_uri") or ml_default_redirect()).strip()
        api = mercadolibre.MercadoLibreAPI(dict(conf, redirect_uri=uri))
        return jsonify({"ok": True, "url": api.authorization_url(uri), "redirect_uri": uri})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/mercadolibre/callback", methods=["GET"])
def api_ml_callback():
    code = request.args.get("code", "")
    if not code:
        return "<h3>授权失败：未收到 code</h3>", 400
    conn = get_db()
    try:
        conf = get_ml_config(conn)
        uri = conf.get("redirect_uri") or ml_default_redirect()
        api = mercadolibre.MercadoLibreAPI(dict(conf, redirect_uri=uri))
        tokens = api.exchange_code(code, uri)
        conn.execute(
            "UPDATE mercadolibre_config SET access_token=?, refresh_token=?, seller_id=?, mode='real', updated_at=? WHERE key='default'",
            (tokens.get("access_token", ""), tokens.get("refresh_token", ""), str(tokens.get("user_id") or ""), now()),
        )
        conn.commit()
        return """<!doctype html><html lang="zh"><meta charset="utf-8"><title>美客多授权成功</title>
          <body style="font-family:system-ui;padding:40px;max-width:520px;margin:auto;text-align:center">
          <h2 style="color:#16a34a">美客多授权成功</h2>
          <p>令牌已保存到 ERP 服务端，可返回系统设置点击「测试连接」或「同步美客多订单」。</p>
          <p style="color:#64748b;font-size:13px">可以关闭此页面。</p></body></html>"""
    except Exception as e:
        return f"<h3>授权失败</h3><p>{str(e)[:300]}</p>", 400
    finally:
        conn.close()


@app.route("/api/mercadolibre/test", methods=["POST"])
def api_ml_test():
    conn = get_db()
    try:
        conf = get_ml_config(conn)
        mode = (request.get_json(silent=True) or {}).get("mode") or conf["mode"]
        if mode == "mock":
            return jsonify({"ok": True, "mode": "mock", "message": "模拟模式已就绪，可直接同步演示订单与库存"})
        api = mercadolibre.MercadoLibreAPI(conf)
        try:
            res = api.test_connection()
            save_ml_tokens(conn, api)
            if res.get("seller_id") and not conf.get("seller_id"):
                conn.execute("UPDATE mercadolibre_config SET seller_id=? WHERE key='default'", (res["seller_id"],))
                conn.commit()
            return jsonify(res)
        except Exception as e:
            save_ml_tokens(conn, api)
            return jsonify({"ok": False, "error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/mercadolibre/sync", methods=["POST"])
def api_ml_sync():
    conn = get_db()
    try:
        return jsonify(sync_mercadolibre_orders(conn, get_ml_config(conn)))
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/mercadolibre/sync_inventory", methods=["POST"])
def api_ml_sync_inventory():
    conn = get_db()
    try:
        return jsonify(sync_mercadolibre_inventory(conn, get_ml_config(conn)))
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/mercadolibre/logs", methods=["GET"])
def api_ml_logs():
    conn = get_db()
    try:
        return jsonify(rows_to_dicts(conn.execute(
            "SELECT * FROM sync_logs WHERE platform='Mercado Libre' ORDER BY id DESC LIMIT 30").fetchall()))
    finally:
        conn.close()


# ---------- AI Agent 运营中心 ----------
def get_agent_config(conn):
    row = conn.execute("SELECT * FROM agent_config WHERE key='default'").fetchone()
    if not row:
        conn.execute("INSERT INTO agent_config(key, mode, updated_at) VALUES('default','auto',?)", (now(),))
        conn.commit()
        row = conn.execute("SELECT * FROM agent_config WHERE key='default'").fetchone()
    return dict(row)


def public_agent_config(row):
    out = dict(row)
    for k in AGENT_SECRET_FIELDS:
        out[k] = mask_secret(out.get(k))
    out["llm_ready"] = all(bool(row.get(k)) for k in ("base_url", "api_key", "model"))
    return out


def agent_handlers():
    return {
        "Amazon": lambda conn: sync_amazon_orders(conn, get_amazon_config(conn)),
        "Mercado Libre": lambda conn: sync_mercadolibre_orders(conn, get_ml_config(conn)),
    }


@app.route("/api/agent/config", methods=["GET", "POST"])
def api_agent_config():
    conn = get_db()
    try:
        conf = get_agent_config(conn)
        if request.method == "GET":
            return jsonify(public_agent_config(conf))
        payload = request.get_json(silent=True) or {}
        fields = {}
        if payload.get("clear_credentials"):
            fields = {k: "" for k in AGENT_SECRET_FIELDS}
        else:
            for k in AGENT_SECRET_FIELDS + ("base_url", "model"):
                if k in payload and payload[k] is not None:
                    v = str(payload[k]).strip()
                    if v and "••••" not in v:
                        fields[k] = v
        if payload.get("mode") in ("auto", "local"):
            fields["mode"] = payload["mode"]
        fields["updated_at"] = now()
        conn.execute(f"UPDATE agent_config SET {','.join(f'{k}=?' for k in fields)} WHERE key='default'", list(fields.values()))
        conn.commit()
        return jsonify(public_agent_config(get_agent_config(conn)))
    finally:
        conn.close()


@app.route("/api/agent/test", methods=["POST"])
def api_agent_test():
    conn = get_db()
    try:
        conf = get_agent_config(conn)
        payload = request.get_json(silent=True) or {}
        test_conf = dict(conf)
        for k in AGENT_SECRET_FIELDS + ("base_url", "model"):
            if payload.get(k) and "••••" not in str(payload[k]):
                test_conf[k] = str(payload[k]).strip()
        try:
            return jsonify(agent.test_llm(test_conf))
        except Exception as e:
            return jsonify({"ok": False, "error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/agent/briefing", methods=["GET", "POST"])
def api_agent_briefing():
    conn = get_db()
    try:
        return jsonify(agent.briefing(conn))
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/agent/chat", methods=["POST"])
def api_agent_chat():
    conn = get_db()
    try:
        question = str((request.get_json(silent=True) or {}).get("question") or "").strip()
        if not question:
            return jsonify({"error": "请输入问题"}), 400
        conf = get_agent_config(conn)
        m = agent.build_metrics(conn)
        use_llm = conf.get("mode") == "auto" and conf.get("base_url") and conf.get("api_key") and conf.get("model")
        llm_ok = False
        if use_llm:
            try:
                answer_text = agent.llm_chat(question, m, conf)
                llm_ok = True
            except Exception:
                answer_text = agent.answer(question, m, dict(conf, api_key=""), conn)
        else:
            answer_text = agent.answer(question, m, conf, conn)
        engine = "llm" if llm_ok else "local"
        conn.execute("INSERT INTO agent_messages(role,question,answer,engine,created_at) VALUES('qa',?,?,?,?)",
                     (question, answer_text, engine, now()))
        conn.commit()
        return jsonify({"ok": True, "question": question, "answer": answer_text, "engine": engine})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/agent/action", methods=["POST"])
def api_agent_action():
    conn = get_db()
    try:
        payload = request.get_json(silent=True) or {}
        action_type = str(payload.get("action_type") or "")
        if not action_type:
            return jsonify({"error": "缺少动作类型"}), 400
        result = agent.execute_action(conn, action_type, payload.get("payload") or {}, agent_handlers())
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
    finally:
        conn.close()


@app.route("/api/agent/history", methods=["GET"])
def api_agent_history():
    conn = get_db()
    try:
        return jsonify({
            "messages": rows_to_dicts(conn.execute("SELECT * FROM agent_messages ORDER BY id DESC LIMIT 30").fetchall()),
            "actions": rows_to_dicts(conn.execute("SELECT * FROM agent_actions ORDER BY id DESC LIMIT 20").fetchall()),
        })
    finally:
        conn.close()


def bootstrap():
    conn = get_db()
    try:
        init_schema(conn)
        seed_demo(conn)
        ensure_settings_migration(conn)
    finally:
        conn.close()


bootstrap()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
