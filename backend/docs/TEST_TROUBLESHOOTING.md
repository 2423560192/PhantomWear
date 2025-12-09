# 测试问题排查指南

## 🔧 常见问题及解决方案

### 1. 测试数据库已存在错误

**错误信息:**
```
Got an error creating the test database: (1007, "Can't create database 'test_zifeiyu'; database exists")
```

**解决方案:**

#### 方案1: 使用清理脚本（推荐）

```bash
# 自动删除测试数据库
python clean_test_db.py --yes
```

#### 方案2: 使用 --keepdb 选项

```bash
# 保留并重用现有测试数据库
python manage.py test --keepdb
```

#### 方案3: 手动删除数据库

连接到MySQL并执行：

```sql
DROP DATABASE IF EXISTS `test_zifeiyu`;
```

或者使用MySQL命令行：

```bash
mysql -u root -p -e "DROP DATABASE IF EXISTS test_zifeiyu;"
```

---

### 2. 外键约束错误

**错误信息:**
```
MySQLdb.OperationalError: (1824, "Failed to open the referenced table 'zfy_user_v5'")
```

**原因:**
测试数据库创建时，表创建顺序问题导致外键约束失败。

**解决方案:**

#### 方案1: 删除测试数据库后重新创建

```bash
# 1. 删除测试数据库
python clean_test_db.py --yes

# 2. 重新运行测试
python manage.py test
```

#### 方案2: 检查迁移文件

确保迁移文件中的表创建顺序正确，User表应该在其他表之前创建。

#### 方案3: 使用 --keepdb 选项

```bash
python manage.py test --keepdb
```

---

### 3. 数据库连接错误

**错误信息:**
```
django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")
```

**解决方案:**

1. **检查MySQL服务是否运行**
   ```bash
   # Windows
   net start MySQL
   
   # Linux/Mac
   sudo systemctl start mysql
   ```

2. **检查数据库配置**
   - 确认 `.env` 文件中的数据库配置正确
   - 检查 `config/settings.py` 中的数据库设置

3. **检查数据库用户权限**
   ```sql
   GRANT ALL PRIVILEGES ON *.* TO 'your_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

---

### 4. 迁移错误

**错误信息:**
```
django.db.migrations.exceptions.InconsistentMigrationHistory
```

**解决方案:**

```bash
# 1. 删除测试数据库
python clean_test_db.py --yes

# 2. 重新运行迁移
python manage.py migrate

# 3. 运行测试
python manage.py test
```

---

### 5. 测试超时

**错误信息:**
```
TimeoutError: Test execution timed out
```

**解决方案:**

1. **增加超时时间**
   ```python
   # 在测试类中设置
   from django.test import override_settings
   
   @override_settings(DATABASE_ROUTERS=[])
   class MyTestCase(TestCase):
       pass
   ```

2. **使用 --keepdb 加快测试速度**
   ```bash
   python manage.py test --keepdb
   ```

3. **并行运行测试**
   ```bash
   python manage.py test --parallel
   ```

---

### 6. 测试数据污染

**问题:**
测试之间相互影响，导致测试失败。

**解决方案:**

1. **确保测试隔离**
   - 每个测试方法应该独立
   - 使用 `setUp()` 和 `tearDown()` 方法清理数据

2. **使用事务回滚**
   - Django TestCase 默认使用事务回滚
   - 确保没有使用 `TransactionTestCase` 除非必要

---

### 7. Mock 外部服务失败

**错误信息:**
```
AttributeError: 'Mock' object has no attribute 'return_value'
```

**解决方案:**

```python
from unittest.mock import patch, MagicMock

@patch('apps.ai.services.call_extract_basic_service')
def test_ai_service(self, mock_service):
    """正确使用Mock"""
    mock_service.return_value = (True, {'success': True})
    # 或者
    mock_service = MagicMock(return_value=(True, {'success': True}))
```

---

### 8. 文件上传测试失败

**错误信息:**
```
AttributeError: 'str' object has no attribute 'read'
```

**解决方案:**

```python
from django.core.files.uploadedfile import SimpleUploadedFile

def test_file_upload(self):
    """正确模拟文件上传"""
    file = SimpleUploadedFile(
        "test.jpg",
        b"file_content",
        content_type="image/jpeg"
    )
    response = self.client.post('/api/upload/', {'file': file})
```

---

## 🛠️ 调试技巧

### 1. 查看详细错误信息

```bash
python manage.py test --verbosity=2
```

### 2. 只运行失败的测试

```bash
python manage.py test --failfast
```

### 3. 使用pdb调试

在测试代码中添加：

```python
import pdb; pdb.set_trace()
```

### 4. 查看测试数据库

```bash
# 使用 --keepdb 保留测试数据库
python manage.py test --keepdb

# 然后连接查看
mysql -u root -p test_zifeiyu
```

### 5. 检查测试覆盖率

```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # 生成HTML报告
```

---

## 📋 测试前检查清单

运行测试前，确保：

- [ ] MySQL服务正在运行
- [ ] 数据库配置正确（`.env` 文件）
- [ ] 所有迁移已应用
- [ ] 测试数据库已清理（或使用 `--keepdb`）
- [ ] Redis服务正在运行（如果使用）
- [ ] 所有依赖已安装

---

## 🔗 相关文档

- [测试文档 (TESTING.md)](TESTING.md)
- [快速开始指南 (TEST_QUICK_START.md)](TEST_QUICK_START.md)
- [测试总览 (TEST_README.md)](TEST_README.md)

---

## 💡 最佳实践

1. **定期清理测试数据库**
   ```bash
   python clean_test_db.py --yes
   ```

2. **使用 --keepdb 加快开发**
   ```bash
   python manage.py test --keepdb
   ```

3. **测试隔离**
   - 每个测试应该独立
   - 不依赖其他测试的执行顺序

4. **Mock外部服务**
   - 使用 `unittest.mock` 模拟外部API
   - 避免测试依赖外部服务

5. **清理测试数据**
   - 使用 `setUp()` 和 `tearDown()` 方法
   - Django会自动清理，但自定义清理更安全

---

**最后更新**: 2024年  
**维护者**: 开发团队


