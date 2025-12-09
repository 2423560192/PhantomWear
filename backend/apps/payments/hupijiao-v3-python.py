# -*- coding: UTF-8 -*-
"""
虎皮椒支付 V3 Python SDK
用于创建支付订单、验证回调签名等功能
"""
import hashlib
import time
import json
import logging
from urllib.parse import urlencode, unquote_plus

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def ksort(d):
    """
    对字典按键排序，返回排序后的键值对列表
    
    Args:
        d: 字典对象
    
    Returns:
        排序后的键值对列表
    """
    return [(k, d[k]) for k in sorted(d.keys())]


class Hupi(object):
    """
    虎皮椒支付客户端
    支持创建支付订单、验证回调签名等功能
    """
    
    def __init__(self, appid=None, app_secret=None, notify_url=None, return_url=None, callback_url=None, referer=None):
        """
        初始化虎皮椒支付客户端
        
        Args:
            appid: 虎皮椒V3申请的appid（可选，默认从settings读取）
            app_secret: 虎皮椒V3申请的AppSecret（可选，默认从settings读取）
            notify_url: 回调URL（可选，默认从settings读取）
            return_url: 支付成功跳转URL（可选，默认从settings读取）
            callback_url: 支付失败跳转URL（可选，默认从settings读取）
            referer: Referer头（可选，默认从settings读取）
        """
        # 从settings读取配置
        config = getattr(settings, 'HUPIJIAO_CONFIG', {})
        
        self.appid = appid or config.get('appid', '')
        self.AppSecret = app_secret or config.get('app_secret', '')
        self.notify_url = notify_url or config.get('notify_url', '')
        self.return_url = return_url or config.get('return_url', '')
        self.callback_url = callback_url or config.get('callback_url', '')
        self.referer = referer or config.get('referer', 'https://www.baidu.com/')
        self.api_url = config.get('api_url', 'https://api.xunhupay.com/payment/do.html')
        
        if not self.appid:
            logger.warning('虎皮椒 appid 未配置')
        if not self.AppSecret:
            logger.warning('虎皮椒 AppSecret 未配置')

    def sign(self, attributes):
        """
        生成签名
        
        签名规则：
        1. 对参数按键名进行字典排序
        2. 使用 urlencode 编码，然后 unquote_plus 解码（处理特殊字符）
        3. 拼接 AppSecret
        4. MD5 加密
        
        Args:
            attributes: 参数字典（不包含 hash 字段）
        
        Returns:
            MD5签名字符串
        """
        # 排除 hash 字段
        if 'hash' in attributes:
            attributes = {k: v for k, v in attributes.items() if k != 'hash'}
        
        # 按键排序
        sorted_attrs = ksort(attributes)
        
        # URL编码并解码（处理特殊字符）
        query_string = unquote_plus(urlencode(sorted_attrs))
        
        # 拼接 AppSecret
        sign_string = query_string + self.AppSecret
        
        # MD5加密
        m = hashlib.md5()
        m.update(sign_string.encode(encoding='utf-8'))
        sign = m.hexdigest()
        
        logger.debug(f'签名计算: query_string={query_string[:100]}..., sign={sign}')
        
        return sign

    def verify_sign(self, attributes, hash_value):
        """
        验证签名
        
        Args:
            attributes: 参数字典（不包含 hash 字段）
            hash_value: 待验证的签名值
        
        Returns:
            bool: 签名是否有效
        """
        calculated_sign = self.sign(attributes)
        # 不区分大小写比较
        is_valid = calculated_sign.lower() == hash_value.lower()
        
        if not is_valid:
            logger.warning(f'签名验证失败: 计算值={calculated_sign}, 接收值={hash_value}')
        
        return is_valid
    
    def curl(self, data, url=None):
        """
        发送HTTP POST请求
        
        Args:
            data: 请求数据字典
            url: API地址（可选，默认使用 self.api_url）
        
        Returns:
            requests.Response对象
        """
        url = url or self.api_url
        
        # 生成签名并添加到数据中
        data['hash'] = self.sign(data)
        
        logger.info(f'发送支付请求: url={url}, data={json.dumps(data, ensure_ascii=False)}')
        
        # 设置请求头
        headers = {
            "Referer": self.referer,
            "Content-Type": "application/x-www-form-urlencoded",
        }
        
        try:
            r = requests.post(url, data=data, headers=headers, timeout=30)
            r.raise_for_status()
            logger.info(f'支付请求响应: status={r.status_code}, text={r.text[:200]}')
            return r
        except requests.RequestException as e:
            logger.error(f'支付请求异常: {str(e)}')
            raise
    
    def Pay(self, trade_order_id, payment, total_fee, title, description=""):
        """
        创建支付订单
        
        Args:
            trade_order_id: 商户订单号（唯一）
            payment: 支付方式，'wechat'（微信）或 'alipay'（支付宝）
            total_fee: 支付金额（字符串或数字）
            title: 订单标题
            description: 订单描述（可选）
        
        Returns:
            requests.Response对象，响应JSON格式: {'code': 200, 'url': '...'} 或 {'errcode': 0, 'url': '...'}
        """
        # 确保金额是字符串
        if isinstance(total_fee, (int, float)):
            total_fee = str(total_fee)
        
        # 构建请求数据
        data = {
            "version": "1.1",
            "lang": "zh-cn",
            "plugins": "django",  # 标识使用Django框架
            "appid": self.appid,
            "trade_order_id": trade_order_id,
            "payment": payment,  # 'wechat' 或 'alipay'
            "is_app": "Y",  # 是否APP支付
            "total_fee": total_fee,
            "title": title,
            "description": description or "",
            "time": str(int(time.time())),  # 时间戳
            "notify_url": self.notify_url,  # 回调URL（订单支付成功后，虎皮椒会把支付成功消息异步回调到这个地址）
            "return_url": self.return_url,  # 支付成功URL（订单支付成功后，浏览器会跳转到这个地址）
            "callback_url": self.callback_url,  # 商品详情URL或支付页面的URL（移动端，商品支付失败时，会跳转到这个地址）
            "nonce_str": str(int(time.time())),  # 随机字符串（一定要每次都不一样，保证请求安全）
        }
        
        # 发送请求
        response = self.curl(data)
        
        return response
    
    def verify_notify(self, payload):
        """
        验证支付回调签名
        
        Args:
            payload: 回调参数字典（包含 hash 字段）
        
        Returns:
            bool: 签名是否有效
        """
        if not payload:
            return False
        
        # 复制参数，避免修改原字典
        payload = payload.copy()
        
        # 提取 hash 值
        hash_value = payload.pop('hash', None)
        
        if not hash_value:
            logger.warning('回调参数中缺少 hash 字段')
            return False
        
        # 验证签名
        return self.verify_sign(payload, hash_value)


