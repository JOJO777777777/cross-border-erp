#!/usr/bin/env python3
"""Mercado Libre (美客多) Official API 客户端与模拟数据源"""
import hashlib
import random
import datetime
from urllib.parse import urlencode, quote
import requests

API_BASE = "https://api.mercadolibre.com"

# site_id -> (国家/地区, 币种, 仓库代码, 授权域名, 人民币近似汇率(仅用于模拟订单换算))
SITES = {
    "MLM": ("墨西哥", "MXN", "MX-WEST", "https://auth.mercadolibre.com.mx", 1.28),
    "MLB": ("巴西", "BRL", "BR-SOUTH", "https://auth.mercadolibre.com.br", 1.30),
    "MLA": ("阿根廷", "ARS", "AR-WEST", "https://auth.mercadolibre.com.ar", 0.0072),
    "MLC": ("智利", "CLP", "CL-WEST", "https://auth.mercadolibre.cl", 0.0075),
    "MCO": ("哥伦比亚", "COP", "CO-WEST", "https://auth.mercadolibre.com.co", 0.0018),
    "MPE": ("秘鲁", "PEN", "PE-WEST", "https://auth.mercadolibre.com.pe", 1.98),
    "MLU": ("乌拉圭", "UYU", "UY-WEST", "https://auth.mercadolibre.com.uy", 0.18),
    "MEC": ("厄瓜多尔", "USD", "EC-WEST", "https://auth.mercadolibre.com.ec", 7.24),
}

STATUS_MAP = {
    "payment_required": "待发货",
    "paid": "待发货",
    "partially_paid": "待发货",
    "shipped": "已发货",
    "delivered": "已完成",
    "cancelled": "已取消",
    "refunded": "退款",
}


class MercadoLibreError(Exception):
    pass


