# 管理员API文档

管理员API与前端功能模块API分开，使用 `/api/admin/` 前缀，方便后续维护。

## 权限说明

- **管理员权限**：`is_staff=True` 或 `is_superuser=True` 的用户可以访问管理员API
- **超级管理员权限**：只有 `is_superuser=True` 的用户可以设置其他用户的管理员权限

## API端点

### 用户管理

#### 1. 获取用户列表
```
GET /api/admin/users/
```
**查询参数：**
- `search`: 搜索关键词（用户名/手机号/邮箱）
- `is_active`: 是否激活（true/false）
- `is_staff`: 是否管理员（true/false）

#### 2. 获取用户详情
```
GET /api/admin/users/{username}/
```
返回用户详细信息，包括作品数量和总收益。

#### 3. 更新用户信息
```
PUT /api/admin/users/{username}/
PATCH /api/admin/users/{username}/
```
**请求体：**
```json
{
  "is_active": true,
  "is_staff": false,
  "is_superuser": false,
  "count": 1000
}
```

#### 4. 设置/取消管理员
```
POST /api/admin/users/{username}/set_staff/
```
**请求体：**
```json
{
  "is_staff": true
}
```
**注意：** 只有超级管理员可以执行此操作。

#### 5. 调整用户积分
```
POST /api/admin/users/{username}/adjust_score/
```
**请求体：**
```json
{
  "delta": 100,
  "reason": "管理员手动调整"
}
```
- `delta`: 积分变动量（正数为增加，负数为减少）
- `reason`: 调整原因（可选）

### 作品管理

#### 1. 获取作品列表
```
GET /api/admin/works/
```
**查询参数：**
- `search`: 搜索关键词
- `status`: 审核状态（pending/approved/rejected）
- `is_blocked`: 是否屏蔽（true/false）
- `is_featured`: 是否精选（true/false）

#### 2. 获取作品详情
```
GET /api/admin/works/{id}/
```

#### 3. 审核作品
```
POST /api/admin/works/{id}/review/
```
**请求体：**
```json
{
  "status": "approved",
  "review_comment": "审核通过",
  "reject_reason": ""  // 当status=rejected时必填
}
```

#### 4. 屏蔽/取消屏蔽作品
```
POST /api/admin/works/{id}/block/
```
**请求体：**
```json
{
  "is_blocked": true,
  "block_reason": "违反平台规则"  // 屏蔽时必填
}
```

#### 5. 设置/取消精选
```
POST /api/admin/works/{id}/set_featured/
```
**请求体：**
```json
{
  "is_featured": true
}
```

### 广告管理

#### 1. 获取广告列表
```
GET /api/admin/ads/
```
**查询参数：**
- `position`: 广告位置
- `status`: 广告状态（draft/active/paused）

#### 2. 创建广告
```
POST /api/admin/ads/
```
**请求体：**
```json
{
  "title": "广告标题",
  "description": "广告描述",
  "image_url": "https://example.com/image.jpg",
  "link_url": "https://example.com",
  "position": "home_banner",
  "status": "draft",
  "priority": 0,
  "start_time": "2024-01-01T00:00:00Z",
  "end_time": "2024-12-31T23:59:59Z"
}
```

#### 3. 更新广告
```
PUT /api/admin/ads/{id}/
PATCH /api/admin/ads/{id}/
```

#### 4. 删除广告
```
DELETE /api/admin/ads/{id}/
```

#### 5. 上线/下线广告
```
POST /api/admin/ads/{id}/toggle_status/
```
**请求体：**
```json
{
  "status": "active"  // active 或 paused
}
```

### 统计数据

#### 获取统计数据
```
GET /api/admin/stats/
```
返回平台统计数据：
- 用户统计（总数、活跃数、管理员数）
- 作品统计（总数、待审核、已上架、已屏蔽）
- 广告统计（总数、活跃数）
- 交易统计（总数、总收入）

### 积分审计

#### 获取积分审计记录
```
GET /api/admin/score-audits/
```
**查询参数：**
- `username`: 用户名（可选）
- `feature`: 功能类型（可选）
- `limit`: 返回数量限制（默认100）

### 交易记录

#### 获取交易记录
```
GET /api/admin/transactions/
```
**查询参数：**
- `buyer`: 购买者用户名（可选）
- `creator`: 创作者用户名（可选）
- `status`: 交易状态（可选）
- `limit`: 返回数量限制（默认100）

## 认证

所有管理员API都需要JWT认证。在请求头中添加：
```
Authorization: Bearer {access_token}
```

## 响应格式

所有API响应都遵循统一格式：

**成功响应：**
```json
{
  "success": true,
  "message": "操作成功",
  "data": {...}
}
```

**错误响应：**
```json
{
  "success": false,
  "message": "错误信息",
  "errors": {...}
}
```

