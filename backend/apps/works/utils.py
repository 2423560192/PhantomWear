"""
作品相关工具函数
"""
import os
from pathlib import Path
from urllib.parse import urlparse
from django.conf import settings
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter, ImageFont
import io
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile


def _add_watermark(img, logo_path=None, work_id=None, site_name=None):
    """
    在图片上添加多重水印效果，类似专业素材网站的水印样式：
    1. 重复的斜向平铺水印：整个图片上重复显示logo，呈对角线分布
    2. 左下角固定水印：显示网站名称
    3. 右下角ID信息：显示作品ID
    
    Args:
        img: PIL Image对象
        logo_path: logo文件路径，如果为None则使用settings中的配置
        work_id: 作品ID，用于显示在右下角
        site_name: 网站名称，用于显示在左下角，默认为"子非鱼"
    
    Returns:
        添加水印后的PIL Image对象
    
    可配置参数（通过settings或环境变量）:
        WATERMARK_SIZE_RATIO: 平铺水印大小比例（默认0.12，即图片宽度的12%）
        WATERMARK_OPACITY: 平铺水印透明度（默认80，即约31%透明度，范围0-255）
        WATERMARK_TILT_ANGLE: 平铺水印倾斜角度（默认-30度）
        WATERMARK_SPACING: 平铺水印间距比例（默认0.3，即水印大小的30%）
        WATERMARK_CORNER_SIZE: 角落水印大小比例（默认0.08，即图片宽度的8%）
        WATERMARK_CORNER_OPACITY: 角落水印透明度（默认180，即约70%透明度）
    """
    if logo_path is None:
        # 优先使用水印专用logo配置
        logo_path = getattr(settings, 'WATERMARK_LOGO_PATH', None)
        # 如果水印logo不存在，使用网站logo作为备用
        if not logo_path or not Path(logo_path).exists():
            logo_path = getattr(settings, 'LOGO_PATH', None)
    
    if not logo_path or not Path(logo_path).exists():
        # 如果logo不存在，返回原图
        return img
    
    try:
        import math
        
        # 打开logo并复制（避免with语句关闭后无法使用）
        logo = Image.open(logo_path).copy()
        
        # 获取原图尺寸
        img_width, img_height = img.size
        
        # 如果原图是RGB模式，需要转换为RGBA以支持透明水印
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # 创建水印层
        watermark_layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
        
        # ========== 1. 重复的斜向平铺水印 ==========
        # 获取配置参数
        tile_size_ratio = getattr(settings, 'WATERMARK_SIZE_RATIO', 0.12)  # 平铺水印大小比例
        tile_opacity = getattr(settings, 'WATERMARK_OPACITY', 80)  # 平铺水印透明度
        tilt_angle = getattr(settings, 'WATERMARK_TILT_ANGLE', -30)  # 倾斜角度（度）
        spacing_ratio = getattr(settings, 'WATERMARK_SPACING', 0.3)  # 间距比例
        
        # 计算平铺水印大小
        tile_width = int(img_width * tile_size_ratio)
        logo_ratio = logo.width / logo.height
        tile_height = int(tile_width / logo_ratio)
        
        # 调整logo大小用于平铺
        tile_logo = logo.resize((tile_width, tile_height), Image.Resampling.LANCZOS)
        if tile_logo.mode != 'RGBA':
            tile_logo = tile_logo.convert('RGBA')
        
        # 调整透明度
        if tile_opacity < 255:
            alpha = tile_logo.split()[3]
            alpha = ImageEnhance.Brightness(alpha).enhance(tile_opacity / 255.0)
            tile_logo.putalpha(alpha)
        
        # 旋转logo（斜向显示）
        tile_logo_rotated = tile_logo.rotate(tilt_angle, expand=True, fillcolor=(0, 0, 0, 0))
        rotated_width, rotated_height = tile_logo_rotated.size
        
        # 计算间距
        spacing_x = int(rotated_width * (1 + spacing_ratio))
        spacing_y = int(rotated_height * (1 + spacing_ratio))
        
        # 在整个图片上平铺水印（对角线分布）
        # 计算需要覆盖的范围（考虑旋转后的尺寸）
        diagonal = math.sqrt(img_width ** 2 + img_height ** 2)
        start_x = -int(diagonal)
        start_y = -int(diagonal)
        end_x = img_width + int(diagonal)
        end_y = img_height + int(diagonal)
        
        # 优化：直接在水印层上粘贴，避免每次创建临时图层
        for y in range(start_y, end_y, spacing_y):
            for x in range(start_x, end_x, spacing_x):
                watermark_layer.paste(tile_logo_rotated, (x, y), tile_logo_rotated)
        
        # ========== 2. 左下角固定水印 ==========
        if site_name is None:
            site_name = getattr(settings, 'SITE_NAME', '子非鱼')
        
        corner_size_ratio = getattr(settings, 'WATERMARK_CORNER_SIZE', 0.08)
        corner_opacity = getattr(settings, 'WATERMARK_CORNER_OPACITY', 180)
        
        corner_width = int(img_width * corner_size_ratio)
        corner_height = int(corner_width / logo_ratio)
        corner_logo = logo.resize((corner_width, corner_height), Image.Resampling.LANCZOS)
        if corner_logo.mode != 'RGBA':
            corner_logo = corner_logo.convert('RGBA')
        
        # 调整透明度
        if corner_opacity < 255:
            alpha = corner_logo.split()[3]
            alpha = ImageEnhance.Brightness(alpha).enhance(corner_opacity / 255.0)
            corner_logo.putalpha(alpha)
        
        # 左下角位置（留出边距）
        margin = int(img_width * 0.02)  # 2%边距
        corner_x = margin
        corner_y = img_height - corner_height - margin
        
        watermark_layer.paste(corner_logo, (corner_x, corner_y), corner_logo)
        
        # 添加文字水印（网站名称）
        try:
            # 尝试使用默认字体
            font_size = int(img_width * 0.015)  # 字体大小约为图片宽度的1.5%
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", font_size)  # 微软雅黑
                except:
                    font = ImageFont.load_default()
            
            draw = ImageDraw.Draw(watermark_layer)
            text_x = corner_x + corner_width + margin
            text_y = corner_y + (corner_height - font_size) // 2
            
            # 绘制文字阴影（黑色，稍微偏移）
            draw.text((text_x + 1, text_y + 1), site_name, fill=(0, 0, 0, corner_opacity), font=font)
            # 绘制文字（白色）
            draw.text((text_x, text_y), site_name, fill=(255, 255, 255, corner_opacity), font=font)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"添加文字水印失败: {e}")
        
        # ========== 3. 右下角ID信息 ==========
        if work_id is not None:
            try:
                # 创建ID信息背景（半透明黑色矩形）
                id_text = f"ID:{work_id}"
                id_font_size = int(img_width * 0.012)
                try:
                    id_font = ImageFont.truetype("arial.ttf", id_font_size)
                except:
                    try:
                        id_font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", id_font_size)
                    except:
                        id_font = ImageFont.load_default()
                
                draw = ImageDraw.Draw(watermark_layer)
                
                # 获取文字尺寸
                bbox = draw.textbbox((0, 0), id_text, font=id_font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                # 绘制背景矩形
                padding = int(img_width * 0.005)
                rect_x = img_width - text_width - margin - padding * 2
                rect_y = img_height - text_height - margin - padding * 2
                rect_width = text_width + padding * 2
                rect_height = text_height + padding * 2
                
                # 半透明黑色背景
                bg_layer = Image.new('RGBA', (rect_width, rect_height), (0, 0, 0, 200))
                watermark_layer.paste(bg_layer, (rect_x, rect_y), bg_layer)
                
                # 绘制ID文字（白色）
                text_x = rect_x + padding
                text_y = rect_y + padding
                draw.text((text_x, text_y), id_text, fill=(255, 255, 255, 255), font=id_font)
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"添加ID水印失败: {e}")
        
        # 合并水印和原图
        img = Image.alpha_composite(img, watermark_layer)
        
        return img
            
    except Exception as e:
        # 如果添加水印失败，返回原图
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"添加水印失败: {e}")
        return img


