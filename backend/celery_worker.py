#!/usr/bin/env python
"""
Celery Worker 启动脚本（Windows Kerberos 兼容版本）

此脚本在导入 celery 之前设置 gssapi 模拟模块，以解决 Windows 上
Kerberos 配置错误的问题。

用法：
    python celery_worker.py -A config worker -l info --pool=threads --concurrency=4
    
或者直接运行 celery 命令（如果已经设置了 PYTHONPATH）：
    celery -A config worker -l info
"""
import sys
from types import ModuleType


def setup_gssapi_mock():
    """设置 gssapi 模拟模块，避免 Windows Kerberos 配置错误"""
    # 创建模拟的 gssapi 模块
    gssapi_mock = ModuleType('gssapi')
    
    # 创建模拟的 _win_config 模块
    win_config_mock = ModuleType('gssapi._win_config')
    
    # 模拟 configure_windows 函数（不做任何操作）
    def mock_configure_windows():
        pass
    
    # 模拟 GSSAPIError 异常类
    class MockGSSAPIError(Exception):
        pass
    
    # 设置模拟模块的属性
    win_config_mock.configure_windows = mock_configure_windows
    gssapi_mock.GSSAPIError = MockGSSAPIError
    gssapi_mock._win_config = win_config_mock
    
    # 将模拟模块预先放入 sys.modules
    # 这样当其他模块尝试导入 gssapi 时，会使用我们的模拟模块
    sys.modules['gssapi'] = gssapi_mock
    sys.modules['gssapi._win_config'] = win_config_mock


# 在所有导入之前设置模拟模块
setup_gssapi_mock()

# 现在可以安全地导入和运行 celery
if __name__ == '__main__':
    from celery.__main__ import main
    # 传递所有命令行参数给 celery
    sys.argv[0] = 'celery'  # 将脚本名替换为 'celery'，以模拟直接调用 celery
    main()

