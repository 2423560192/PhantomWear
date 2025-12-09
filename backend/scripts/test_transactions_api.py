#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易系统API测试脚本
测试以下API：
1. POST /api/transactions/purchase/ - 购买作品
2. GET /api/transactions/history/ - 购买历史
3. GET /api/transactions/status/{work_id}/ - 查询购买状态
4. GET /api/transactions/earnings/ - 创作者收益统计
"""

import requests
import json
import sys
import argparse
from datetime import datetime
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class TransactionAPITester:
    """交易系统API测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化测试客户端
        
        Args:
            base_url: API基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.test_results = []
        self.buyer_token = None
        self.creator_token = None
        self.admin_token = None
        self.buyer_username = None
        self.creator_username = None
        self.admin_username = None
        self.test_works = []  # 存储创建的测试作品ID
        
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
    
    def login(self, username: str, password: str) -> Optional[str]:
        """
        登录获取token
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            access token或None
        """
        url = urljoin(self.base_url, "/api/auth/login/")
        try:
            response = self.session.post(url, json={
                "username": username,
                "password": password
            }, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "tokens" in data.get("data", {}):
                    token = data["data"]["tokens"]["access"]
                    self.log(f"✓ 登录成功: {username}", "SUCCESS")
                    return token
                else:
                    error_msg = data.get('message', '未知错误')
                    if 'errors' in data:
                        error_msg += f" - {data['errors']}"
                    self.log(f"✗ 登录失败: {error_msg}", "ERROR")
                    return None
            else:
                try:
                    data = response.json()
                    error_msg = data.get('message', f'HTTP {response.status_code}')
                    if 'errors' in data:
                        error_msg += f" - {data['errors']}"
                    self.log(f"✗ 登录失败: {error_msg}", "ERROR")
                except:
                    self.log(f"✗ 登录失败: HTTP {response.status_code}", "ERROR")
                return None
        except Exception as e:
            self.log(f"✗ 登录异常: {str(e)}", "ERROR")
            return None
    
    def set_auth_token(self, token: str):
        """设置认证token"""
        self.session.headers.update({
            "Authorization": f"Bearer {token}"
        })
    
    def create_test_work(self, token: str, title: str, price: int = 100, 
                        visibility: str = "public") -> Optional[int]:
        """
        创建测试作品（默认状态为pending，需要审核）
        
        Args:
            token: 认证token
            title: 作品标题
            price: 价格（积分）
            visibility: 可见性（public/private）
            
        Returns:
            作品ID或None
        """
        url = urljoin(self.base_url, "/api/works/")
        headers = {"Authorization": f"Bearer {token}"}
        
        try:
            response = requests.post(url, json={
                "title": title,
                "description": f"测试作品：{title}",
                "cover_url": "https://example.com/cover.jpg",
                "file_url": "https://example.com/file.jpg",
                "category": "测试",
                "ai_type": "测试AI",
                "tags": ["测试"],
                "price": price,
                "visibility": visibility
            }, headers=headers, timeout=10)
            
            if response.status_code in [200, 201]:
                data = response.json()
                if isinstance(data, dict) and "data" in data:
                    work_id = data["data"].get("id")
                elif isinstance(data, dict) and "id" in data:
                    work_id = data.get("id")
                else:
                    work_id = None
                
                if work_id:
                    self.test_works.append(work_id)
                    self.log(f"✓ 创建测试作品成功: {title} (ID: {work_id})", "SUCCESS")
                    return work_id
                else:
                    self.log(f"✗ 创建作品失败: 未获取到作品ID", "ERROR")
                    return None
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('message', f'HTTP {response.status_code}')
                    self.log(f"✗ 创建作品失败: {error_msg}", "ERROR")
                except:
                    self.log(f"✗ 创建作品失败: HTTP {response.status_code}", "ERROR")
                return None
        except Exception as e:
            self.log(f"✗ 创建作品异常: {str(e)}", "ERROR")
            return None
    
    def approve_work(self, admin_token: str, work_id: int) -> bool:
        """
        审核通过作品（需要管理员权限）
        
        Args:
            admin_token: 管理员token
            work_id: 作品ID
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, f"/api/works/admin/works/{work_id}/approve/")
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        try:
            response = requests.post(url, json={}, headers=headers, timeout=10)
            if response.status_code == 200:
                self.log(f"✓ 审核作品成功: {work_id}", "SUCCESS")
                return True
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get('message', f'HTTP {response.status_code}')
                    self.log(f"✗ 审核作品失败: {error_msg}", "ERROR")
                except:
                    self.log(f"✗ 审核作品失败: HTTP {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"✗ 审核作品异常: {str(e)}", "ERROR")
            return False
    
    def test_api(self, name: str, method: str, url: str, expected_status: int = 200, 
                 params: Dict = None, json_data: Dict = None, description: str = "") -> Dict[str, Any]:
        """
        测试API端点
        
        Args:
            name: 测试名称
            method: HTTP方法
            url: 请求URL
            expected_status: 期望的HTTP状态码
            params: 查询参数
            json_data: JSON请求体
            description: 测试描述
            
        Returns:
            测试结果字典
        """
        full_url = urljoin(self.base_url, url)
        self.log(f"测试: {name} - {method} {url}")
        if description:
            self.log(f"  描述: {description}")
        
        try:
            if method.upper() == "GET":
                response = self.session.get(full_url, params=params, timeout=10)
            elif method.upper() == "POST":
                response = self.session.post(full_url, json=json_data, params=params, timeout=10)
            else:
                raise ValueError(f"不支持的HTTP方法: {method}")
            
            # 尝试解析JSON响应
            try:
                response_data = response.json()
            except:
                response_data = {"raw": response.text}
            
            # 判断测试是否通过
            passed = response.status_code == expected_status
            status_icon = "✓" if passed else "✗"
            
            result = {
                "name": name,
                "method": method,
                "url": url,
                "params": params,
                "json_data": json_data,
                "status_code": response.status_code,
                "expected_status": expected_status,
                "passed": passed,
                "response": response_data,
                "description": description
            }
            
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
                # 打印响应摘要
                if isinstance(response_data, dict):
                    if "data" in response_data:
                        data = response_data["data"]
                        if isinstance(data, dict):
                            # 打印关键字段
                            if "order_no" in data:
                                self.log(f"  订单号: {data['order_no']}", "INFO")
                            if "balance" in data:
                                self.log(f"  积分余额: {data['balance']}", "INFO")
                            if "purchased" in data:
                                self.log(f"  购买状态: {data['purchased']}", "INFO")
                            if "total_earnings" in data:
                                self.log(f"  总收益: {data['total_earnings']}", "INFO")
                            if "total_orders" in data:
                                self.log(f"  总订单数: {data['total_orders']}", "INFO")
                        elif isinstance(data, list):
                            self.log(f"  返回 {len(data)} 条记录", "INFO")
            else:
                self.log(f"  {status_icon} 失败 (期望: {expected_status}, 实际: {response.status_code})", "ERROR")
                if response_data:
                    error_msg = response_data.get('message', '')
                    if error_msg:
                        self.log(f"  错误信息: {error_msg}", "ERROR")
            
            self.test_results.append(result)
            return result
            
        except Exception as e:
            self.log(f"  异常: {str(e)}", "ERROR")
            result = {
                "name": name,
                "method": method,
                "url": url,
                "params": params,
                "json_data": json_data,
                "status_code": None,
                "expected_status": expected_status,
                "passed": False,
                "error": str(e),
                "description": description
            }
            self.test_results.append(result)
            return result
    
    def test_purchase_work(self):
        """测试购买作品API"""
        self.log("\n" + "="*60)
        self.log("测试购买作品API", "INFO")
        self.log("="*60)
        
        if not self.buyer_token or not self.creator_token:
            self.log("  跳过：需要购买者和创作者token", "WARNING")
            return
        
        # 创建测试作品
        self.log("创建测试作品...", "INFO")
        
        # 1. 创建付费作品
        paid_work_id = self.create_test_work(
            token=self.creator_token,
            title="测试付费作品",
            price=50,
            visibility="public"
        )
        
        # 2. 创建免费作品
        free_work_id = self.create_test_work(
            token=self.creator_token,
            title="测试免费作品",
            price=0,
            visibility="public"
        )
        
        # 3. 创建未上架作品（不审核）
        pending_work_id = self.create_test_work(
            token=self.creator_token,
            title="测试未上架作品",
            price=30,
            visibility="public"
        )
        
        # 4. 创建私密作品
        private_work_id = self.create_test_work(
            token=self.creator_token,
            title="测试私密作品",
            price=40,
            visibility="private"
        )
        
        # 如果有管理员token，审核付费和免费作品
        if self.admin_token:
            if paid_work_id:
                self.approve_work(self.admin_token, paid_work_id)
            if free_work_id:
                self.approve_work(self.admin_token, free_work_id)
            if private_work_id:
                self.approve_work(self.admin_token, private_work_id)
        else:
            self.log("  警告: 未提供管理员token，部分测试可能失败", "WARNING")
        
        if not paid_work_id:
            self.log("  跳过：无法创建测试作品", "WARNING")
            return
        
        # 使用购买者token
        self.set_auth_token(self.buyer_token)
        
        # 1. 正常购买付费作品
        if paid_work_id:
            result = self.test_api(
                name="购买作品（付费作品）",
                method="POST",
                url="/api/transactions/purchase/",
                expected_status=200,
                json_data={"work_id": paid_work_id},
                description="购买付费作品（积分充足）"
            )
        
        # 2. 购买免费作品
        if free_work_id:
            result = self.test_api(
                name="购买作品（免费作品）",
                method="POST",
                url="/api/transactions/purchase/",
                expected_status=200,
                json_data={"work_id": free_work_id},
                description="购买免费作品（不需要积分）"
            )
        
        # 3. 重复购买（幂等性）
        if paid_work_id:
            result = self.test_api(
                name="购买作品（重复购买）",
                method="POST",
                url="/api/transactions/purchase/",
                expected_status=200,
                json_data={"work_id": paid_work_id},
                description="重复购买已购买的作品，应该返回已购买信息"
            )
        
        # 4. 购买未上架作品（应该失败）
        if pending_work_id:
            result = self.test_api(
                name="购买作品（未上架）",
                method="POST",
                url="/api/transactions/purchase/",
                expected_status=400,
                json_data={"work_id": pending_work_id},
                description="尝试购买未上架作品，应该返回400"
            )
        
        # 5. 购买私密作品（应该失败）
        if private_work_id:
            result = self.test_api(
                name="购买作品（私密作品）",
                method="POST",
                url="/api/transactions/purchase/",
                expected_status=400,
                json_data={"work_id": private_work_id},
                description="尝试购买私密作品，应该返回400"
            )
        
        # 6. 购买自己的作品（应该失败）
        # 使用创作者token尝试购买自己的作品
        self.set_auth_token(self.creator_token)
        if paid_work_id:
            result = self.test_api(
                name="购买作品（自己的作品）",
                method="POST",
                url="/api/transactions/purchase/",
                expected_status=400,
                json_data={"work_id": paid_work_id},
                description="尝试购买自己的作品，应该返回400"
            )
        
        # 7. 购买不存在的作品
        self.set_auth_token(self.buyer_token)
        result = self.test_api(
            name="购买作品（作品不存在）",
            method="POST",
            url="/api/transactions/purchase/",
            expected_status=400,
            json_data={"work_id": 999999},
            description="尝试购买不存在的作品，应该返回400"
        )
        
        # 8. 缺少work_id参数
        result = self.test_api(
            name="购买作品（缺少参数）",
            method="POST",
            url="/api/transactions/purchase/",
            expected_status=400,
            json_data={},
            description="缺少work_id参数，应该返回400"
        )
    
    def test_purchase_history(self):
        """测试购买历史API"""
        self.log("\n" + "="*60)
        self.log("测试购买历史API", "INFO")
        self.log("="*60)
        
        if not self.buyer_token:
            self.log("  跳过：需要购买者token", "WARNING")
            return
        
        # 使用购买者token
        self.set_auth_token(self.buyer_token)
        
        # 1. 查询购买历史（无分页）
        result = self.test_api(
            name="查询购买历史（无分页）",
            method="GET",
            url="/api/transactions/history/",
            expected_status=200,
            description="获取所有购买历史记录"
        )
        
        # 2. 查询购买历史（分页）
        result = self.test_api(
            name="查询购买历史（分页）",
            method="GET",
            url="/api/transactions/history/",
            expected_status=200,
            params={"page": 1, "page_size": 10},
            description="分页查询购买历史，每页10条"
        )
        
        # 3. 查询购买历史（无效页码）
        result = self.test_api(
            name="查询购买历史（无效页码）",
            method="GET",
            url="/api/transactions/history/",
            expected_status=404,
            params={"page": 0},
            description="使用无效页码0，应该返回404（DRF分页器行为）"
        )
    
    def test_purchase_status(self):
        """测试查询购买状态API"""
        self.log("\n" + "="*60)
        self.log("测试查询购买状态API", "INFO")
        self.log("="*60)
        
        if not self.buyer_token or not self.creator_token:
            self.log("  跳过：需要购买者和创作者token", "WARNING")
            return
        
        # 使用购买者token
        self.set_auth_token(self.buyer_token)
        
        # 创建新作品用于测试
        test_work_id = self.create_test_work(
            token=self.creator_token,
            title="测试购买状态作品",
            price=60,
            visibility="public"
        )
        
        if not test_work_id:
            self.log("  跳过：无法创建测试作品", "WARNING")
            return
        
        # 如果有管理员token，审核作品
        if self.admin_token:
            self.approve_work(self.admin_token, test_work_id)
        
        # 1. 查询未购买状态
        result = self.test_api(
            name="查询购买状态（未购买）",
            method="GET",
            url=f"/api/transactions/status/{test_work_id}/",
            expected_status=200,
            description="查询未购买作品的购买状态"
        )
        
        # 2. 购买作品
        purchase_result = self.test_api(
            name="购买作品（用于状态测试）",
            method="POST",
            url="/api/transactions/purchase/",
            expected_status=200,
            json_data={"work_id": test_work_id},
            description="购买作品以便测试已购买状态"
        )
        
        # 3. 查询已购买状态
        result = self.test_api(
            name="查询购买状态（已购买）",
            method="GET",
            url=f"/api/transactions/status/{test_work_id}/",
            expected_status=200,
            description="查询已购买作品的购买状态"
        )
        
        # 4. 查询不存在的作品
        result = self.test_api(
            name="查询购买状态（作品不存在）",
            method="GET",
            url="/api/transactions/status/999999/",
            expected_status=200,
            description="查询不存在作品的购买状态，应该返回purchased=False"
        )
    
    def test_creator_earnings(self):
        """测试创作者收益统计API"""
        self.log("\n" + "="*60)
        self.log("测试创作者收益统计API", "INFO")
        self.log("="*60)
        
        if not self.creator_token:
            self.log("  跳过：需要创作者token", "WARNING")
            return
        
        # 使用创作者token
        self.set_auth_token(self.creator_token)
        
        # 1. 查询收益统计（默认参数）
        result = self.test_api(
            name="查询创作者收益（默认）",
            method="GET",
            url="/api/transactions/earnings/",
            expected_status=200,
            description="获取创作者收益统计（默认6个月）"
        )
        
        # 2. 查询收益统计（指定月数）
        result = self.test_api(
            name="查询创作者收益（指定月数）",
            method="GET",
            url="/api/transactions/earnings/",
            expected_status=200,
            params={"months": 12},
            description="获取创作者收益统计（12个月）"
        )
        
        # 3. 查询收益统计（边界值：1个月）
        result = self.test_api(
            name="查询创作者收益（1个月）",
            method="GET",
            url="/api/transactions/earnings/",
            expected_status=200,
            params={"months": 1},
            description="获取创作者收益统计（1个月）"
        )
        
        # 4. 查询收益统计（边界值：超过12个月，应该限制为12）
        result = self.test_api(
            name="查询创作者收益（超过12个月）",
            method="GET",
            url="/api/transactions/earnings/",
            expected_status=200,
            params={"months": 24},
            description="使用超过12的月数，应该自动限制为12"
        )
    
    def test_permissions(self):
        """测试权限控制"""
        self.log("\n" + "="*60)
        self.log("测试权限控制", "INFO")
        self.log("="*60)
        
        # 1. 未认证访问购买历史（应该被拒绝）
        new_session = requests.Session()
        full_url = urljoin(self.base_url, "/api/transactions/history/")
        try:
            response = new_session.get(full_url, timeout=10)
            passed = response.status_code == 401
            status_icon = "✓" if passed else "✗"
            
            result = {
                "name": "未认证访问购买历史",
                "method": "GET",
                "url": "/api/transactions/history/",
                "status_code": response.status_code,
                "expected_status": 401,
                "passed": passed,
                "description": "未登录用户尝试访问，应该返回401"
            }
            
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
            else:
                self.log(f"  {status_icon} 失败 (期望: 401, 实际: {response.status_code})", "ERROR")
            
            self.test_results.append(result)
        except Exception as e:
            self.log(f"  异常: {str(e)}", "ERROR")
            result = {
                "name": "未认证访问购买历史",
                "method": "GET",
                "url": "/api/transactions/history/",
                "status_code": None,
                "expected_status": 401,
                "passed": False,
                "error": str(e),
                "description": "未登录用户尝试访问，应该返回401"
            }
            self.test_results.append(result)
    
    def run_all_tests(self, buyer_username: str = None, buyer_password: str = None,
                     creator_username: str = None, creator_password: str = None,
                     admin_username: str = None, admin_password: str = None):
        """
        运行所有测试
        
        Args:
            buyer_username: 购买者用户名
            buyer_password: 购买者密码
            creator_username: 创作者用户名
            creator_password: 创作者密码
            admin_username: 管理员用户名
            admin_password: 管理员密码
        """
        self.log("\n" + "="*60)
        self.log("开始交易系统API测试", "INFO")
        self.log("="*60)
        self.log(f"API基础URL: {self.base_url}")
        self.log("")
        
        # 登录获取token
        if buyer_username and buyer_password:
            self.buyer_username = buyer_username
            self.buyer_token = self.login(buyer_username, buyer_password)
        else:
            self.log("警告: 未提供购买者凭据，部分测试将跳过", "WARNING")
        
        if creator_username and creator_password:
            self.creator_username = creator_username
            self.creator_token = self.login(creator_username, creator_password)
        else:
            self.log("警告: 未提供创作者凭据，部分测试将跳过", "WARNING")
        
        if admin_username and admin_password:
            self.admin_username = admin_username
            self.admin_token = self.login(admin_username, admin_password)
        else:
            self.log("警告: 未提供管理员凭据，作品审核功能将不可用", "WARNING")
        
        # 运行测试
        self.test_purchase_work()
        self.test_purchase_history()
        self.test_purchase_status()
        self.test_creator_earnings()
        self.test_permissions()
        
        # 打印测试摘要
        return self.print_summary()
    
    def print_summary(self):
        """打印测试摘要"""
        self.log("\n" + "="*60)
        self.log("测试摘要", "INFO")
        self.log("="*60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r.get("passed"))
        failed = total - passed
        pass_rate = (passed / total * 100) if total > 0 else 0
        
        self.log(f"总测试数: {total}")
        self.log(f"通过: {passed} ✓", "SUCCESS" if passed == total else "INFO")
        self.log(f"失败: {failed} ✗", "ERROR" if failed > 0 else "INFO")
        self.log(f"通过率: {pass_rate:.1f}%", "SUCCESS" if pass_rate == 100 else "WARNING")
        
        if failed > 0:
            self.log("\n失败的测试:", "ERROR")
            for result in self.test_results:
                if not result.get("passed"):
                    self.log(f"  ✗ {result.get('name')} - {result.get('url')}", "ERROR")
                    if result.get("error"):
                        self.log(f"    错误: {result.get('error')}", "ERROR")
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": pass_rate
        }


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="交易系统API测试脚本")
    parser.add_argument("--base-url", default="http://localhost:8000",
                       help="API基础URL (默认: http://localhost:8000)")
    parser.add_argument("--buyer-username", default="testuser",
                       help="购买者用户名 (默认: testuser)")
    parser.add_argument("--buyer-password", default="password123",
                       help="购买者密码 (默认: password123)")
    parser.add_argument("--creator-username", default="creator",
                       help="创作者用户名 (默认: creator)")
    parser.add_argument("--creator-password", default="password123",
                       help="创作者密码 (默认: password123)")
    parser.add_argument("--admin-username", default="admin",
                       help="管理员用户名 (默认: admin)")
    parser.add_argument("--admin-password", default="admin123",
                       help="管理员密码 (默认: admin123)")
    
    args = parser.parse_args()
    
    tester = TransactionAPITester(base_url=args.base_url)
    summary = tester.run_all_tests(
        buyer_username=args.buyer_username,
        buyer_password=args.buyer_password,
        creator_username=args.creator_username,
        creator_password=args.creator_password,
        admin_username=args.admin_username,
        admin_password=args.admin_password
    )
    
    # 根据测试结果设置退出码
    if summary["failed"] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()