def get_compressed_image_url(original_url, quality=60, max_width=1920, max_height=1920, add_watermark=True, work_id=None, site_name=None):
    """
    获取压缩版本的图片URL（带水印）
    
    Args:
        original_url: 原始图片URL
        quality: 压缩质量 (1-100)，默认60
        max_width: 最大宽度，默认1920
        max_height: 最大高度，默认1920
        add_watermark: 是否添加水印，默认True
        work_id: 作品ID，用于显示在右下角水印中
        site_name: 网站名称，用于显示在左下角水印中
    
    Returns:
        压缩后的图片URL（带水印），如果压缩失败则返回原URL
    """
    if not original_url:
        return original_url
    
    # 解析URL
    parsed = urlparse(original_url)
    
    # 如果是外部URL且不是MEDIA URL，直接返回（不压缩外部图片）
    if parsed.scheme in ('http', 'https'):
        # 检查路径是否包含MEDIA_URL
        if settings.MEDIA_URL not in parsed.path and not original_url.startswith(settings.MEDIA_URL):
            return original_url
    
    try:
        # 尝试从URL解析本地文件路径
        file_path = None
        relative_path = None
        
        if original_url.startswith(settings.MEDIA_URL):
            # Django MEDIA URL
            relative_path = original_url[len(settings.MEDIA_URL):]
            file_path = Path(settings.MEDIA_ROOT) / relative_path
        elif original_url.startswith('/'):
            # 绝对路径
            file_path = Path(original_url)
        elif parsed.scheme in ('http', 'https'):
            # 完整URL，尝试从路径部分提取
            path_part = parsed.path
            if path_part.startswith(settings.MEDIA_URL):
                relative_path = path_part[len(settings.MEDIA_URL):]
                file_path = Path(settings.MEDIA_ROOT) / relative_path
            else:
                # 外部URL，不压缩
                return original_url
        else:
            # 其他情况，尝试作为路径处理
            file_path = Path(original_url)
        
        if not file_path or not file_path.exists() or not file_path.is_file():
            return original_url
        
        # 检查是否已经是压缩版本（避免重复压缩）
        if '_compressed' in str(file_path):
            return original_url
        
        # 生成压缩版本的文件名（添加版本号，当水印逻辑改变时可以更新版本号）
        watermark_version = getattr(settings, 'WATERMARK_VERSION', 'v2')  # 水印版本号
        file_stem = file_path.stem
        file_suffix = file_path.suffix
        compressed_filename = f"{file_stem}_compressed_{watermark_version}{file_suffix}"
        compressed_path = file_path.parent / compressed_filename
        
        # 如果压缩版本已存在，检查是否需要重新生成
        if compressed_path.exists():
            # 检查原文件是否比压缩文件新（如果原文件更新了，需要重新生成）
            original_mtime = file_path.stat().st_mtime
            compressed_mtime = compressed_path.stat().st_mtime
            
            # 如果原文件比压缩文件新，删除旧压缩文件，重新生成
            if original_mtime > compressed_mtime:
                try:
                    compressed_path.unlink()
                except Exception:
                    pass  # 如果删除失败，继续执行，会在下面重新生成
            else:
                # 压缩文件存在且比原文件新，直接返回
                if relative_path:
                    return f"{settings.MEDIA_URL}{relative_path.replace(file_path.name, compressed_filename)}"
                elif original_url.startswith(settings.MEDIA_URL):
                    return f"{settings.MEDIA_URL}{relative_path.replace(file_path.name, compressed_filename)}"
                return str(compressed_path)
        
        # 打开并压缩图片
        with Image.open(file_path) as img:
            # 转换为RGB模式（如果是RGBA等）
            if img.mode in ('RGBA', 'LA', 'P'):
                # 创建白色背景
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 计算新尺寸（保持宽高比）
            original_width, original_height = img.size
            ratio = min(max_width / original_width, max_height / original_height, 1.0)
            
            if ratio < 1.0:
                new_width = int(original_width * ratio)
                new_height = int(original_height * ratio)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # 添加水印（如果启用）
            if add_watermark:
                img = _add_watermark(img, work_id=work_id, site_name=site_name)
            
            # 如果添加水印后是RGBA模式，需要转换回RGB（JPEG不支持透明）
            if img.mode == 'RGBA':
                # 创建白色背景
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])  # 使用alpha通道作为mask
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 保存压缩版本
            output = io.BytesIO()
            img.save(output, format='JPEG', quality=quality, optimize=True)
            output.seek(0)
            
            # 保存到文件系统
            with open(compressed_path, 'wb') as f:
                f.write(output.getvalue())
            
            # 返回压缩版本的URL
            if relative_path:
                return f"{settings.MEDIA_URL}{relative_path.replace(file_path.name, compressed_filename)}"
            elif original_url.startswith(settings.MEDIA_URL):
                return f"{settings.MEDIA_URL}{relative_path.replace(file_path.name, compressed_filename)}"
            return str(compressed_path)
            
    except Exception as e:
        # 如果压缩失败，返回原URL
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"图片压缩失败: {e}, 使用原图: {original_url}")
        return original_url


def get_original_image_url(compressed_url):
    """
    从压缩URL获取原始URL
    
    Args:
        compressed_url: 压缩版本的URL
    
    Returns:
        原始图片URL
    """
    if not compressed_url:
        return compressed_url
    
    # 移除 _compressed 后缀
    if '_compressed' in compressed_url:
        return compressed_url.replace('_compressed', '')
    
    return compressed_url

