# 子非鱼AI平台 - 管理后台

独立的管理后台前端项目，用于管理平台内容。

## 功能

- 作品审核：审核、驳回、屏蔽用户提交的作品
- 广告管理：管理首页和作品页的广告展示

## 技术栈

- Vue 3
- Vue Router 4
- Pinia
- Element Plus
- Tailwind CSS
- Vite

## 开发

```bash
# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build
```

## 配置

管理后台运行在 `http://localhost:5174`，API 代理到 `http://localhost:8000/api`。

如需修改，请编辑 `vite.config.js`。

## 登录

管理员需要使用具有 `is_staff=True` 的用户账号登录。

