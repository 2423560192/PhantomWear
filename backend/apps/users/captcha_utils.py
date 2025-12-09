import io
import random
import string

from django.core.cache import cache
from django.utils import timezone
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def _get_captcha_config():
    default = {
        'EXPIRY_SECONDS': 180,
        'LENGTH': 4,
        'IMAGE_WIDTH': 120,
        'IMAGE_HEIGHT': 40,
    }
    return getattr(settings, 'CAPTCHA_CONFIG', default)


def generate_captcha():
    """
    生成图形验证码，返回 (key, code, image_bytes)
    - key: 用于前端携带的标识
    - code: 实际验证码（仅在内部使用）
    - image_bytes: PNG 图片二进制数据
    """
    cfg = _get_captcha_config()
    length = cfg.get('LENGTH', 4)
    width = cfg.get('IMAGE_WIDTH', 120)
    height = cfg.get('IMAGE_HEIGHT', 40)

    # 生成验证码内容（数字 + 大写字母，去掉易混淆字符）
    chars = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
    code = ''.join(random.choices(chars, k=length))

    # 创建图片
    image = Image.new('RGB', (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)

    # 尝试加载字体，失败则使用默认字体
    try:
        font = ImageFont.truetype('arial.ttf', 26)
    except Exception:
        font = ImageFont.load_default()

    # 绘制噪点、干扰线
    for _ in range(8):
        start = (random.randint(0, width), random.randint(0, height))
        end = (random.randint(0, width), random.randint(0, height))
        draw.line([start, end], fill=(random.randint(150, 200), random.randint(150, 200), random.randint(150, 200)), width=1)

    for _ in range(200):
        xy = (random.randint(0, width), random.randint(0, height))
        draw.point(xy, fill=(random.randint(150, 220), random.randint(150, 220), random.randint(150, 220)))

    # 绘制验证码文本
    for i, ch in enumerate(code):
        offset_x = 10 + i * (width - 20) / length
        offset_y = random.randint(0, max(0, height - 30))
        draw.text(
            (offset_x, offset_y),
            ch,
            font=font,
            fill=(random.randint(0, 120), random.randint(0, 120), random.randint(0, 120)),
        )

    # 模糊一下
    image = image.filter(ImageFilter.SMOOTH)

    # 保存为 PNG 二进制
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    image_bytes = buffer.getvalue()

    # 生成 key 并写入缓存
    key = 'captcha:' + ''.join(random.choices(string.ascii_letters + string.digits, k=32))
    expiry = cfg.get('EXPIRY_SECONDS', 180)
    cache.set(key, {'code': code.lower(), 'created_at': timezone.now().isoformat()}, timeout=expiry)

    return key, code, image_bytes


def verify_captcha(key: str, code: str) -> bool:
    """
    校验图形验证码，成功后删除
    """
    if not key or not code:
        return False
    data = cache.get(key)
    if not data:
        return False
    cache.delete(key)
    return data.get('code') == code.lower()


