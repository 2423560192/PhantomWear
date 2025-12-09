"""
虎皮椒支付客户端
基于实际使用的 hupijiao_v3_python.py 实现
"""
import hashlib
import time
from urllib.parse import urlencode, unquote_plus

import requests
from django.conf import settings


def ksort(d):
    """对字典按键排序，返回排序后的键值对列表"""
    return [(k, d[k]) for k in sorted(d.keys())]


class HupiClient:
    def __init__(self, config=None):
        self.config = config or settings.HUPIJIAO_CONFIG
        self.appid = self.config.get('appid', '')
        self.app_secret = self.config.get('app_secret', '')
        self.api_url = self.config.get('api_url')
        self.notify_url = self.config.get('notify_url')
        self.return_url = self.config.get('return_url')
        self.callback_url = self.config.get('callback_url')
        self.referer = self.config.get('referer')

    def sign(self, attributes):
        """
        生成签名
        与 hupijiao_v3_python.py 中的 sign 方法保持一致
        """
        attributes = ksort(attributes)
        query = unquote_plus(urlencode(attributes))
        m = hashlib.md5()
        m.update((query + self.app_secret).encode(encoding='utf-8'))
        sign = m.hexdigest()
        return sign

    def create_payment(self, payload):
        """
        创建支付订单
        与 hupijiao_v3_python.py 中的 Pay 方法逻辑保持一致
        """
        if not self.api_url:
            raise ValueError('未配置虎皮椒API地址')
        
        data = payload.copy()
        data['hash'] = self.sign(data)
        
        headers = {}
        if self.referer:
            headers['Referer'] = self.referer
        
        response = requests.post(self.api_url, data=data, headers=headers, timeout=20)
        response.raise_for_status()
        json_data = response.json()
        return data, json_data

    def verify_notify(self, payload):
        """
        验证回调签名
        与 hupijiao_v3_python.py 中的签名逻辑保持一致
        """
        if not payload:
            return False
            
        payload = payload.copy()
        hash_value = payload.pop('hash', None)
        
        if not hash_value:
            return False
        
        # 计算签名（排除 hash 字段）
        calculated_sign = self.sign(payload)
        
        # 比较签名（不区分大小写，因为有些平台可能返回大写）
        return calculated_sign.lower() == hash_value.lower()
    
    def pay(self, trade_order_id, payment, total_fee, title, description=""):
        """
        便捷方法：创建支付订单
        参数与 hupijiao_v3_python.py 中的 Pay 方法保持一致
        
        Args:
            trade_order_id: 商户订单号
            payment: 支付方式 (wechat/alipay)
            total_fee: 支付金额
            title: 订单标题
            description: 订单描述（可选）
        
        Returns:
            (signed_payload, response_json)
        """
        payload = {
            "version": "1.1",
            "lang": "zh-cn",
            "plugins": "django",
            "appid": self.appid,
            "trade_order_id": trade_order_id,
            "payment": payment,
            "is_app": "Y",
            "total_fee": str(total_fee),
            "title": title,
            "description": description,
            "time": str(int(time.time())),
            "notify_url": self.notify_url,
            "return_url": self.return_url,
            "callback_url": self.callback_url,
            "nonce_str": str(int(time.time())),  # 使用时间戳作为随机字符串
        }
        return self.create_payment(payload)


