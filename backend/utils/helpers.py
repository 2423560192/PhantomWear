"""
通用工具函数
"""
import re
import hashlib
import hmac
import time
import random
import string
from typing import Optional
from django.conf import settings


def sanitize_for_path(s: str) -> str:
    """
    清理字符串，使其适合用作文件路径
    """
    if not s:
        return ""
    s = s.strip()
    # 只保留字母、数字、中文、连字符、下划线、点、@
    return re.sub(r"[^\w\-\u4e00-\u9fa5\.@]", "_", s)


def generate_signature(params: dict, secret: str = None) -> str:
    """
    生成HMAC-SHA256签名
    """
    if secret is None:
        secret = settings.SECURITY_CONFIG['SIGNATURE_SECRET']
    
    # 排序参数
    sorted_params = sorted(params.items())
    # 拼接字符串
    sign_str = '&'.join([f"{k}={v}" for k, v in sorted_params])
    # 生成签名
    signature = hmac.new(
        secret.encode('utf-8'),
        sign_str.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return signature


def verify_signature(params: dict, signature: str, secret: str = None) -> bool:
    """
    验证签名
    """
    expected_signature = generate_signature(params, secret)
    return hmac.compare_digest(expected_signature, signature)


def generate_nonce(length: int = 16) -> str:
    """
    生成随机字符串
    """
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def get_timestamp() -> int:
    """
    获取当前时间戳（秒）
    """
    return int(time.time())


def format_file_size(size: int) -> str:
    """
    格式化文件大小
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} TB"

