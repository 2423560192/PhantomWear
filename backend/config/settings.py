"""
Django settings for 子非鱼AI平台 project.
"""
import os
import sys
import logging
import logging.handlers
import warnings
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv
import builtins  # 确保可以使用内置的 open 函数

# 过滤 uvicorn 热重载时的警告
warnings.filterwarnings('ignore', message='.*Task was destroyed but it is pending.*')
warnings.filterwarnings('ignore', message='.*coroutine.*was never awaited.*', category=RuntimeWarning)

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# 加载环境变量 - 从项目根目录加载 .env 文件
PROJECT_ROOT = BASE_DIR.parent  # 项目根目录（backend 的父目录）
env_path = PROJECT_ROOT / '.env'
load_dotenv(dotenv_path=env_path)
# 同时尝试从 backend 目录加载（如果根目录没有）
if not env_path.exists():
    load_dotenv(dotenv_path=BASE_DIR / '.env')

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-change-this-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = ['*']  # 生产环境需要限制

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # 第三方应用
    'rest_framework',
    'rest_framework_simplejwt',
    'drf_spectacular',  # API文档生成
    'corsheaders',
    'channels',
    
    # 本地应用
    'apps.users',
    'apps.scores',
    'apps.notifications',
    'apps.payments',
    'apps.ads',
    'apps.works',
    'apps.transactions',
    'apps.chat',
    'apps.ai',
    'apps.admin',  # 管理员应用
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    # 自定义中间件
    'middleware.auth_middleware.AuthMiddleware',
    'middleware.rate_limit.RateLimitMiddleware',
    'middleware.security.SecurityMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.getenv('DB_NAME', 'zifeiyu_db'),
        'USER': os.getenv('DB_USER', 'root'),
        'PASSWORD': os.getenv('DB_PASSWORD', ''),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
        'CONN_MAX_AGE': 600,  # 连接池
    }
}

# Redis配置
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB = int(os.getenv('REDIS_DB', 0))
REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)

# 构建Redis URL
if REDIS_PASSWORD:
    REDIS_URL = f'redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'
else:
    REDIS_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': REDIS_URL,
    }
}

# Channels配置（WebSocket）
if REDIS_PASSWORD:
    # 如果Redis有密码，使用URL格式
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                "hosts": [f"redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}"],
            },
        },
    }
else:
    # 如果Redis没有密码，使用元组格式
    CHANNEL_LAYERS = {
        'default': {
            'BACKEND': 'channels_redis.core.RedisChannelLayer',
            'CONFIG': {
                "hosts": [(REDIS_HOST, REDIS_PORT)],
            },
        },
    }

# Celery配置
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Asia/Shanghai'
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60  # 30分钟
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True  # 修复 Celery 6.0+ 弃用警告

# Celery Worker Pool 配置
# Windows 兼容性说明：
#   - prefork pool（多进程）：❌ 不支持，Windows 没有 fork()
#   - solo pool（单进程单线程）：✅ 支持，但无并发能力
#   - threads pool（多线程）：✅ 支持，推荐使用！可以并发执行任务
#
# 性能对比：
#   - solo：单线程，适合调试，性能最差
#   - threads：多线程，Windows 上最佳选择，适合 I/O 密集型任务
#   - prefork：多进程，Linux/Unix 上最佳选择，适合 CPU 密集型任务
#
# 注意：启动脚本中已配置 --pool=threads --concurrency=4
# 如需调整并发数，修改 start_celery_worker.bat 中的 --concurrency 参数
import sys
if sys.platform == 'win32':
    # Windows 使用 threads pool 以获得并发能力
    # 并发数在启动脚本中指定（推荐：CPU 核心数 * 2）
    CELERY_WORKER_POOL = 'threads'
else:
    # Linux/Unix 可以使用 prefork pool 获得更好的性能（多进程）
    CELERY_WORKER_POOL = 'prefork'

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 6,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Logo配置（用于网站显示）
LOGO_PATH = BASE_DIR.parent / 'frontend' / 'public' / 'static' / 'logo-zfy.png'
# 如果logo不存在，尝试其他路径
if not LOGO_PATH.exists():
    # 尝试在static目录查找
    LOGO_PATH = BASE_DIR / 'static' / 'logo-zfy.png'

