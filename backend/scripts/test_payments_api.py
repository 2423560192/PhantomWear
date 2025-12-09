#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
支付系统API测试脚本
测试以下API：
1. GET /api/payments/packages/ - 获取充值套餐列表
2. POST /api/payments/create/ - 创建支付订单
3. GET /api/payments/status/{order_id}/ - 查询订单状态
"""

import requests
import json
import sys
import argparse
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class PaymentsAPITester:
    """支付系统API测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化测试客户端
        
        Args:
            base_url: API基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.test_results = []
        self.access_token = None
        self.refresh_token = None
        self.test_username = None
        self.test_password = None
        self.created_orders = []  # 存储创建的订单ID
        
    def log(self, message: str, level: str = "INFO"):
        """打印日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        level_colors = {
            "INFO": "",
            "SUCCESS": "\033[92m",  # 绿色
            "ERROR": "\033[91m",    # 红色
            "WARNING": "\033[93m",  # 黄色
        }
        color = level_colors.get(level, "")
        reset = "\033[0m" if color else ""
        print(f"[{timestamp}] [{level}] {color}{message}{reset}")
    
    def set_auth_token(self, token: str):
        """设置认证token"""
        self.access_token = token
        self.session.headers.update({
            'Authorization': f'Bearer {token}'
        })
    
    def clear_auth_token(self):
        """清除认证token"""
        self.access_token = None
        self.refresh_token = None
        if 'Authorization' in self.session.headers:
            del self.session.headers['Authorization']
        self.session.cookies.clear()
    
    def test(self, name: str, description: str, method: str, url: str, 
             expected_status, data: Optional[Dict] = None, 
             json_data: Optional[Dict] = None, headers: Optional[Dict] = None,
             validate_response: Optional[callable] = None) -> bool:
        """
        执行单个API测试
        
        Args:
            name: 测试名称
            description: 测试描述
            method: HTTP方法
            url: 请求URL
            expected_status: 期望的状态码
            data: 表单数据
            json_data: JSON数据
            headers: 额外的请求头
            validate_response: 自定义响应验证函数
            
        Returns:
            测试是否通过
        """
        self.log(f"测试: {name} - {method} {url}")
        self.log(f"  描述: {description}")
        
        try:
            request_headers = {}
            if headers:
                request_headers.update(headers)
            
            if method.upper() == 'GET':
                response = self.session.get(url, headers=request_headers, timeout=10)
            elif method.upper() == 'POST':
                if json_data:
                    response = self.session.post(url, json=json_data, headers=request_headers, timeout=10)
                elif data:
                    response = self.session.post(url, data=data, headers=request_headers, timeout=10)
                else:
                    response = self.session.post(url, headers=request_headers, timeout=10)
            elif method.upper() == 'PUT':
                if json_data:
                    response = self.session.put(url, json=json_data, headers=request_headers, timeout=10)
                elif data:
                    response = self.session.put(url, data=data, headers=request_headers, timeout=10)
                else:
                    response = self.session.put(url, headers=request_headers, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, headers=request_headers, timeout=10)
            else:
                self.log(f"  ✗ 不支持的HTTP方法: {method}", "ERROR")
                return False
            
            # 检查状态码（支持单个值或列表）
            expected_statuses = expected_status if isinstance(expected_status, list) else [expected_status]
            if response.status_code in expected_statuses:
                # 执行自定义验证
                if validate_response:
                    try:
                        if not validate_response(response):
                            self.log(f"  ✗ 响应验证失败", "ERROR")
                            self.test_results.append({
                                'name': name,
                                'status': 'FAIL',
                                'status_code': response.status_code,
                                'error': '响应验证失败'
                            })
                            return False
                    except Exception as e:
                        self.log(f"  ✗ 验证函数异常: {str(e)}", "ERROR")
                        self.test_results.append({
                            'name': name,
                            'status': 'FAIL',
                            'status_code': response.status_code,
                            'error': f'验证函数异常: {str(e)}'
                        })
                        return False
                
                self.log(f"  ✓ 通过 (状态码: {response.status_code})", "SUCCESS")
                
                # 尝试解析并显示返回数据
                try:
                    resp_data = response.json()
                    if isinstance(resp_data, dict):
                        if resp_data.get('success') and 'data' in resp_data:
                            data_info = resp_data['data']
                            if isinstance(data_info, dict):
                                # 显示关键信息
                                info_parts = []
                                if 'order_id' in data_info:
                                    info_parts.append(f"订单ID={data_info['order_id']}")
                                if 'amount' in data_info:
                                    info_parts.append(f"金额={data_info['amount']}")
                                if 'score' in data_info:
                                    info_parts.append(f"积分={data_info['score']}")
                                if 'status' in data_info:
                                    info_parts.append(f"状态={data_info['status']}")
                                if 'payment_url' in data_info:
                                    info_parts.append("支付链接已生成")
                                if info_parts:
                                    self.log(f"  返回数据: {', '.join(info_parts)}")
                            elif isinstance(data_info, list) and len(data_info) > 0:
                                self.log(f"  返回数据: 共{len(data_info)}个套餐")
                except:
                    pass
                
                self.test_results.append({
                    'name': name,
                    'status': 'PASS',
                    'status_code': response.status_code
                })
                return True
            else:
                expected_str = str(expected_status) if not isinstance(expected_status, list) else '或'.join(map(str, expected_status))
                self.log(f"  ✗ 失败: HTTP {response.status_code} (期望: {expected_str})", "ERROR")
                try:
                    error_data = response.json()
                    if isinstance(error_data, dict) and 'message' in error_data:
                        self.log(f"  错误信息: {error_data['message']}", "ERROR")
                except:
                    pass
                self.test_results.append({
                    'name': name,
                    'status': 'FAIL',
                    'status_code': response.status_code,
                    'expected_status': expected_status,
                    'error': f'HTTP {response.status_code} (期望: {expected_str})'
                })
                return False
                
        except requests.exceptions.RequestException as e:
            self.log(f"  ✗ 请求异常: {str(e)}", "ERROR")
            self.test_results.append({
                'name': name,
                'status': 'ERROR',
                'error': str(e)
            })
            return False
        except Exception as e:
            self.log(f"  ✗ 异常: {str(e)}", "ERROR")
            self.test_results.append({
                'name': name,
                'status': 'ERROR',
                'error': str(e)
            })
            return False
    
    def login(self):
        """登录获取token"""
        self.log("")
        self.log("登录以获取认证token")
        
        # 生成唯一测试用户名
        timestamp = int(time.time())
        self.test_username = f"testuser_{timestamp}"
        self.test_password = "testpass123"
        
        url = urljoin(self.base_url, "/api/auth/register/")
        try:
            # 先注册
            response = self.session.post(url, json={
                "username": self.test_username,
                "password": self.test_password,
                "password_confirm": self.test_password
            }, timeout=10)
            
            if response.status_code not in [201, 400]:  # 400可能是用户名已存在
                self.log(f"  注册失败: HTTP {response.status_code}", "WARNING")
            
            # 登录
            url = urljoin(self.base_url, "/api/auth/login/")
            response = self.session.post(url, json={
                "username": self.test_username,
                "password": self.test_password
            }, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and 'data' in data:
                    tokens = data['data'].get('tokens', {})
                    self.access_token = tokens.get('access')
                    self.refresh_token = tokens.get('refresh')
                    if self.access_token:
                        self.set_auth_token(self.access_token)
                        self.log(f"  ✓ 登录成功: {self.test_username}", "SUCCESS")
                        return True
            
            self.log("  ✗ 登录失败", "ERROR")
            return False
        except Exception as e:
            self.log(f"  ✗ 登录异常: {str(e)}", "ERROR")
            return False
    
    def test_packages(self):
        """测试获取充值套餐列表API"""
        self.log("")
        self.log("=" * 60)
        self.log("测试获取充值套餐列表API")
        self.log("=" * 60)
        
        url = urljoin(self.base_url, "/api/payments/packages/")
        
        # 1. 正常获取套餐列表
        if self.access_token:
            self.test(
                name="获取充值套餐列表",
                description="已登录用户获取所有可用充值套餐",
                method="GET",
                url=url,
                expected_status=200,
                validate_response=lambda r: self._validate_packages_response(r)
            )
        else:
            self.log("  跳过: 需要先登录", "WARNING")
        
        # 2. 未认证访问
        self.log("")
        self.log("测试未认证访问")
        old_token = self.access_token
        self.clear_auth_token()
        new_session = requests.Session()
        try:
            response = new_session.get(url, timeout=10)
            if response.status_code == 401:
                self.log(f"  ✓ 通过 (状态码: {response.status_code})", "SUCCESS")
                self.test_results.append({
                    'name': '未认证访问套餐列表',
                    'status': 'PASS',
                    'status_code': response.status_code
                })
            else:
                self.log(f"  ✗ 失败: HTTP {response.status_code} (期望: 401)", "ERROR")
                self.test_results.append({
                    'name': '未认证访问套餐列表',
                    'status': 'FAIL',
                    'status_code': response.status_code,
                    'expected_status': 401,
                    'error': f'HTTP {response.status_code} (期望: 401)'
                })
        except Exception as e:
            self.log(f"  ✗ 异常: {str(e)}", "ERROR")
            self.test_results.append({
                'name': '未认证访问套餐列表',
                'status': 'ERROR',
                'error': str(e)
            })
        if old_token:
            self.set_auth_token(old_token)
    
    def _validate_packages_response(self, response):
        """验证套餐列表响应"""
        try:
            data = response.json()
            if not data.get('success'):
                return False
            packages = data.get('data', [])
            if not isinstance(packages, list):
                return False
            # 检查套餐结构
            for pkg in packages:
                if not all(key in pkg for key in ['id', 'name', 'price', 'score']):
                    return False
            return True
        except:
            return False
    
    def test_create_payment(self):
        """测试创建支付订单API"""
        self.log("")
        self.log("=" * 60)
        self.log("测试创建支付订单API")
        self.log("=" * 60)
        
        url = urljoin(self.base_url, "/api/payments/create/")
        
        if not self.access_token:
            self.log("  跳过: 需要先登录", "WARNING")
            return
        
        # 先获取套餐列表，使用第一个套餐
        packages_url = urljoin(self.base_url, "/api/payments/packages/")
        try:
            response = self.session.get(packages_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                packages = data.get('data', [])
                if not packages:
                    self.log("  跳过: 没有可用套餐", "WARNING")
                    return
                test_package = packages[0]  # 使用第一个套餐
                package_id = test_package['id']
            else:
                # 如果获取失败，使用默认套餐ID
                package_id = 'p0'
                self.log(f"  使用默认套餐ID: {package_id}", "WARNING")
        except:
            package_id = 'p0'
            self.log(f"  使用默认套餐ID: {package_id}", "WARNING")
        
        # 1. 正常创建订单（微信支付）
        order_id = None
        # 先创建订单以获取订单ID
        try:
            response = self.session.post(url, json={
                "package_id": package_id,
                "payment_method": "wechat"
            }, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and 'data' in data:
                    order_id = data['data'].get('order_id')
                    if order_id:
                        self.created_orders.append(order_id)
        except:
            pass
        
        # 测试创建订单
        self.test(
            name="创建支付订单（微信）",
            description="使用有效的套餐ID创建微信支付订单",
            method="POST",
            url=url,
            expected_status=200,
            json_data={
                "package_id": package_id,
                "payment_method": "wechat"
            },
            validate_response=lambda r: self._validate_create_payment_response(r)
        )
        
        # 2. 创建订单（支付宝）
        # 先创建订单以获取订单ID
        try:
            response = self.session.post(url, json={
                "package_id": package_id,
                "payment_method": "alipay"
            }, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('success') and 'data' in data:
                    new_order_id = data['data'].get('order_id')
                    if new_order_id:
                        self.created_orders.append(new_order_id)
        except:
            pass
        
        # 测试创建订单
        self.test(
            name="创建支付订单（支付宝）",
            description="使用有效的套餐ID创建支付宝支付订单",
            method="POST",
            url=url,
            expected_status=200,
            json_data={
                "package_id": package_id,
                "payment_method": "alipay"
            },
            validate_response=lambda r: self._validate_create_payment_response(r)
        )
        
        # 3. 无效的套餐ID
        self.test(
            name="无效的套餐ID",
            description="使用不存在的套餐ID应该失败",
            method="POST",
            url=url,
            expected_status=400,
            json_data={
                "package_id": "invalid_package",
                "payment_method": "wechat"
            }
        )
        
        # 4. 缺少套餐ID
        self.test(
            name="缺少套餐ID",
            description="缺少必填字段package_id应该失败",
            method="POST",
            url=url,
            expected_status=400,
            json_data={
                "payment_method": "wechat"
            }
        )
        
        # 5. 无效的支付方式
        self.test(
            name="无效的支付方式",
            description="使用无效的支付方式应该失败或使用默认值",
            method="POST",
            url=url,
            expected_status=[200, 400],  # 可能使用默认值或返回错误
            json_data={
                "package_id": package_id,
                "payment_method": "invalid_method"
            }
        )
        
        # 6. 未认证访问
        self.log("")
        self.log("测试未认证访问")
        old_token = self.access_token
        self.clear_auth_token()
        new_session = requests.Session()
        try:
            response = new_session.post(url, json={
                "package_id": package_id,
                "payment_method": "wechat"
            }, timeout=10)
            if response.status_code == 401:
                self.log(f"  ✓ 通过 (状态码: {response.status_code})", "SUCCESS")
                self.test_results.append({
                    'name': '未认证访问创建订单',
                    'status': 'PASS',
                    'status_code': response.status_code
                })
            else:
                self.log(f"  ✗ 失败: HTTP {response.status_code} (期望: 401)", "ERROR")
                self.test_results.append({
                    'name': '未认证访问创建订单',
                    'status': 'FAIL',
                    'status_code': response.status_code,
                    'expected_status': 401,
                    'error': f'HTTP {response.status_code} (期望: 401)'
                })
        except Exception as e:
            self.log(f"  ✗ 异常: {str(e)}", "ERROR")
            self.test_results.append({
                'name': '未认证访问创建订单',
                'status': 'ERROR',
                'error': str(e)
            })
        if old_token:
            self.set_auth_token(old_token)
    
    def _validate_create_payment_response(self, response):
        """验证创建支付订单响应"""
        try:
            data = response.json()
            if not data.get('success'):
                return False
            order_data = data.get('data', {})
            if not isinstance(order_data, dict):
                return False
            # 检查必需字段
            required_fields = ['order_id', 'payment_url', 'amount', 'score']
            if not all(key in order_data for key in required_fields):
                return False
            # 保存订单ID
            if 'order_id' in order_data and order_data['order_id'] not in self.created_orders:
                self.created_orders.append(order_data['order_id'])
            return True
        except:
            return False
    
    def test_payment_status(self):
        """测试查询订单状态API"""
        self.log("")
        self.log("=" * 60)
        self.log("测试查询订单状态API")
        self.log("=" * 60)
        
        if not self.access_token:
            self.log("  跳过: 需要先登录", "WARNING")
            return
        
        # 如果没有已创建的订单，尝试创建一个
        if not self.created_orders:
            self.log("  尝试创建测试订单...", "INFO")
            url = urljoin(self.base_url, "/api/payments/create/")
            packages_url = urljoin(self.base_url, "/api/payments/packages/")
            try:
                response = self.session.get(packages_url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    packages = data.get('data', [])
                    if packages:
                        package_id = packages[0]['id']
                        response = self.session.post(url, json={
                            "package_id": package_id,
                            "payment_method": "wechat"
                        }, timeout=10)
                        if response.status_code == 200:
                            data = response.json()
                            if data.get('success') and 'data' in data:
                                order_id = data['data'].get('order_id')
                                if order_id:
                                    self.created_orders.append(order_id)
                                    self.log(f"  ✓ 成功创建测试订单: {order_id}", "SUCCESS")
            except Exception as e:
                self.log(f"  创建订单失败: {str(e)}", "WARNING")
        
        # 如果有已创建的订单，测试查询订单状态
        if self.created_orders:
            order_id = self.created_orders[0]
            url = urljoin(self.base_url, f"/api/payments/status/{order_id}/")
            
            # 1. 正常查询订单状态
            self.test(
                name="查询订单状态",
                description="查询已创建订单的状态",
                method="GET",
                url=url,
                expected_status=200,
                validate_response=lambda r: self._validate_payment_status_response(r)
            )
        else:
            self.log("  注意: 没有可用的测试订单，将跳过订单状态查询测试", "WARNING")
            self.log("  （这可能是由于支付接口配置问题导致的）", "WARNING")
        
        # 2. 查询不存在的订单
        fake_order_id = "fake_order_1234567890_abcdefgh"
        url = urljoin(self.base_url, f"/api/payments/status/{fake_order_id}/")
        self.test(
            name="查询不存在的订单",
            description="查询不存在的订单应该返回404",
            method="GET",
            url=url,
            expected_status=404
        )
        
        # 3. 未认证访问
        self.log("")
        self.log("测试未认证访问")
        old_token = self.access_token
        self.clear_auth_token()
        # 使用一个测试订单ID（即使不存在，也应该返回401而不是500）
        test_order_id = self.created_orders[0] if self.created_orders else "test_order_1234567890_abcdefgh"
        url = urljoin(self.base_url, f"/api/payments/status/{test_order_id}/")
        new_session = requests.Session()
        try:
            response = new_session.get(url, timeout=10)
            if response.status_code == 401:
                self.log(f"  ✓ 通过 (状态码: {response.status_code})", "SUCCESS")
                self.test_results.append({
                    'name': '未认证访问订单状态',
                    'status': 'PASS',
                    'status_code': response.status_code
                })
            else:
                self.log(f"  ✗ 失败: HTTP {response.status_code} (期望: 401)", "ERROR")
                self.test_results.append({
                    'name': '未认证访问订单状态',
                    'status': 'FAIL',
                    'status_code': response.status_code,
                    'expected_status': 401,
                    'error': f'HTTP {response.status_code} (期望: 401)'
                })
        except Exception as e:
            self.log(f"  ✗ 异常: {str(e)}", "ERROR")
            self.test_results.append({
                'name': '未认证访问订单状态',
                'status': 'ERROR',
                'error': str(e)
            })
        if old_token:
            self.set_auth_token(old_token)
    
    def _validate_payment_status_response(self, response):
        """验证订单状态响应"""
        try:
            data = response.json()
            if not data.get('success'):
                return False
            order_data = data.get('data', {})
            if not isinstance(order_data, dict):
                return False
            # 检查必需字段
            required_fields = ['order_id', 'status', 'amount', 'score']
            if not all(key in order_data for key in required_fields):
                return False
            # 检查状态值
            valid_statuses = ['pending', 'paid', 'failed', 'cancelled']
            if order_data.get('status') not in valid_statuses:
                return False
            return True
        except:
            return False
    
    def run_all_tests(self):
        """运行所有测试"""
        self.log("")
        self.log("=" * 60)
        self.log("开始支付系统API测试")
        self.log("=" * 60)
        self.log(f"API基础URL: {self.base_url}")
        self.log("")
        
        # 登录
        if not self.login():
            self.log("登录失败，部分测试将跳过", "WARNING")
        
        # 运行测试
        self.test_packages()
        self.test_create_payment()
        self.test_payment_status()
        
        # 输出测试摘要
        self.log("")
        self.log("=" * 60)
        self.log("测试摘要")
        self.log("=" * 60)
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['status'] == 'PASS')
        failed = sum(1 for r in self.test_results if r['status'] == 'FAIL')
        errors = sum(1 for r in self.test_results if r['status'] == 'ERROR')
        
        self.log(f"总测试数: {total}")
        if passed > 0:
            self.log(f"通过: {passed} ✓", "SUCCESS")
        if failed > 0:
            self.log(f"失败: {failed} ✗", "ERROR")
        if errors > 0:
            self.log(f"错误: {errors} ✗", "ERROR")
        
        if total > 0:
            pass_rate = (passed / total) * 100
            self.log(f"通过率: {pass_rate:.1f}%")
        
        self.log("")
        
        # 返回是否所有测试都通过
        return failed == 0 and errors == 0


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='支付系统API测试脚本')
    parser.add_argument('--url', type=str, default='http://localhost:8000',
                       help='API基础URL (默认: http://localhost:8000)')
    
    args = parser.parse_args()
    
    tester = PaymentsAPITester(base_url=args.url)
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