# 便捷函数：创建支付订单
def create_payment(trade_order_id, payment, total_fee, title, description=""):
    """
    便捷函数：创建支付订单
    
    Args:
        trade_order_id: 商户订单号
        payment: 支付方式（'wechat' 或 'alipay'）
        total_fee: 支付金额
        title: 订单标题
        description: 订单描述
    
    Returns:
        dict: 响应JSON数据，包含 'url' 字段（支付链接）
    """
    hupi = Hupi()
    response = hupi.Pay(trade_order_id, payment, total_fee, title, description)
    return response.json()


# 便捷函数：验证回调签名
def verify_notify(payload):
    """
    便捷函数：验证支付回调签名
    
    Args:
        payload: 回调参数字典
    
    Returns:
        bool: 签名是否有效
    """
    hupi = Hupi()
    return hupi.verify_notify(payload)


if __name__ == "__main__":
    """
    测试示例
    """
    # 注意：需要在 .env 文件中配置 HUPIJIAO_APPID 和 HUPIJIAO_APP_SECRET
    import os
    import django
    
    # 设置Django环境
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()
    
    # 创建支付订单测试
    obj = Hupi()
    trade_order_id = f"test_{int(time.time())}"
    r = obj.Pay(trade_order_id, "wechat", "0.1", "测试订单")
    
    print(f"响应状态码: {r.status_code}")
    print(f"响应内容: {r.text}")
    
    try:
        result = r.json()
        print(f"响应JSON: {json.dumps(result, ensure_ascii=False, indent=2)}")
        if 'url' in result:
            print(f"支付链接: {result['url']}")
    except json.JSONDecodeError:
        print("响应不是有效的JSON格式")