# 图片水印Logo配置（用于在作品图片上添加水印）
WATERMARK_LOGO_PATH = BASE_DIR / 'static' / '水印logo.png'
# 如果水印logo不存在，尝试其他路径
if not WATERMARK_LOGO_PATH.exists():
    # 尝试使用网站logo作为备用
    WATERMARK_LOGO_PATH = LOGO_PATH

# 多重水印配置（用于平铺和角落水印）
# 水印版本号（当水印逻辑改变时，更新此版本号以强制重新生成压缩图片）
WATERMARK_VERSION = os.getenv('WATERMARK_VERSION', 'v3')
# 平铺水印大小比例（相对于图片宽度的比例，默认0.12即12%）
WATERMARK_SIZE_RATIO = float(os.getenv('WATERMARK_SIZE_RATIO', '0.12'))
# 平铺水印透明度（0-255，默认80，约31%透明度）
WATERMARK_OPACITY = int(os.getenv('WATERMARK_OPACITY', '80'))
# 平铺水印倾斜角度（度，默认-30度）
WATERMARK_TILT_ANGLE = float(os.getenv('WATERMARK_TILT_ANGLE', '-30'))
# 平铺水印间距比例（相对于水印大小的比例，默认0.8即80%，值越大水印越稀疏）
WATERMARK_SPACING = float(os.getenv('WATERMARK_SPACING', '0.8'))
# 角落水印大小比例（相对于图片宽度的比例，默认0.08即8%）
WATERMARK_CORNER_SIZE = float(os.getenv('WATERMARK_CORNER_SIZE', '0.08'))
# 角落水印透明度（0-255，默认180，约70%透明度）
WATERMARK_CORNER_OPACITY = int(os.getenv('WATERMARK_CORNER_OPACITY', '180'))
# 网站名称（用于左下角水印显示）
SITE_NAME = os.getenv('SITE_NAME', '子非鱼')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# REST Framework配置
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'apps.users.authentication.CustomJWTAuthentication',
        'apps.users.authentication.CSRFExemptSessionAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': (
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
    'EXCEPTION_HANDLER': 'utils.exceptions.custom_exception_handler',
    # API文档配置
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# JWT配置
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=1),  # Access token有效期1天
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),  # Refresh token有效期1天，用于刷新access token
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'USER_ID_FIELD': 'username',  # 使用username作为用户标识
    'USER_ID_CLAIM': 'username',  # JWT token中的用户标识字段
}

# CORS配置
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

CORS_ALLOW_CREDENTIALS = True

# CSRF配置 - 允许来自前端的请求
CSRF_TRUSTED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'x-signature',
    'x-timestamp',
    'x-nonce',
]

# 文件上传配置
FILE_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 50 * 1024 * 1024  # 50MB

# 日志配置
# Windows 兼容的日志处理器
class SafeRotatingFileHandler(logging.handlers.RotatingFileHandler):
    """
    Windows 兼容的 RotatingFileHandler，处理 seek() 异常
    """
    def shouldRollover(self, record):
        """
        重写 shouldRollover 方法，处理 Windows 上的 seek() 异常
        """
        if self.stream is None:
            try:
                self.stream = self._open()
            except Exception:
                # 如果打开失败，不进行轮转
                return 0
        if self.maxBytes > 0:
            try:
                # 尝试获取文件大小
                self.stream.seek(0, 2)  # 移动到文件末尾
                if self.stream.tell() >= self.maxBytes:
                    return 1
            except (OSError, IOError, AttributeError):
                # Windows 上如果 seek 失败，不进行轮转
                # 这通常发生在文件被其他进程锁定或流有问题时
                pass
        return 0


