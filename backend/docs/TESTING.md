# 子非鱼AI平台 - 测试文档

## 📋 目录

- [测试环境准备](#测试环境准备)
- [运行测试](#运行测试)
- [测试用例说明](#测试用例说明)
- [API测试用例](#api测试用例)
- [功能测试清单](#功能测试清单)

---

## 测试环境准备

### 1. 安装测试依赖

```bash
pip install -r requirements.txt
```

### 2. 配置测试数据库

测试会自动创建独立的测试数据库，无需手动配置。

### 3. 运行所有测试

```bash
# 运行所有测试
python manage.py test

# 运行特定应用的测试
python manage.py test apps.users
python manage.py test apps.scores
python manage.py test apps.payments
python manage.py test apps.ai
python manage.py test apps.works
python manage.py test apps.transactions
python manage.py test apps.chat
python manage.py test apps.ads

# 运行特定测试类
python manage.py test apps.users.tests.UserAuthTestCase

# 运行特定测试方法
python manage.py test apps.users.tests.UserAuthTestCase.test_user_register

# 详细输出
python manage.py test --verbosity=2

# 保留测试数据库（加快测试速度）
python manage.py test --keepdb

# 并行运行测试（多核CPU）
python manage.py test --parallel
```

---

## 运行测试

### 快速测试命令

```bash
# 运行所有测试并显示覆盖率
python manage.py test --verbosity=2

# 只运行失败的测试
python manage.py test --failfast

# 运行测试并生成报告
python manage.py test --verbosity=2 > test_results.txt
```

---

## 测试用例说明

### 测试文件结构

```
apps/
├── users/
│   └── tests.py          # 用户认证测试
├── scores/
│   └── tests.py          # 积分系统测试
├── payments/
│   └── tests.py          # 支付系统测试
├── ai/
│   └── tests.py          # AI功能测试
├── works/
│   └── tests.py          # 作品系统测试
├── transactions/
│   └── tests.py          # 交易系统测试
├── chat/
│   └── tests.py          # 聊天系统测试
└── ads/
    └── tests.py          # 广告系统测试
```

---

## API测试用例

### 1. 用户认证模块 (`/api/auth/`)

#### 1.1 用户注册
- **接口**: `POST /api/auth/register/`
- **测试用例**:
  - ✅ 正常注册（用户名+密码）
  - ✅ 手机号注册（需要OTP）
  - ✅ 邮箱注册（需要OTP）
  - ✅ 用户名重复注册
  - ✅ 手机号重复注册
  - ✅ 邮箱重复注册
  - ✅ 密码不一致
  - ✅ 密码长度不足
  - ✅ OTP验证码错误
  - ✅ OTP验证码过期

#### 1.2 用户登录
- **接口**: `POST /api/auth/login/`
- **测试用例**:
  - ✅ 用户名登录成功
  - ✅ 手机号登录成功
  - ✅ 邮箱登录成功
  - ✅ 密码错误
  - ✅ 用户不存在
  - ✅ 账户被禁用

#### 1.3 用户登出
- **接口**: `POST /api/auth/logout/`
- **测试用例**:
  - ✅ 正常登出
  - ✅ 清除Cookie

#### 1.4 获取用户信息
- **接口**: `GET /api/auth/user-info/`
- **测试用例**:
  - ✅ 已登录用户获取信息
  - ✅ 未登录用户访问（401）

#### 1.5 发送OTP验证码
- **接口**: `POST /api/auth/send-otp/`
- **测试用例**:
  - ✅ 发送手机号验证码
  - ✅ 发送邮箱验证码
  - ✅ 手机号格式错误
  - ✅ 邮箱格式错误

#### 1.6 修改密码
- **接口**: `POST /api/auth/change-password/`
- **测试用例**:
  - ✅ 正常修改密码
  - ✅ 原密码错误
  - ✅ 新密码不一致
  - ✅ 新密码长度不足

#### 1.7 重置密码
- **接口**: `POST /api/auth/reset-password/`
- **测试用例**:
  - ✅ 正常重置密码
  - ✅ OTP验证码错误
  - ✅ 用户不存在

#### 1.8 刷新Token
- **接口**: `POST /api/auth/refresh-token/`
- **测试用例**:
  - ✅ 正常刷新Token
  - ✅ Refresh Token无效

---

### 2. 积分系统模块 (`/api/scores/`)

#### 2.1 查询积分历史
- **接口**: `GET /api/scores/history/`
- **测试用例**:
  - ✅ 查询自己的积分历史
  - ✅ 管理员查询指定用户历史
  - ✅ 按功能类型筛选
  - ✅ 按时间范围筛选
  - ✅ 分页查询

#### 2.2 查询积分摘要
- **接口**: `GET /api/scores/summary/`
- **测试用例**:
  - ✅ 获取当前积分
  - ✅ 获取总增加积分
  - ✅ 获取总扣除积分
  - ✅ 获取今日积分变动

#### 2.3 查询积分详情
- **接口**: `GET /api/scores/details/`
- **测试用例**:
  - ✅ 按功能类型统计

#### 2.4 扣除积分
- **接口**: `POST /api/scores/deduct/`
- **测试用例**:
  - ✅ 正常扣除积分
  - ✅ 积分不足
  - ✅ 允许零余额扣除

#### 2.5 增加积分（管理员）
- **接口**: `POST /api/scores/add/`
- **测试用例**:
  - ✅ 管理员增加积分
  - ✅ 普通用户无权限

---

### 3. 支付系统模块 (`/api/payments/`)

#### 3.1 获取充值套餐
- **接口**: `GET /api/payments/packages/`
- **测试用例**:
  - ✅ 获取所有套餐列表

#### 3.2 创建支付订单
- **接口**: `POST /api/payments/create/`
- **测试用例**:
  - ✅ 创建微信支付订单
  - ✅ 创建支付宝支付订单
  - ✅ 无效套餐ID
  - ✅ 未登录用户

#### 3.3 支付回调
- **接口**: `POST /api/payments/notify/`
- **测试用例**:
  - ✅ 支付成功回调
  - ✅ 签名验证失败
  - ✅ 订单不存在
  - ✅ 订单已处理（幂等性）

#### 3.4 查询订单状态
- **接口**: `GET /api/payments/status/{order_id}/`
- **测试用例**:
  - ✅ 查询自己的订单
  - ✅ 查询他人订单（403）
  - ✅ 订单不存在（404）

---

### 4. AI功能模块 (`/api/ai/`)

#### 4.1 普通版AI提取
- **接口**: `POST /api/ai/extract-basic/`
- **测试用例**:
  - ✅ 正常提取（积分充足）
  - ✅ 积分不足
  - ✅ 未上传图片
  - ✅ 图片格式错误

#### 4.2 进阶版AI提取
- **接口**: `POST /api/ai/extract-premium/`
- **测试用例**:
  - ✅ 生成1张（积分充足）
  - ✅ 生成2张（积分充足）
  - ✅ 生成4张（积分充足）
  - ✅ 生成数量错误
  - ✅ 积分不足

#### 4.3 增强版AI提取
- **接口**: `POST /api/ai/extract-enhanced/`
- **测试用例**:
  - ✅ 正常提取
  - ✅ 积分不足

#### 4.4 AI接回位
- **接口**: `POST /api/ai/seamless/`
- **测试用例**:
  - ✅ 正常接回位
  - ✅ 积分不足（允许零余额）

#### 4.5 AI矢量化
- **接口**: `POST /api/ai/vectorize/`
- **测试用例**:
  - ✅ 正常矢量化
  - ✅ 积分不足

#### 4.6 AI重绘
- **接口**: `POST /api/ai/repaint/`
- **测试用例**:
  - ✅ 正常重绘
  - ✅ 积分不足

---

### 5. 作品系统模块 (`/api/works/`)

#### 5.1 作品列表
- **接口**: `GET /api/works/`
- **测试用例**:
  - ✅ 获取公开作品列表
  - ✅ 按分类筛选
  - ✅ 按AI类型筛选
  - ✅ 搜索作品
  - ✅ 按价格筛选
  - ✅ 排序功能

#### 5.2 创建作品
- **接口**: `POST /api/works/`
- **测试用例**:
  - ✅ 正常创建作品
  - ✅ 未登录用户（401）
  - ✅ 必填字段缺失
  - ✅ 价格超出范围

#### 5.3 作品详情
- **接口**: `GET /api/works/{id}/`
- **测试用例**:
  - ✅ 查看公开作品
  - ✅ 查看自己的私密作品
  - ✅ 查看他人私密作品（403）
  - ✅ 查看未审核作品（403）
  - ✅ 查看被屏蔽作品（403）
  - ✅ 增加浏览量

#### 5.4 更新作品
- **接口**: `PUT /api/works/{id}/`
- **测试用例**:
  - ✅ 作者更新作品
  - ✅ 他人更新作品（403）

#### 5.5 删除作品
- **接口**: `DELETE /api/works/{id}/`
- **测试用例**:
  - ✅ 作者删除作品
  - ✅ 他人删除作品（403）

#### 5.6 点赞/取消点赞
- **接口**: `POST /api/works/{id}/like/`
- **测试用例**:
  - ✅ 点赞作品
  - ✅ 取消点赞
  - ✅ 重复点赞（幂等性）
  - ✅ 点赞被屏蔽作品（400）

#### 5.7 收藏/取消收藏
- **接口**: `POST /api/works/{id}/favorite/`
- **测试用例**:
  - ✅ 收藏作品
  - ✅ 取消收藏
  - ✅ 重复收藏（幂等性）

#### 5.8 下载作品
- **接口**: `POST /api/works/{id}/download/`
- **测试用例**:
  - ✅ 下载免费作品
  - ✅ 下载已购买作品
  - ✅ 下载未购买作品（403）
  - ✅ 下载Token过期

---

### 6. 交易系统模块 (`/api/transactions/`)

#### 6.1 购买作品
- **接口**: `POST /api/transactions/purchase/`
- **测试用例**:
  - ✅ 购买付费作品（积分充足）
  - ✅ 购买免费作品
  - ✅ 积分不足
  - ✅ 购买自己的作品（400）
  - ✅ 购买未上架作品（400）
  - ✅ 重复购买（幂等性）
  - ✅ 创作者分成正确
  - ✅ 平台分成正确

#### 6.2 购买历史
- **接口**: `GET /api/transactions/history/`
- **测试用例**:
  - ✅ 查询自己的购买历史
  - ✅ 分页查询

#### 6.3 查询购买状态
- **接口**: `GET /api/transactions/status/{work_id}/`
- **测试用例**:
  - ✅ 查询已购买状态
  - ✅ 查询未购买状态

#### 6.4 创作者收益
- **接口**: `GET /api/transactions/earnings/`
- **测试用例**:
  - ✅ 获取总收益
  - ✅ 获取今日收益
  - ✅ 获取本月收益
  - ✅ 获取月度图表数据
  - ✅ 获取热门作品排行

---

### 7. 聊天系统模块 (`/api/chat/`)

#### 7.1 聊天室列表
- **接口**: `GET /api/chat/rooms/`
- **测试用例**:
  - ✅ 获取活跃聊天室列表
  - ✅ 未登录用户（401）

#### 7.2 聊天消息列表
- **接口**: `GET /api/chat/rooms/{id}/messages/`
- **测试用例**:
  - ✅ 获取聊天室消息
  - ✅ 限制消息数量
  - ✅ 聊天室不存在（404）

#### 7.3 发送消息
- **接口**: `POST /api/chat/rooms/{id}/send/`
- **测试用例**:
  - ✅ 发送文本消息
  - ✅ 消息内容为空（400）
  - ✅ 消息内容过长（400）
  - ✅ 聊天室不存在（404）

#### 7.4 WebSocket连接
- **接口**: `WS /ws/chat/{room_id}/`
- **测试用例**:
  - ✅ 正常连接
  - ✅ 聊天室不存在（关闭连接）
  - ✅ 未登录用户发送消息（错误提示）
  - ✅ 实时接收消息

---

### 8. 广告系统模块 (`/api/ads/`)

#### 8.1 广告列表
- **接口**: `GET /api/ads/list/`
- **测试用例**:
  - ✅ 获取所有活跃广告
  - ✅ 按位置筛选
  - ✅ 限制数量
  - ✅ 增加曝光量

#### 8.2 广告点击
- **接口**: `GET /api/ads/{id}/click/`
- **测试用例**:
  - ✅ 点击广告
  - ✅ 增加点击量
  - ✅ 更新最后点击时间

#### 8.3 管理员广告管理
- **接口**: `GET/POST /api/ads/admin/`
- **测试用例**:
  - ✅ 管理员创建广告
  - ✅ 管理员更新广告
  - ✅ 管理员删除广告
  - ✅ 普通用户无权限（403）

---

## 功能测试清单

### ✅ 用户认证功能
- [ ] 用户注册（用户名/手机号/邮箱）
- [ ] 用户登录（多种方式）
- [ ] 用户登出
- [ ] 获取用户信息
- [ ] OTP验证码发送
- [ ] 修改密码
- [ ] 重置密码
- [ ] Token刷新

### ✅ 积分系统功能
- [ ] 积分查询（历史/摘要/详情）
- [ ] 积分扣除
- [ ] 积分增加（管理员）
- [ ] 积分审计记录

### ✅ 支付系统功能
- [ ] 获取充值套餐
- [ ] 创建支付订单
- [ ] 支付回调处理
- [ ] 订单状态查询
- [ ] 自动充值积分

### ✅ AI功能
- [ ] 普通版AI提取
- [ ] 进阶版AI提取（1/2/4张）
- [ ] 增强版AI提取
- [ ] AI接回位
- [ ] AI矢量化
- [ ] AI重绘
- [ ] 积分自动扣除

### ✅ 作品系统功能
- [ ] 作品发布
- [ ] 作品列表（筛选/搜索/排序）
- [ ] 作品详情
- [ ] 作品更新/删除
- [ ] 作品点赞/收藏
- [ ] 作品购买
- [ ] 作品下载
- [ ] 作品审核（管理员）

### ✅ 交易系统功能
- [ ] 购买作品
- [ ] 购买历史查询
- [ ] 购买状态查询
- [ ] 创作者收益统计
- [ ] 分成计算（70%/30%）

### ✅ 聊天系统功能
- [ ] 聊天室列表
- [ ] 消息历史查询
- [ ] 发送消息（HTTP）
- [ ] WebSocket实时聊天
- [ ] 消息广播

### ✅ 广告系统功能
- [ ] 广告列表（前台）
- [ ] 广告点击统计
- [ ] 广告管理（后台）
- [ ] 广告曝光统计

### ✅ 安全功能
- [ ] JWT认证
- [ ] Cookie认证
- [ ] 接口签名验证
- [ ] 防重放攻击
- [ ] 限流保护
- [ ] CORS配置

### ✅ 中间件功能
- [ ] 认证中间件
- [ ] 限流中间件
- [ ] 安全中间件

---

## 测试数据准备

### 测试用户
- **普通用户**: `testuser` / `password123`
- **管理员**: `admin` / `admin123`
- **创作者**: `creator` / `password123`

### 测试作品
- 免费作品（ID: 1）
- 付费作品（ID: 2, 价格: 100积分）
- 私密作品（ID: 3）
- 待审核作品（ID: 4）

### 测试订单
- 待支付订单
- 已支付订单
- 支付失败订单

---

## 测试覆盖率目标

- **单元测试覆盖率**: ≥ 80%
- **API测试覆盖率**: ≥ 90%
- **集成测试覆盖率**: ≥ 70%

---

## 持续集成

### GitHub Actions 示例

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          python manage.py test --verbosity=2
```

---

## 注意事项

1. **测试数据库**: 测试会自动创建独立的测试数据库，测试结束后会自动销毁
2. **文件上传**: AI功能测试需要模拟文件上传，使用 `SimpleUploadedFile`
3. **外部服务**: AI服务测试需要Mock外部API调用
4. **支付回调**: 支付回调测试需要模拟虎皮椒支付签名
5. **WebSocket**: 聊天WebSocket测试需要使用 `ChannelsTestCase`
6. **并发测试**: 某些测试可能需要考虑并发场景

---

## 问题反馈

如发现测试用例问题，请提交Issue或联系开发团队。

---

**最后更新**: 2024年
**维护者**: 开发团队