class MercadoLibreAPI:
    """OAuth 2.0 + Orders API v1 + Items API 最小可用客户端"""

    def __init__(self, config):
        self.client_id = (config.get("client_id") or "").strip()
        self.client_secret = (config.get("client_secret") or "").strip()
        self.access_token = (config.get("access_token") or "").strip()
        self.refresh_token = (config.get("refresh_token") or "").strip()
        self.site_id = (config.get("site_id") or "MLM").strip().upper()
        self.seller_id = (config.get("seller_id") or "").strip()
        self.redirect_uri = (config.get("redirect_uri") or "").strip()
        self.new_tokens = None

    def site_info(self):
        return SITES.get(self.site_id, SITES["MLM"])

    def check_config(self):
        missing = [k for k, v in {
            "client_id": self.client_id, "client_secret": self.client_secret,
            "refresh_token": self.refresh_token,
        }.items() if not v]
        if missing:
            raise MercadoLibreError("缺少必要凭证：" + "、".join(missing))
        if self.site_id not in SITES:
            raise MercadoLibreError("站点代码无效，请选择 MLM / MLB / MLA / MLC 等")

    def authorization_url(self, redirect_uri=None, state="erp"):
        """生成 OAuth 授权链接，用户在浏览器登录美客多并授权后回调 code"""
        if not self.client_id:
            raise MercadoLibreError("请先填写 APP ID (client_id)")
        uri = redirect_uri or self.redirect_uri
        if not uri:
            raise MercadoLibreError("请先填写与美客多应用一致的 Redirect URI")
        auth_host = self.site_info()[3]
        qs = urlencode({
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": uri,
            "state": state,
        })
        return f"{auth_host}/authorization?{qs}"

    def _token_request(self, data):
        resp = requests.post(API_BASE + "/oauth/token", data=data, timeout=20)
        if resp.status_code != 200:
            raise MercadoLibreError(f"OAuth 获取令牌失败 ({resp.status_code})：{resp.text[:220]}")
        out = resp.json()
        if not out.get("access_token"):
            raise MercadoLibreError("OAuth 未返回 access_token")
        return out

    def exchange_code(self, code, redirect_uri=None):
        """Authorization Code 换取 access_token / refresh_token / user_id"""
        self.check_config()
        return self._token_request({
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "redirect_uri": redirect_uri or self.redirect_uri,
        })

    def refresh_access_token(self):
        """刷新令牌；美客多每次刷新都会返回新的 refresh_token，需持久化保存"""
        self.check_config()
        out = self._token_request({
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": self.refresh_token,
        })
        self.new_tokens = {
            "access_token": out["access_token"],
            "refresh_token": out.get("refresh_token") or self.refresh_token,
            "user_id": out.get("user_id", ""),
        }
        return dict(self.new_tokens, expires_in=out.get("expires_in", 21600))

    def _valid_token(self):
        """已有 access_token 时优先复用，避免每次刷新导致 refresh_token 轮换"""
        if self.access_token and "••••" not in self.access_token:
            return self.access_token
        return None

    def call(self, method, path, params=None, body=None, token=None):
        self.check_config()
        tk = token or self._valid_token() or self.refresh_access_token()["access_token"]
        url = API_BASE + path
        if params:
            qs = urlencode({k: str(v) for k, v in params.items() if v is not None and v != ""})
            if qs:
                url += "?" + qs
        headers = {
            "Authorization": "Bearer " + tk,
            "Accept": "application/json",
            "User-Agent": "CrossBorderERP/1.0",
        }
        resp = requests.request(method, url, headers=headers, json=body, timeout=30)
        if resp.status_code == 401 and not token and self._valid_token():
            # 缓存的 access_token 已过期：刷新并重试一次
            tk = self.refresh_access_token()["access_token"]
            headers["Authorization"] = "Bearer " + tk
            resp = requests.request(method, url, headers=headers, json=body, timeout=30)
        if resp.status_code >= 400:
            raise MercadoLibreError(f"美客多 API 调用失败 ({resp.status_code}) {path}：{resp.text[:260]}")
        return resp.json() if resp.content else {}

    def get_user_info(self):
        return self.call("GET", "/users/me")

    def get_orders(self, seller_id=None, limit=25):
        """GET /orders/search?seller={seller_id}&sort=date_desc"""
        sid = seller_id or self.seller_id
        if not sid:
            me = self.get_user_info()
            sid = str(me.get("id") or "")
            if not sid:
                raise MercadoLibreError("无法确定卖家 ID，请在配置中填写 Seller ID")
        data = self.call("GET", "/orders/search", {
            "seller": sid,
            "sort": "date_desc",
            "limit": min(50, max(1, int(limit))),
        })
        return data.get("results", [])

    def get_order_detail(self, order_id):
        return self.call("GET", f"/orders/{quote(str(order_id), safe='')}")

    def get_items(self, seller_id=None, limit=50):
        sid = seller_id or self.seller_id
        if not sid:
            me = self.get_user_info()
            sid = str(me.get("id") or "")
        data = self.call("GET", f"/users/{quote(str(sid), safe='')}/items/search", {
            "limit": min(100, max(1, int(limit))),
        })
        return data.get("results", [])

    def get_item(self, item_id):
        return self.call("GET", f"/items/{quote(str(item_id), safe='')}")

    def fetch_orders_with_items(self, limit=20):
        """拉取订单并转换为 ERP 通用结构（含 sale_fee 折算佣金率）"""
        out = []
        for raw in self.get_orders(limit=limit):
            oid = raw.get("id")
            if not oid:
                continue
            try:
                detail = self.get_order_detail(oid)
                if isinstance(detail, dict) and detail.get("order_items"):
                    raw = detail
            except MercadoLibreError:
                pass
            items = []
            for it in raw.get("order_items") or []:
                item = it.get("item") or {}
                sku = item.get("seller_custom_field") or item.get("id") or ""
                unit_price = float(it.get("unit_price") or 0)
                qty = max(1, int(it.get("quantity") or 1))
                sale_fee = float(it.get("sale_fee") or 0)
                commission = round(sale_fee / (unit_price * qty), 4) if unit_price * qty > 0 else 0.16
                items.append({
                    "sku": str(sku).strip(),
                    "title": item.get("title", ""),
                    "qty": qty,
                    "price": unit_price,
                    "currency": it.get("currency_id") or raw.get("currency_id") or self.site_info()[1],
                    "commission_rate": min(0.5, max(0, commission)),
                })
            buyer = raw.get("buyer") or {}
            if not items and (raw.get("config") or {}).get("items"):
                # Global Selling 聚合订单中订单项在子订单里，跳过由子订单自行同步
                continue
            out.append({
                "order_id": str(oid),
                "status": raw.get("status", "paid"),
                "purchase_date": raw.get("date_created", ""),
                "buyer": str(buyer.get("id") or buyer.get("nickname") or "Mercado Libre Buyer"),
                "country": self.site_info()[0],
                "currency": raw.get("currency_id") or self.site_info()[1],
                "order_total": float(raw.get("total_amount") or 0),
                "site_id": self.site_id,
                "items": items,
            })
        return out

    def fetch_inventory(self, limit=50):
        """通过卖家商品列表 + 商品详情读取 available_quantity"""
        sku_map = {}
        item_ids = self.get_items(limit=limit)
        for iid in item_ids[:limit]:
            try:
                it = self.get_item(iid)
                sku = (it.get("seller_custom_field") or str(iid)).strip()
                sku_map[sku] = {
                    "sku": sku,
                    "item_id": str(iid),
                    "title": it.get("title", ""),
                    "available_quantity": max(0, int(it.get("available_quantity") or 0)),
                }
            except MercadoLibreError:
                continue
        return list(sku_map.values())

    def test_connection(self):
        self.check_config()
        me = self.get_user_info()
        sid = str(me.get("id") or self.seller_id)
        orders = self.get_orders(seller_id=sid, limit=5)
        return {
            "ok": True,
            "mode": "real",
            "message": f"连接成功：卖家 ID {sid}，最近可获取 {len(orders)} 笔订单",
            "seller_id": sid,
            "sample": len(orders),
        }


