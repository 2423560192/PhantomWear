# 测试脚本说明

## 广告管理API测试脚本

`test_ads_api.py` 用于测试广告管理系统的所有API端点。

### 功能

测试脚本会测试以下API：

#### 前台API（无需认证）
- `GET /api/ads/list/` - 获取广告列表
  - 支持按位置筛选 (`position`)
  - 支持限制数量 (`limit`)
- `GET /api/ads/{id}/click/` - 记录广告点击

#### 管理API（需要管理员认证）
- `GET /api/ads/admin/` - 获取广告列表（管理员）
  - 支持按位置筛选 (`position`)
  - 支持按状态筛选 (`status`)
- `POST /api/ads/admin/` - 创建广告
- `GET /api/ads/admin/{id}/` - 获取广告详情
- `PATCH /api/ads/admin/{id}/` - 部分更新广告
- `PUT /api/ads/admin/{id}/` - 完整更新广告
- `DELETE /api/ads/admin/{id}/` - 删除广告

#### 安全测试
- 测试未授权访问管理接口

### 使用方法

#### 基本用法（只测试前台API）

```bash
python scripts/test_ads_api.py
```

#### 完整测试（包括管理API）

```bash
python scripts/test_ads_api.py --username admin --password your_password
```

#### 指定API服务器地址

```bash
python scripts/test_ads_api.py --base-url http://localhost:8000 --username admin --password your_password
```

#### 保留测试数据（不自动清理）

```bash
python scripts/test_ads_api.py --username admin --password your_password --no-cleanup
```

### 参数说明

- `--base-url`: API基础URL，默认为 `http://localhost:8000`
- `--username`: 管理员用户名（用于测试管理API）
- `--password`: 管理员密码（用于测试管理API）
- `--no-cleanup`: 不自动清理测试数据

### 输出说明

脚本会输出详细的测试结果，包括：
- 每个测试的名称和描述
- HTTP状态码
- 测试是否通过（✓ 或 ✗）
- 响应数据（如果有错误）
- 测试摘要（总数、通过数、失败数、通过率）

### 退出码

- `0`: 所有测试通过
- `1`: 有测试失败
- `130`: 用户中断（Ctrl+C）

### 注意事项

1. **管理员账户**: 要测试管理API，需要提供有效的管理员账户（`is_staff=True`）
2. **测试数据**: 脚本会自动创建测试广告，测试完成后会自动清理（除非使用 `--no-cleanup`）
3. **服务器运行**: 确保Django服务器正在运行
4. **数据库**: 测试会在数据库中创建真实数据，建议在测试环境运行

### 示例输出

```
[2025-11-14 20:45:00] [INFO] 开始广告管理API测试
============================================================
[2025-11-14 20:45:00] [INFO] API基础URL: http://localhost:8000
[2025-11-14 20:45:00] [INFO] 管理员用户名: admin
[2025-11-14 20:45:01] [SUCCESS] 登录成功: admin

============================================================
[2025-11-14 20:45:01] [INFO] 测试前台广告列表API
============================================================
[2025-11-14 20:45:01] [INFO] 测试: 获取广告列表（无筛选） - GET /api/ads/list/
[2025-11-14 20:45:01] [SUCCESS]   ✓ 通过 (状态码: 200)
...

============================================================
[2025-11-14 20:45:10] [INFO] 测试摘要
============================================================
[2025-11-14 20:45:10] [INFO] 总测试数: 15
[2025-11-14 20:45:10] [INFO] 通过: 15 ✓
[2025-11-14 20:45:10] [INFO] 失败: 0 ✗
[2025-11-14 20:45:10] [INFO] 通过率: 100.0%
```

