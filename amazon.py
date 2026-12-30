#!/usr/bin/env python3
"""Amazon Selling Partner API (SP-API) 客户端与模拟数据源"""
import os
import json
import random
import hashlib
import hmac
import datetime
from urllib.parse import urlparse, urlencode, quote
import requests

ENDPOINTS = {"NA": "https://sellingpartnerapi-na.amazon.com", "EU": "https://sellingpartnerapi-eu.amazon.com", "FE": "https://sellingpartnerapi-fe.amazon.com"}
REGIONS = {"NA": "us-east-1", "EU": "eu-west-1", "FE": "us-west-2"}
MARKETPLACES = {
    "ATVPDKIKX0DER": ("美国", "US-WEST"),
    "A1F83G8C2ARO7P": ("英国", "EU-DE"),
    "A1PA6795UKMFR9": ("德国", "EU-DE"),
    "AP6VNFYHPZ7TO": ("日本", "JP-OUT"),
    "A2EUQ1WTGCTBG2": ("加拿大", "US-WEST"),
    "A39IBJ37TRP1C6": ("澳大利亚", "JP-OUT"),
}


class AmazonAPIError(Exception):
    pass


class AmazonSPAPI:
    """最小可用 SP-API 客户端：LWA Refresh Token + AWS SigV4 签名"""

    def __init__(self, config):
        self.client_id = (config.get("client_id") or "").strip()
        self.client_secret = (config.get("client_secret") or "").strip()
        self.refresh_token = (config.get("refresh_token") or "").strip()
        self.aws_access_key = (config.get("aws_access_key") or "").strip()
        self.aws_secret_key = (config.get("aws_secret_key") or "").strip()
        self.endpoint_code = (config.get("endpoint") or "NA").upper()
        self.region = (config.get("region") or REGIONS.get(self.endpoint_code, "us-east-1")).strip()
        self.marketplace_id = (config.get("marketplace_id") or "ATVPDKIKX0DER").strip()
        self.endpoint = ENDPOINTS.get(self.endpoint_code, ENDPOINTS["NA"]).rstrip("/")
        self._access_token = None

    def has_aws_keys(self):
        """2023-10-02 之后注册的 SP-API 开发者无需 AWS IAM 签名；老账号可填以保留 SigV4"""
        return bool(self.aws_access_key and self.aws_secret_key)

    def check_config(self):
        missing = [k for k, v in {
            "client_id": self.client_id, "client_secret": self.client_secret,
            "refresh_token": self.refresh_token,
        }.items() if not v]
        if missing:
            raise AmazonAPIError("缺少必要凭证：" + "、".join(missing))
        if self.endpoint_code not in ENDPOINTS:
            raise AmazonAPIError("站点区域无效，请选择 NA / EU / FE")

    def get_access_token(self, force=False):
        """通过 Login with Amazon 刷新 access_token"""
        if self._access_token and not force:
            return self._access_token
        resp = requests.post("https://api.amazon.com/auth/o2/token", data={
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }, timeout=20)
        if resp.status_code != 200:
            raise AmazonAPIError(f"LWA 获取令牌失败 ({resp.status_code})：{resp.text[:220]}")
        data = resp.json()
        self._access_token = data.get("access_token")
        if not self._access_token:
            raise AmazonAPIError("LWA 未返回 access_token")
        return self._access_token

    @staticmethod
    def _sign(key, msg):
        return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()

    def _headers(self, method, path, canonical_query, body="", token=None):
        token = token or self.get_access_token()
        host = urlparse(self.endpoint).netloc
        amz_date = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        date_stamp = amz_date[:8]
        headers = {
            "x-amz-access-token": token,
            "x-amz-date": amz_date,
            "User-Agent": "CrossBorderERP/1.0 (Python)",
        }
        if body:
            headers["Content-Type"] = "application/json"
        if self.has_aws_keys():
            payload_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
            canonical_headers = f"host:{host}\nx-amz-access-token:{token}\nx-amz-date:{amz_date}\n"
            signed_headers = "host;x-amz-access-token;x-amz-date"
            canonical_request = "\n".join([method, path, canonical_query, canonical_headers, signed_headers, payload_hash])
            scope = f"{date_stamp}/{self.region}/execute-api/aws4_request"
            string_to_sign = "\n".join([
                "AWS4-HMAC-SHA256", amz_date, scope,
                hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
            ])
            k = self._sign(("AWS4" + self.aws_secret_key).encode("utf-8"), date_stamp)
            k = self._sign(k, self.region)
            k = self._sign(k, "execute-api")
            k = self._sign(k, "aws4_request")
            signature = hmac.new(k, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()
            headers["Authorization"] = f"AWS4-HMAC-SHA256 Credential={self.aws_access_key}/{scope}, SignedHeaders={signed_headers}, Signature={signature}"
        return headers

    def call(self, method, path, params=None, body=None, token=None):
        """调用 SP-API；token 可传入 RDT 用于受限操作"""
        self.check_config()
        params = {k: str(v) for k, v in (params or {}).items() if v is not None and v != ""}
        canonical_query = urlencode(sorted(params.items()), quote_via=quote, safe="-_.~")
        url = self.endpoint + path + (("?" + canonical_query) if canonical_query else "")
        body_str = json.dumps(body, separators=(",", ":")) if body is not None else ""
        headers = self._headers(method, path, canonical_query, body_str, token=token)
        resp = requests.request(method, url, headers=headers, data=body_str.encode("utf-8") if body_str else None, timeout=30)
        if resp.status_code >= 400:
            raise AmazonAPIError(f"SP-API 调用失败 ({resp.status_code}) {path}：{resp.text[:260]}")
        return resp.json() if resp.content else {}

    def create_rdt(self, resources):
        """Tokens API v2021-03-01：申请受限数据令牌（RDT）"""
        data = self.call("POST", "/tokens/2021-03-01/restrictedDataToken", body={"restrictedResources": resources})
        rdt = data.get("restrictedDataToken")
        if not rdt:
            raise AmazonAPIError("Tokens API 未返回 restrictedDataToken")
        return rdt

    def _rdt_for(self, path, data_elements=None):
        """优先申请含 PII 字段的 RDT，权限不足时退化为不含 PII 的 RDT"""
        resource = {"method": "GET", "path": path}
        if data_elements:
            resource["dataElements"] = data_elements
        try:
            return self.create_rdt([resource])
        except AmazonAPIError:
            if not data_elements:
                raise
            return self.create_rdt([{"method": "GET", "path": path}])

    def get_orders(self, created_after=None, max_results=25):
        """Orders API v0（受限操作，需 RDT）：获取订单"""
        if not created_after:
            created_after = (datetime.datetime.utcnow() - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
        params = {
            "MarketplaceIds": self.marketplace_id,
            "CreatedAfter": created_after,
            "OrderStatuses": "Pending,Unshipped,PartiallyShipped,Shipped,Complete",
            "MaxResultsPerPage": max_results,
        }
        rdt = self._rdt_for("/orders/v0/orders", ["buyerInfo", "shippingAddress"])
        return self.call("GET", "/orders/v0/orders", params, token=rdt).get("Payload", {}).get("Orders", [])

    def get_order_items(self, order_id):
        """Orders API v0（受限操作，需 RDT）：获取订单商品明细"""
        path = f"/orders/v0/orders/{quote(order_id, safe='')}/orderItems"
        rdt = self._rdt_for(path, ["buyerInfo"])
        return self.call("GET", path, token=rdt).get("Payload", {}).get("OrderItems", [])

    def get_fba_inventory(self):
        """FBA Inventory API v1：获取可售库存汇总"""
        today = datetime.datetime.utcnow().strftime("%Y-%m-%d")
        params = {
            "granularityType": "Daily",
            "granularityId": today,
            "marketplaceIds": self.marketplace_id,
            "details": "false",
        }
        data = self.call("GET", "/fba/inventory/v1/summaries", params)
        return data.get("payload", {}).get("inventorySummaries", [])

    def fetch_orders_with_items(self, max_results=20):
        """拉取订单并补充商品明细，转换成 ERP 通用结构"""
        result = []
        for order in self.get_orders(max_results=max_results):
            oid = order.get("AmazonOrderId")
            if not oid:
                continue
            try:
                items = self.get_order_items(oid)
            except AmazonAPIError:
                items = []
            total = (order.get("OrderTotal") or {})
            addr = (order.get("ShippingAddress") or {})
            buyer = (order.get("BuyerInfo") or {}).get("Name", "")
            result.append({
                "order_id": oid,
                "status": order.get("OrderStatus", "Pending"),
                "purchase_date": order.get("PurchaseDate", ""),
                "buyer": buyer or "Amazon Buyer",
                "country": addr.get("CountryCode", "US"),
                "currency": total.get("CurrencyCode", "USD"),
                "order_total": float(total.get("Amount", 0) or 0),
                "marketplace_id": order.get("MarketplaceId", self.marketplace_id),
                "items": [{
                    "sku": it.get("SellerSKU", ""),
                    "qty": int(it.get("QuantityOrdered", 1) or 1),
                    "price": float(((it.get("ItemPrice") or {}).get("Amount")) or 0),
                    "currency": (it.get("ItemPrice") or {}).get("CurrencyCode", "USD"),
                } for it in items],
            })
        return result

    def test_connection(self):
        self.check_config()
        self.get_access_token(force=True)
        orders = self.get_orders(max_results=5)
        return {"ok": True, "mode": "real", "message": f"连接成功，最近可获取 {len(orders)} 笔订单", "sample": len(orders)}


# ---------- 免凭证模拟数据（用于演示接入流程） ----------
def mock_orders(skus, count=5, marketplace_id="ATVPDKIKX0DER"):
    """生成符合 Amazon Orders API 结构的模拟订单（同一 5 分钟窗口内订单号稳定，便于验证去重）"""
    if not skus:
        return []
    bucket = int(datetime.datetime.utcnow().timestamp() // 300)
    seed = int(hashlib.md5(f"{bucket}|{marketplace_id}|{','.join(skus)}".encode("utf-8")).hexdigest()[:8], 16)
    random.seed(seed)
    country, _ = MARKETPLACES.get(marketplace_id, ("美国", "US-WEST"))
    statuses = ["Unshipped", "Unshipped", "Pending", "Shipped", "Complete"]
    now = datetime.datetime.utcnow()
    out = []
    for i in range(count):
        d = now - datetime.timedelta(minutes=random.randint(5, 60 * 12))
        sku = random.choice(skus)
        qty = random.choices([1, 2, 3], weights=[70, 22, 8])[0]
        price = round(random.uniform(18, 65), 2)
        oid = f"AMZ-{d.strftime('%Y%m%d')}-{bucket % 100000:05d}-{i + 1}"
        out.append({
            "order_id": oid,
            "status": random.choice(statuses),
            "purchase_date": d.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "buyer": random.choice(["Amazon Customer", "J. Miller", "S. Johnson", "R. Davis", "M. Brown"]),
            "country": country,
            "currency": "USD",
            "order_total": round(price * qty + 5.99, 2),
            "marketplace_id": marketplace_id,
            "items": [{"sku": sku, "qty": qty, "price": price, "currency": "USD"}],
        })
    return out


def mock_inventory(skus):
    """生成 FBA 库存汇总模拟数据"""
    return [{
        "sku": sku,
        "sellableQuantity": random.randint(20, 180),
        "inboundQuantity": random.randint(0, 100),
        "reservedQuantity": random.randint(0, 12),
        "marketplaceId": "ATVPDKIKX0DER",
    } for sku in skus]