# ---------- 免凭证模拟数据（用于演示接入流程） ----------
def mock_orders(skus, count=5, site_id="MLM"):
    """生成 ERP 通用结构的模拟订单；同一 5 分钟窗口内订单号稳定，便于验证去重"""
    if not skus:
        return []
    bucket = int(datetime.datetime.utcnow().timestamp() // 300)
    seed = int(hashlib.md5(f"{bucket}|{site_id}|{','.join(skus)}".encode("utf-8")).hexdigest()[:8], 16)
    random.seed(seed)
    country, currency, _, _, cny_rate = SITES.get(site_id, SITES["MLM"])
    statuses = ["paid", "paid", "payment_required", "shipped", "delivered"]
    now = datetime.datetime.utcnow()
    out = []
    for i in range(count):
        d = now - datetime.timedelta(minutes=random.randint(5, 60 * 12))
        sku = random.choice(skus)
        qty = random.choices([1, 2, 3], weights=[70, 22, 8])[0]
        usd_price = round(random.uniform(18, 65), 2)
        price = round(usd_price * 7.24 / cny_rate, 2 if currency != "CLP" else 0)
        oid = f"{site_id}-{d.strftime('%Y%m%d')}-{bucket % 100000:05d}-{i + 1}"
        out.append({
            "order_id": oid,
            "status": random.choice(statuses),
            "purchase_date": d.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "buyer": f"ML-{random.randint(10000000, 99999999)}",
            "country": country,
            "currency": currency,
            "order_total": round(price * qty, 2),
            "site_id": site_id,
            "items": [{"sku": sku, "qty": qty, "price": price, "currency": currency, "commission_rate": 0.16}],
        })
    return out


def mock_inventory(skus):
    return [{
        "sku": sku,
        "available_quantity": random.randint(20, 180),
        "item_id": "MLITEM" + str(random.randint(100000000, 999999999)),
    } for sku in skus]
