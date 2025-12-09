"""
邮件发送工具函数
"""
import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)


def send_otp_email(target_email: str, code: str) -> bool:
    """
    发送OTP验证码邮件
    
    Args:
        target_email: 目标邮箱地址
        code: 验证码（6位数字）
    
    Returns:
        bool: 发送是否成功
    """
    try:
        # 邮件主题
        subject = '【子非鱼AI】用户注册'
        
        # 邮件内容（简洁格式）
        plain_message = f"""【子非鱼】您好!您正在进行邮箱注册操作，您的验证码是:{code}，5分钟内有效，若不是本人操作，请忽略本邮件。"""
        
        # HTML格式（保持简洁）
        html_message = f"""<p>【子非鱼】您好!您正在进行邮箱注册操作，您的验证码是:<strong style="color: #3498db; font-size: 18px;">{code}</strong>，5分钟内有效，若不是本人操作，请忽略本邮件。</p>"""
        
        # 发件人（使用中文名称）
        from_email = f"子非鱼平台 <{settings.EMAIL_HOST_USER}>"
        
        # 发送邮件
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=from_email,
            recipient_list=[target_email],
            html_message=html_message,
            fail_silently=False,
        )
        
        if result:
            logger.info(f"邮件发送成功: {target_email}, 验证码: {code}")
            return True
        else:
            logger.error(f"邮件发送失败: {target_email}, 验证码: {code}")
            return False
            
    except Exception as e:
        logger.error(f"发送邮件时发生错误: {target_email}, 错误信息: {str(e)}", exc_info=True)
        return False

