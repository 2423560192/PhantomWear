# 测试文档总览

## 📚 文档导航

- **[测试文档 (TESTING.md)](TESTING.md)** - 完整的测试文档，包含所有API测试用例和功能测试清单
- **[快速开始指南 (TEST_QUICK_START.md)](TEST_QUICK_START.md)** - 快速运行测试的指南

## 🎯 测试文件位置

所有测试文件位于各应用的 `tests.py` 文件中：

```
apps/
├── users/tests.py          # 用户认证测试 (18个测试用例)
├── scores/tests.py          # 积分系统测试 (12个测试用例)
├── payments/tests.py        # 支付系统测试 (10个测试用例)
├── ai/tests.py              # AI功能测试 (12个测试用例)
├── works/tests.py           # 作品系统测试 (20个测试用例)
├── transactions/tests.py    # 交易系统测试 (10个测试用例)
├── chat/tests.py            # 聊天系统测试 (12个测试用例)
└── ads/tests.py             # 广告系统测试 (15个测试用例)
```

**总计**: 约 **109个测试用例**

## 🚀 快速开始

### 运行所有测试

```bash
python manage.py test
```

### 运行特定模块

```bash
python manage.py test apps.users
python manage.py test apps.scores
# ... 等等
```

### 详细输出

```bash
python manage.py test --verbosity=2
```

## 📋 测试覆盖范围

### ✅ 已覆盖的功能模块

- [x] 用户认证（注册/登录/登出/密码管理）
- [x] 积分系统（查询/扣除/增加/审计）
- [x] 支付系统（套餐/订单/回调）
- [x] AI功能（6种AI服务）
- [x] 作品系统（发布/查询/点赞/收藏/下载）
- [x] 交易系统（购买/历史/收益）
- [x] 聊天系统（房间/消息）
- [x] 广告系统（列表/点击/管理）

### 🔄 待补充的测试

- [ ] WebSocket实时聊天测试（需要ChannelsTestCase）
- [ ] 中间件测试（认证/限流/安全）
- [ ] 集成测试（端到端流程）
- [ ] 性能测试
- [ ] 并发测试

## 📊 测试统计

| 模块 | 测试用例数 | 覆盖率 |
|------|-----------|--------|
| 用户认证 | 18 | ~90% |
| 积分系统 | 12 | ~85% |
| 支付系统 | 10 | ~80% |
| AI功能 | 12 | ~75% |
| 作品系统 | 20 | ~85% |
| 交易系统 | 10 | ~80% |
| 聊天系统 | 12 | ~75% |
| 广告系统 | 15 | ~85% |
| **总计** | **109** | **~80%** |

## 🛠️ 测试工具

### Django测试框架

- `django.test.TestCase` - 基础测试类
- `rest_framework.test.APIClient` - API测试客户端
- `unittest.mock` - Mock外部服务

### 运行选项

- `--verbosity=2` - 详细输出
- `--failfast` - 遇到失败立即停止
- `--keepdb` - 保留测试数据库
- `--parallel` - 并行运行

## 📝 编写测试指南

### 1. 测试类结构

```python
from django.test import TestCase
from rest_framework.test import APIClient

class MyTestCase(TestCase):
    def setUp(self):
        """测试前准备"""
        self.client = APIClient()
        # 创建测试数据
    
    def test_something(self):
        """测试某个功能"""
        # 执行测试
        # 断言结果
```

### 2. API测试示例

```python
def test_api_endpoint(self):
    """测试API端点"""
    self.client.force_authenticate(user=self.test_user)
    response = self.client.get('/api/endpoint/')
    self.assertEqual(response.status_code, status.HTTP_200_OK)
    self.assertTrue(response.data['success'])
```

### 3. Mock外部服务

```python
from unittest.mock import patch

@patch('apps.ai.services.call_extract_basic_service')
def test_ai_service(self, mock_service):
    """测试AI服务（Mock外部调用）"""
    mock_service.return_value = (True, {'success': True})
    # 执行测试
```

## ⚠️ 注意事项

1. **测试数据库**: 自动创建和销毁，无需手动管理
2. **文件上传**: 使用 `SimpleUploadedFile` 模拟文件上传
3. **外部服务**: 使用 `unittest.mock` 模拟外部API
4. **支付回调**: 需要模拟虎皮椒支付签名
5. **WebSocket**: 需要使用 `ChannelsTestCase`

## 🔍 调试技巧

### 查看详细错误

```bash
python manage.py test --verbosity=2 apps.users.tests.UserAuthTestCase.test_user_register_success
```

### 使用pdb调试

```python
import pdb; pdb.set_trace()
```

### 查看测试覆盖率

```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

## 📞 问题反馈

如发现测试问题，请：
1. 检查测试日志
2. 查看详细错误信息
3. 提交Issue或联系开发团队

---

**最后更新**: 2024年  
**维护者**: 开发团队



