"""
测试虎皮椒签名方法
对比新旧实现的签名结果
"""
import hashlib
import time
from urllib.parse import urlencode, unquote_plus

# 旧实现（过滤 None 值）
def sign_old(payload, app_secret):
    items = [(k, payload[k]) for k in sorted(payload.keys()) if payload[k] is not None]
    query = unquote_plus(urlencode(items))
    raw = f"{query}{app_secret}"
    return hashlib.md5(raw.encode('utf-8')).hexdigest()

# 新实现（不过滤 None 值，与示例一致）
def ksort(d):
    return [(k, d[k]) for k in sorted(d.keys())]

def sign_new(attributes, app_secret):
    attributes = ksort(attributes)
    query = unquote_plus(urlencode(attributes))
    m = hashlib.md5()
    m.update((query + app_secret).encode(encoding='utf-8'))
    sign = m.hexdigest()
    return sign

# 测试数据
test_payload = {
    "version": "1.1",
    "lang": "zh-cn",
    "plugins": "django",
    "appid": "test_appid",
    "trade_order_id": "test_order_123",
    "payment": "wechat",
    "is_app": "Y",
    "total_fee": "0.01",
    "title": "测试订单",
    "description": "测试描述",
    "time": str(int(time.time())),
    "notify_url": "http://test.com/notify",
    "return_url": "http://test.com/return",
    "callback_url": "http://test.com/callback",
    "nonce_str": str(int(time.time())),
}

app_secret = "test_secret"

print("测试签名方法对比：")
print("=" * 60)
print(f"测试数据: {test_payload}")
print()

old_sign = sign_old(test_payload, app_secret)
new_sign = sign_new(test_payload, app_secret)

print(f"旧实现签名: {old_sign}")
print(f"新实现签名: {new_sign}")
print(f"签名是否一致: {old_sign == new_sign}")
print()

# 测试包含 None 值的情况
test_payload_with_none = test_payload.copy()
test_payload_with_none["optional_field"] = None

print("测试包含 None 值的情况：")
print("=" * 60)
old_sign_none = sign_old(test_payload_with_none, app_secret)
new_sign_none = sign_new(test_payload_with_none, app_secret)

print(f"旧实现签名（过滤 None）: {old_sign_none}")
print(f"新实现签名（包含 None）: {new_sign_none}")
print(f"签名是否一致: {old_sign_none == new_sign_none}")