class IgnoreUvicornReloadFilter(logging.Filter):
    """
    过滤 uvicorn 热重载时的警告信息
    """
    def filter(self, record):
        message = record.getMessage()
        # 过滤掉热重载相关的警告
        if 'Task was destroyed but it is pending' in message:
            return False
        if 'coroutine' in message and 'was never awaited' in message:
            return False
        if 'RuntimeWarning' in str(record.levelname) and 'coroutine' in message:
            return False
        return True


# 创建日志目录
log_dir = BASE_DIR / 'logs'
os.makedirs(log_dir, exist_ok=True)

# 开发环境：只使用控制台日志，避免 Windows 文件轮转冲突
# 生产环境：可以启用文件日志（通过设置 DEBUG=False 或 USE_FILE_LOGGING=True）
USE_FILE_LOGGING = os.getenv('USE_FILE_LOGGING', 'False') == 'True' and not DEBUG

# 根据环境决定使用哪些 handlers
if USE_FILE_LOGGING:
    # 生产环境：使用控制台 + 文件日志
    root_handlers = ['console', 'file']
    django_handlers = ['console', 'file']
    asyncio_handlers = ['console', 'file']
    uvicorn_handlers = ['console', 'file']
    uvicorn_error_handlers = ['console', 'file']
else:
    # 开发环境：只使用控制台日志
    root_handlers = ['console']
    django_handlers = ['console']
    asyncio_handlers = ['console']
    uvicorn_handlers = ['console']
    uvicorn_error_handlers = ['console']

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'filters': {
        'ignore_uvicorn_reload_warnings': {
            '()': 'config.settings.IgnoreUvicornReloadFilter',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'config.settings.SafeRotatingFileHandler',
            'filename': str(log_dir / 'django.log'),
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 5,
            'formatter': 'verbose',
            'encoding': 'utf-8',
            'filters': ['ignore_uvicorn_reload_warnings'],
        },
        'console': {
            'level': 'DEBUG',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
            'stream': sys.stdout,
            'filters': ['ignore_uvicorn_reload_warnings'],
        },
    },
    'root': {
        'handlers': root_handlers,
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': django_handlers,
            'level': 'INFO',
            'propagate': False,
        },
        'django.server': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'asyncio': {
            'handlers': asyncio_handlers,
            'level': 'WARNING',
            'propagate': False,
        },
        'uvicorn': {
            'handlers': uvicorn_handlers,
            'level': 'INFO',
            'propagate': False,
        },
        'uvicorn.error': {
            'handlers': uvicorn_error_handlers,
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# AI服务配置
# 内部服务认证密钥（用于Django与AI服务之间的认证）
AI_SERVICE_SECRET = os.getenv('AI_SERVICE_SECRET', 'your-secret-key-change-in-production')

AI_SERVICES = {
    # 注意：basic_extract 已集成到 Django 中，不再需要独立服务
    # 如需使用独立服务，取消下面的注释
    # 'basic_extract': {
    #     'url': os.getenv('AI_SERVICE_BASIC_URL', 'http://localhost:8001'),
    #     'timeout': 600,
    #     'secret': os.getenv('AI_SERVICE_BASIC_SECRET', AI_SERVICE_SECRET),
    # },
    'premium_extract': {
        'url': os.getenv('AI_SERVICE_PREMIUM_URL', 'http://localhost:8002'),
        'timeout': 600,
        'secret': os.getenv('AI_SERVICE_PREMIUM_SECRET', AI_SERVICE_SECRET),
    },
    'enhanced_extract': {
        'url': os.getenv('AI_SERVICE_ENHANCED_URL', 'http://localhost:8003'),
        'timeout': 600,
        'secret': os.getenv('AI_SERVICE_ENHANCED_SECRET', AI_SERVICE_SECRET),
    },
    'seamless': {
        'url': os.getenv('AI_SERVICE_SEAMLESS_URL', 'http://localhost:8004'),
        'timeout': 600,
        'secret': os.getenv('AI_SERVICE_SEAMLESS_SECRET', AI_SERVICE_SECRET),
    },
    'vectorize': {
        'url': os.getenv('AI_SERVICE_VECTORIZE_URL', 'https://a8.zifeiyuai.top:2345'),
        'timeout': 1000,
        'secret': os.getenv('AI_SERVICE_VECTORIZE_SECRET', AI_SERVICE_SECRET),
    },
    'repaint': {
        'url': os.getenv('AI_SERVICE_REPAINT_URL', 'https://a1.zifeiyuai.top:2345'),
        'timeout': 1200,  # 20分钟超时，适应高清重绘的较长处理时间
        'secret': os.getenv('AI_SERVICE_REPAINT_SECRET', AI_SERVICE_SECRET),
    },
    'gemini_native': {
        'url': os.getenv('GEMINI_NATIVE_URL', ''),
        'api_key': os.getenv('GEMINI_NATIVE_API_KEY', ''),
        'timeout': 120,
    },
}

# API 密钥配置（用于直接调用 AI API）
AI_API_CONFIG = {
    # Vision/进阶版AI提取配置（兼容旧的BANANA环境变量）
    'premium_api_key': os.getenv('PREMIUM_API_KEY') or os.getenv('BANANA_API_KEY'),
    'premium_api_url': os.getenv('PREMIUM_API_URL') or os.getenv('BANANA_API_URL'),
    'premium_model': os.getenv('PREMIUM_MODEL') or os.getenv('BANANA_MODEL', 'vision-2.5-flash-image'),

    # 基础版AI提取配置（使用 AI_SERVICE_BASIC_SECRET）
    'basic_api_key': os.getenv('AI_SERVICE_BASIC_KEY', ''),
    'basic_api_url': os.getenv('AI_SERVICE_BASIC_URL', ''),
    'basic_model': os.getenv('BASIC_MODEL', 'gpt-4o-image'),

    # Sora Image 模型配置（用于普通版AI提取）
    'sora_model': os.getenv('SORA_MODEL', 'sora_image'),
    
    # RunningHub 工作流配置（增强版和接回位）
    'runninghub_token': os.getenv('RUNNINGHUB_TOKEN', ''),
    'runninghub_workflow_extract': os.getenv('RUNNINGHUB_WORKFLOW_EXTRACT', '1982145274728587266'),
    'runninghub_workflow_seamless': os.getenv('RUNNINGHUB_WORKFLOW_SEAMLESS', '1982673750778880002'),
}

# AI 并发限制配置：最多允许多少个 AI 工作流同时占用外部服务
AI_CONCURRENCY_LIMIT = {
    'max_active': int(os.getenv('AI_MAX_ACTIVE_SLOTS', 2)),
    # 需要参与限流的任务类型（使用 AITask 的 TASK_TYPE_* 常量值）
    'task_types': (
        'EXTRACT_ENHANCED',
        'SEAMLESS',
    ),
    # 针对特定任务类型的独立并发限制
    'per_task_limits': {
        'VECTORIZE': int(os.getenv('AI_VECTORIZE_MAX_ACTIVE', 1)),
        'REPAINT': int(os.getenv('AI_REPAINT_MAX_ACTIVE', 1)),
    },
}

# 积分配置
SCORE_COSTS = {
    'EXTRACT': {
        1: int(os.getenv('COST_EXTRACT_1', 3)),
        2: int(os.getenv('COST_EXTRACT_2', 5)),
    },
    'PREMIUM_EXTRACT': {
        1: int(os.getenv('COST_PREMIUM_1', 2)),
        2: int(os.getenv('COST_PREMIUM_2', 4)),
        4: int(os.getenv('COST_PREMIUM_4', 7)),
    },
    'ADVANCED_EXTRACT': {
        1: int(os.getenv('COST_ADVANCED_1', 7)),
        2: int(os.getenv('COST_ADVANCED_2', 12)),
        4: int(os.getenv('COST_ADVANCED_4', 20)),
    },
    'WORKFLOW_EXTRACT': int(os.getenv('COST_WORKFLOW', 10)),
    'WORKFLOW_SEAMLESS': int(os.getenv('COST_SEAMLESS', 5)),
    'VECTORIZE': int(os.getenv('COST_VECTORIZE', 15)),
    'REPAINT': int(os.getenv('COST_REPAINT', 20)),
}

# 支付配置（虎皮椒）
HUPIJIAO_CONFIG = {
    'appid': os.getenv('HUPIJIAO_APPID', ''),
    'app_secret': os.getenv('HUPIJIAO_APP_SECRET', ''),
    'api_url': os.getenv('HUPIJIAO_API_URL', 'https://api.xunhupay.com/payment/do.html'),
    'notify_url': os.getenv('HUPIJIAO_NOTIFY_URL', 'http://localhost:8000/api/payments/notify/'),
    'return_url': os.getenv('HUPIJIAO_RETURN_URL', 'http://localhost:5173/payment/success'),
    'callback_url': os.getenv('HUPIJIAO_CALLBACK_URL', 'http://localhost:5173/payment/failed'),
    'referer': os.getenv('HUPIJIAO_REFERER', 'http://localhost:5173/'),
}

# 充值套餐配置
RECHARGE_PACKAGES = {
    'p0': {'name': '测试套餐', 'price': 0.01, 'score': 10},
    'p1': {'name': '充值套餐1', 'price': 10, 'score': 100},
    'p2': {'name': '充值套餐2', 'price': 50, 'score': 500},
    'p3': {'name': '充值套餐3', 'price': 100, 'score': 1100},
    'p4': {'name': '充值套餐4', 'price': 200, 'score': 2400},
    'p5': {'name': '充值套餐5', 'price': 500, 'score': 6500},
    'p6': {'name': '充值套餐6', 'price': 1000, 'score': 14000},
    'p7': {'name': '尊享套餐7', 'price': 2000, 'score': 30000},
    'p8': {'name': '尊享套餐8', 'price': 5000, 'score': 85000},
    'p9': {'name': '至尊套餐9', 'price': 10000, 'score': 195000},
}

# 文件存储路径
# 使用项目根目录，如果没有设置环境变量
if os.getenv('FILE_STORAGE_BASE'):
    FILE_STORAGE_BASE = os.getenv('FILE_STORAGE_BASE')
else:
    # 默认使用项目根目录（backend/config/../ 即项目根目录）
    FILE_STORAGE_BASE = str(BASE_DIR.parent)
FILE_PATHS = {
    'repaint': os.path.join(FILE_STORAGE_BASE, 'z0'),
    'vectorize': os.path.join(FILE_STORAGE_BASE, 'z2'),
    'extract': os.path.join(FILE_STORAGE_BASE, 'z3'),
    'enhanced': os.path.join(FILE_STORAGE_BASE, 'z7'),
    'seamless': os.path.join(FILE_STORAGE_BASE, 'z9'),
    'premium': os.path.join(FILE_STORAGE_BASE, 'out_SwiftAI'),
    'extract_advanced': os.path.join(FILE_STORAGE_BASE, 'out_GeminiAdvanced'),
    'uploads_extract': os.path.join(FILE_STORAGE_BASE, 'uploads_extract'),
    'uploads_premium': os.path.join(FILE_STORAGE_BASE, 'uploads_SwiftAI'),
    'uploads_enhanced': os.path.join(FILE_STORAGE_BASE, 'uploads_EnhancedAI'),
    'uploads_seamless': os.path.join(FILE_STORAGE_BASE, 'uploads_seamlessAI'),
    'uploads_vectorize': os.path.join(FILE_STORAGE_BASE, 'uploads_vectorize'),
    'uploads_repaint': os.path.join(FILE_STORAGE_BASE, 'AI', 'uploads_repaint'),
    'uploads_extract_advanced': os.path.join(FILE_STORAGE_BASE, 'uploads_GeminiAdvanced'),
}

# 安全配置
SECURITY_CONFIG = {
    'SIGNATURE_SECRET': os.getenv('SIGNATURE_SECRET', 'change-this-secret-key'),
    'SIGNATURE_TTL': 300,  # 5分钟
    'RATE_LIMIT_ENABLED': False,
    'RATE_LIMIT_PER_MINUTE': 100,
    'RATE_LIMIT_PER_HOUR': 1000,
    'ALLOW_ZERO_COST_DEDUCTION': os.getenv('ALLOW_ZERO_COST_DEDUCTION', 'False') == 'True',
}

# 作品分成配置
WORK_SPLIT_RATIO = {
    'creator': float(os.getenv('WORK_SPLIT_CREATOR', 0.7)),  # 创作者70%
    'platform': float(os.getenv('WORK_SPLIT_PLATFORM', 0.3)),  # 平台30%
}

# 用户认证配置
USER_AUTH_CONFIG = {
    # 邮箱验证配置
    'EMAIL_VERIFICATION_REQUIRED': os.getenv('EMAIL_VERIFICATION_REQUIRED', 'True') == 'True',  # 注册时是否需要邮箱验证
    'EMAIL_OTP_EXPIRY_MINUTES': int(os.getenv('EMAIL_OTP_EXPIRY_MINUTES', 10)),  # 邮箱验证码有效期（分钟）
    # 手机号配置
    'PHONE_REQUIRED': False,  # 注册时手机号是否为必填项
    'PHONE_VERIFICATION_REQUIRED': False,  # 注册时是否需要手机号验证
}

# 图形验证码配置
CAPTCHA_CONFIG = {
    'EXPIRY_SECONDS': int(os.getenv('CAPTCHA_EXPIRY_SECONDS', 180)),  # 验证码有效期（秒）
    'LENGTH': int(os.getenv('CAPTCHA_LENGTH', 4)),  # 验证码长度
    'IMAGE_WIDTH': int(os.getenv('CAPTCHA_IMAGE_WIDTH', 120)),
    'IMAGE_HEIGHT': int(os.getenv('CAPTCHA_IMAGE_HEIGHT', 40)),
}

# 邮件配置（QQ邮箱SMTP）
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.qq.com')  # QQ邮箱SMTP服务器
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))  # QQ邮箱SMTP端口（587为TLS，465为SSL）
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True') == 'True'  # 使用TLS加密
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'False') == 'True'  # 如果使用465端口，需要设置为True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '964023162@qq.com')  # 发送邮件的邮箱
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', 'uoergwjgdylcbdcg')  # 邮箱授权码
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER)  # 默认发件人
SERVER_EMAIL = EMAIL_HOST_USER  # 服务器邮件地址

