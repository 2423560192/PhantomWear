# 测试快速开始指南

## 🚀 快速运行测试

### 1. 运行所有测试

```bash
# 方式1：使用Django命令
python manage.py test

# 方式2：使用快速脚本
python run_tests.py

# 方式3：详细输出
python manage.py test --verbosity=2
```

### 2. 运行特定模块测试

```bash
# 用户模块
python manage.py test apps.users

# 积分模块
python manage.py test apps.scores

# 支付模块
python manage.py test apps.payments

# AI模块
python manage.py test apps.ai

# 作品模块
python manage.py test apps.works

# 交易模块
python manage.py test apps.transactions

# 聊天模块
python manage.py test apps.chat

# 广告模块
python manage.py test apps.ads
```

### 3. 运行特定测试类

```bash
# 用户认证测试
python manage.py test apps.users.tests.UserAuthTestCase

# 积分系统测试
python manage.py test apps.scores.tests.ScoreSystemTestCase
```

### 4. 运行特定测试方法

```bash
# 测试用户注册
python manage.py test apps.users.tests.UserAuthTestCase.test_user_register_success

# 测试积分扣除
python manage.py test apps.scores.tests.ScoreSystemTestCase.test_deduct_score_success
```

## 📊 测试选项

### 常用选项

```bash
# 详细输出（显示每个测试）
python manage.py test --verbosity=2

# 遇到失败立即停止
python manage.py test --failfast

# 保留测试数据库（加快后续测试）
python manage.py test --keepdb

# 并行运行测试（多核CPU）
python manage.py test --parallel

# 只运行失败的测试
python manage.py test --failed
```

### 输出测试结果到文件

```bash
python manage.py test --verbosity=2 > test_results.txt
```

## 🧪 测试用例覆盖

### 用户认证模块 (apps/users/tests.py)
- ✅ 用户注册（用户名/手机号/邮箱）
- ✅ 用户登录（多种方式）
- ✅ 用户登出
- ✅ 获取用户信息
- ✅ OTP验证码发送
- ✅ 修改密码
- ✅ 重置密码
- ✅ Token刷新

### 积分系统模块 (apps/scores/tests.py)
- ✅ 积分查询（历史/摘要/详情）
- ✅ 积分扣除
- ✅ 积分增加（管理员）
- ✅ 积分审计记录

### 支付系统模块 (apps/payments/tests.py)
- ✅ 获取充值套餐
- ✅ 创建支付订单
- ✅ 支付回调处理
- ✅ 订单状态查询

### AI功能模块 (apps/ai/tests.py)
- ✅ 普通版AI提取
- ✅ 进阶版AI提取
- ✅ 增强版AI提取
- ✅ AI接回位
- ✅ AI矢量化
- ✅ AI重绘

### 作品系统模块 (apps/works/tests.py)
- ✅ 作品发布
- ✅ 作品列表查询
- ✅ 作品详情
- ✅ 作品更新/删除
- ✅ 作品点赞/收藏
- ✅ 作品下载

### 交易系统模块 (apps/transactions/tests.py)
- ✅ 购买作品
- ✅ 购买历史查询
- ✅ 购买状态查询
- ✅ 创作者收益统计

### 聊天系统模块 (apps/chat/tests.py)
- ✅ 聊天室列表
- ✅ 消息历史查询
- ✅ 发送消息
- ✅ 消息序列化

### 广告系统模块 (apps/ads/tests.py)
- ✅ 广告列表（前台）
- ✅ 广告点击统计
- ✅ 广告管理（后台）

## ⚠️ 注意事项

1. **测试数据库**: 测试会自动创建独立的测试数据库，测试结束后会自动销毁
   - 如果遇到"数据库已存在"错误，运行 `python clean_test_db.py --yes` 清理
   - 或使用 `--keepdb` 选项保留测试数据库以加快测试速度
2. **文件上传**: AI功能测试需要模拟文件上传，使用 `SimpleUploadedFile`
3. **外部服务**: AI服务测试需要Mock外部API调用
4. **支付回调**: 支付回调测试需要模拟虎皮椒支付签名
5. **WebSocket**: 聊天WebSocket测试需要使用 `ChannelsTestCase`

## 🔧 常见问题

如果遇到测试数据库问题，请参考 [测试问题排查指南](TEST_TROUBLESHOOTING.md)

## 🔍 调试测试

### 查看详细错误信息

```bash
python manage.py test --verbosity=2 apps.users.tests.UserAuthTestCase.test_user_register_success
```

### 使用pdb调试

在测试代码中添加断点：

```python
import pdb; pdb.set_trace()
```

### 查看测试覆盖率

```bash
# 安装coverage
pip install coverage

# 运行测试并生成覆盖率报告
coverage run --source='.' manage.py test
coverage report
coverage html  # 生成HTML报告
```

## 📝 编写新测试

### 测试模板

```python
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status

class MyTestCase(TestCase):
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        # 创建测试数据
    
    def test_something(self):
        """测试某个功能"""
        # 执行测试
        response = self.client.get('/api/some-endpoint/')
        # 断言
        self.assertEqual(response.status_code, status.HTTP_200_OK)
```

## 🎯 测试最佳实践

1. **测试隔离**: 每个测试应该独立，不依赖其他测试
2. **测试数据**: 使用 `setUp()` 方法准备测试数据
3. **清理数据**: Django会自动清理测试数据库
4. **Mock外部服务**: 使用 `unittest.mock` 模拟外部API调用
5. **测试命名**: 使用描述性的测试方法名
6. **断言清晰**: 使用明确的断言消息

## 📚 更多信息

详细测试文档请参考: [docs/TESTING.md](TESTING.md)


