# 子非鱼 AI 平台

> 一个功能强大的 AI 图像处理 Web 应用平台

[![Django](https://img.shields.io/badge/Django-4.2.16-green.svg)](https://www.djangoproject.com/)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.3.4-brightgreen.svg)](https://vuejs.org/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)](https://www.mysql.com/)

## 📋 项目简介

子非鱼 AI 平台是一个基于 Django + Vue.js 的前后端分离架构的 AI 图像处理 Web 应用。平台提供多种 AI 图像处理功能，包括图像提取、提纯、修复、矢量化、重绘等，并集成了积分系统、支付系统、作品分享、实时聊天等功能。

### ✨ 核心特性

- 🤖 **6 大 AI 图像处理功能**：普通版提取、进阶版提取、增强版提取、AI 接回位、AI 矢量化、AI 重绘
- 💰 **积分系统**：完整的积分充值和消费体系
- 💳 **支付系统**：集成虎皮椒支付，支持在线充值
- 🎨 **作品系统**：用户作品发布、展示、点赞、收藏
- 💬 **实时聊天**：基于 WebSocket 的私聊和群聊功能
- 📊 **后台管理**：完整的管理后台，支持用户、作品、广告等管理
- 🔒 **安全机制**：JWT 认证、接口签名、限流、防盗链等
- 🎭 **主题系统**：支持深浅主题切换，玻璃拟态设计

## 🏗️ 技术栈

### 后端技术

- **框架**：Django 4.2.16 + Django REST Framework 3.15.2
- **认证**：JWT (djangorestframework-simplejwt)
- **数据库**：MySQL (mysqlclient 2.2.4)
- **缓存/队列**：Redis (django-redis 5.4.0)
- **实时通信**：Django Channels 4.1.0 + WebSocket
- **异步任务**：Celery 5.3.6
- **API 文档**：drf-spectacular 0.27.2
- **ASGI 服务器**：Uvicorn 0.30.1

### 前端技术

- **框架**：Vue.js 3.3.4 + Vue Router 4.2.5
- **状态管理**：Pinia 2.1.7
- **UI 组件**：Element Plus 2.4.4
- **构建工具**：Vite 5.0.5
- **样式**：Tailwind CSS 3.3.6
- **图表**：ECharts 6.0.0 + vue-echarts
- **HTTP 客户端**：Axios 1.6.2

### AI 服务

- **架构**：独立 Flask 服务（4 个服务，端口 8001-8004）
- **通信方式**：HTTP API 调用

## 📁 项目结构

```
zifeiyu/
├── backend/                 # Django 后端
│   ├── apps/               # 应用模块
│   │   ├── users/         # 用户管理
│   │   ├── scores/        # 积分系统
│   │   ├── payments/      # 支付系统
│   │   ├── ai/            # AI 功能
│   │   ├── works/         # 作品系统
│   │   ├── chat/          # 聊天系统
│   │   ├── ads/           # 广告系统
│   │   ├── transactions/  # 交易系统
│   │   └── admin/         # 后台管理 API
│   ├── config/            # Django 配置
│   ├── middleware/        # 自定义中间件
│   ├── utils/             # 工具函数
│   ├── scripts/           # 脚本文件
│   ├── static/            # 静态文件
│   ├── media/             # 媒体文件
│   └── requirements.txt   # Python 依赖
│
├── frontend/               # 用户前端（Vue.js）
│   ├── src/
│   │   ├── api/          # API 接口
│   │   ├── components/   # 组件
│   │   ├── views/        # 页面视图
│   │   ├── layouts/      # 布局组件
│   │   ├── router/       # 路由配置
│   │   ├── stores/       # Pinia 状态管理
│   │   └── utils/        # 工具函数
│   └── package.json
│
├── admin-frontend/         # 管理员前端（Vue.js）
│   ├── src/
│   │   ├── views/        # 管理页面
│   │   ├── layouts/      # 布局组件
│   │   └── ...
│   └── package.json
│
├── AI/                     # AI 服务目录
│   ├── uploads_extract/   # 上传文件目录
│   └── z3/                # AI 处理结果目录
│
├── .gitignore             # Git 忽略配置
└── README.md              # 项目说明文档
```

## 🚀 快速开始

### 环境要求

- **Python**：3.8 或更高版本
- **Node.js**：16.x 或更高版本
- **MySQL**：8.0 或更高版本
- **Redis**：6.0 或更高版本

### 1. 克隆项目

```bash
git clone <repository-url>
cd zifeiyu
```

### 2. 后端环境配置

#### 2.1 创建虚拟环境

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

#### 2.2 安装依赖

```bash
pip install -r requirements.txt
```

#### 2.3 配置环境变量

在项目根目录创建 `.env` 文件：

```env
# Django 配置
DJANGO_SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# 数据库配置
DB_NAME=zifeiyu
DB_USER=root
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=3306

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# JWT 配置
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ALGORITHM=HS256

# 虎皮椒支付配置
HUPIJIAO_APP_ID=your-app-id
HUPIJIAO_APP_SECRET=your-app-secret

# AI 服务配置
AI_SERVICE_BASE_URL=http://localhost:8001
```

#### 2.4 初始化数据库

```bash
# 创建数据库（MySQL）
mysql -u root -p
CREATE DATABASE zifeiyu CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit

# 执行迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

#### 2.5 启动后端服务

**方式一：使用 ASGI 服务器（推荐，支持 WebSocket）**

```bash
# Windows
start_asgi_server.bat

# Linux/macOS
uvicorn config.asgi:application --host 0.0.0.0 --port 8000 --reload
```

**方式二：使用 Django 开发服务器**

```bash
python manage.py runserver 0.0.0.0:8000
```

#### 2.6 启动 Celery Worker（异步任务）

```bash
# Windows
start_celery_worker.bat

# Linux/macOS
celery -A config worker -l info
```

### 3. 前端环境配置

#### 3.1 安装用户端依赖

```bash
cd frontend
npm install
```

#### 3.2 启动用户端开发服务器

```bash
npm run dev
```

访问：http://localhost:5173

#### 3.3 安装管理员端依赖

```bash
cd admin-frontend
npm install
```

#### 3.4 启动管理员端开发服务器

```bash
npm run dev -- --port 5174
```

访问：http://localhost:5174

### 4. 一键启动（Windows）

项目根目录提供了快速启动脚本：

```bash
# 启动前后端（需要手动配置）
start_frontends.bat  # 启动两个前端服务
```

## 🎯 核心功能模块

### 1. 用户认证系统

- ✅ 用户注册（用户名/手机号/邮箱）
- ✅ 用户登录（JWT Token 认证）
- ✅ 密码管理（修改/重置）
- ✅ 用户信息管理
- ✅ 多设备登录支持

### 2. AI 图像处理功能

- ✅ **普通版提取**：基础图像提取功能
- ✅ **进阶版提取**：增强的图像提取功能
- ✅ **增强版提取**：高级图像提取功能
- ✅ **AI 接回位**：智能图像接回处理
- ✅ **AI 矢量化**：图像矢量化转换
- ✅ **AI 重绘**：智能图像重绘

### 3. 积分系统

- ✅ 积分充值
- ✅ 积分消费（AI 功能使用）
- ✅ 积分历史记录
- ✅ 积分余额查询
- ✅ 积分交易审计

### 4. 支付系统

- ✅ 虎皮椒支付集成
- ✅ 订单管理
- ✅ 支付回调处理
- ✅ 支付状态查询

### 5. 作品系统

- ✅ 作品发布
- ✅ 作品展示
- ✅ 作品点赞/收藏
- ✅ 作品购买（积分）
- ✅ 作品审核（后台）
- ✅ 分账系统

### 6. 实时聊天系统

- ✅ 私聊功能
- ✅ 群聊功能
- ✅ WebSocket 实时通信
- ✅ 消息历史记录
- ✅ 聊天室管理

### 7. 广告系统

- ✅ 首页广告展示
- ✅ 广告点击统计
- ✅ 后台广告管理
- ✅ 广告轮播

### 8. 后台管理系统

- ✅ 用户管理
- ✅ 作品管理/审核
- ✅ 积分管理
- ✅ 广告管理
- ✅ 数据统计
- ✅ 系统配置

## 🔧 配置说明

### 数据库配置

在 `.env` 文件中配置 MySQL 数据库连接信息。

### Redis 配置

确保 Redis 服务已启动，并在 `.env` 文件中配置连接信息。

### AI 服务配置

AI 服务为独立的 Flask 服务，需要单独启动。配置 AI 服务的访问地址：

```env
AI_SERVICE_BASE_URL=http://localhost:8001
```

### 支付配置

在 `.env` 文件中配置虎皮椒支付的 App ID 和 App Secret。

## 📚 API 文档

启动后端服务后，访问 API 文档：

```
http://localhost:8000/api/schema/swagger-ui/
```

或使用 ReDoc 格式：

```
http://localhost:8000/api/schema/redoc/
```

## 🛠️ 开发指南

### 后端开发

1. **创建新的应用**

```bash
python manage.py startapp apps/your_app
```

2. **创建数据迁移**

```bash
python manage.py makemigrations
python manage.py migrate
```

3. **运行测试**

```bash
python manage.py test
```

### 前端开发

1. **开发模式**

```bash
cd frontend
npm run dev
```

2. **构建生产版本**

```bash
npm run build
```

3. **预览生产构建**

```bash
npm run preview
```

## 📝 常用脚本

### 后端脚本

```bash
# 创建管理员用户
python manage.py shell
>>> from apps.users.models import User
>>> User.objects.create_superuser('admin', 'admin@example.com', 'password')

# 或使用提供的脚本
python scripts/create_admin.py

# 运行测试
python run_tests.py
```

### 前端脚本

```bash
# 用户端
cd frontend
npm run dev          # 开发模式
npm run build        # 构建生产版本
npm run preview      # 预览生产构建

# 管理员端
cd admin-frontend
npm run dev          # 开发模式
npm run build        # 构建生产版本
```

## 🚢 部署说明

### 生产环境部署

1. **修改环境变量**

将 `.env` 文件中的 `DEBUG=False`，并配置生产环境的相关参数。

2. **收集静态文件**

```bash
python manage.py collectstatic --noinput
```

3. **使用 Gunicorn 或 Uvicorn**

```bash
# 使用 Uvicorn（推荐，支持 WebSocket）
uvicorn config.asgi:application --host 0.0.0.0 --port 8000 --workers 4

# 或使用 Gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

4. **配置 Nginx**

配置 Nginx 反向代理，将请求转发到 Django 后端和前端静态文件。

5. **启动 Celery Worker**

```bash
celery -A config worker -l info --pool=prefork --concurrency=4
```

6. **启动 Celery Beat（定时任务）**

```bash
celery -A config beat -l info
```

## 🔒 安全注意事项

1. **环境变量**：生产环境务必修改 `DJANGO_SECRET_KEY` 和其他敏感配置
2. **数据库密码**：使用强密码，不要使用默认密码
3. **HTTPS**：生产环境务必启用 HTTPS
4. **CORS**：配置正确的 CORS 允许源
5. **ALLOWED_HOSTS**：限制允许的主机

## ❓ 常见问题

### 1. Redis 连接失败

确保 Redis 服务已启动：

```bash
# Windows
redis-server

# Linux
sudo systemctl start redis

# 检查 Redis 状态
redis-cli ping
```

### 2. MySQL 连接失败

检查 MySQL 服务是否启动，以及 `.env` 文件中的数据库配置是否正确。

### 3. WebSocket 无法连接

确保使用 ASGI 服务器（Uvicorn）启动后端服务，而不是 Django 开发服务器。

### 4. Celery Worker 无法启动

确保 Redis 服务已启动，并且 Celery 配置正确。

### 5. 前端 API 请求失败

检查后端服务是否启动，以及前端的 API 基础 URL 配置是否正确。

## 📄 许可证

[添加许可证信息]

## 👥 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

[添加联系方式]

---

**子非鱼 AI 平台** - 让 AI 图像处理更简单、更高效 🚀