# API文档配置 (drf-spectacular)
SPECTACULAR_SETTINGS = {
    'TITLE': '子非鱼AI平台 API 文档',
    'DESCRIPTION': '子非鱼AI平台接口文档，支持在线测试。\n\n## 认证说明\n\n1. 大部分接口需要 JWT Token 认证\n2. 在 Swagger UI 右上角点击 "Authorize" 按钮\n3. 输入格式：`Bearer <your_access_token>`\n4. 或者直接输入 token（会自动添加 Bearer 前缀）\n5. 登录接口会返回 access 和 refresh token',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'COMPONENT_SPLIT_REQUEST': True,
    'SCHEMA_PATH_PREFIX': '/api/',
    'AUTHENTICATION_WHITELIST': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'SWAGGER_UI_SETTINGS': {
        'deepLinking': True,
        'persistAuthorization': True,  # 保持认证状态
        'displayOperationId': False,
        'filter': True,
        'tagsSorter': 'alpha',
        'operationsSorter': 'alpha',
        'defaultModelsExpandDepth': 1,
        'defaultModelExpandDepth': 1,
    },
    'SWAGGER_UI_FAVICON_HREF': '/static/favicon.ico',
    'REDOC_UI_SETTINGS': {
        'hideDownloadButton': False,
        'hideHostname': False,
        'hideSingleRequestSample': False,
        'expandResponses': '200,201',
        'pathInMiddlePanel': True,
        'nativeScrollbars': False,
        'requiredPropsFirst': True,
        'sortPropsAlphabetically': True,
    },
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'http',
            'scheme': 'bearer',
            'bearerFormat': 'JWT',
        }
    },
}

