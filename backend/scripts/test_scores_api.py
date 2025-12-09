#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
积分系统API测试脚本
测试以下API：
1. POST /api/scores/add/ - 增加积分（管理员）
2. POST /api/scores/deduct/ - 扣除积分
3. GET /api/scores/details/ - 查询积分详情
4. GET /api/scores/history/ - 查询积分历史
5. GET /api/scores/summary/ - 查询积分摘要
"""

import requests
import json
import sys
import argparse
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class ScoreAPITester:
    """积分系统API测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化测试客户端
        
        Args:
            base_url: API基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.test_results = []
        self.user_token = None
        self.admin_token = None
        self.test_username = None
        self.admin_username = None
        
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
                            if "after_score" in data:
                                self.log(f"  积分余额: {data['after_score']}", "INFO")
                            elif "current_score" in data:
                                self.log(f"  当前积分: {data['current_score']}", "INFO")
                            elif "records" in data:
                                self.log(f"  返回 {len(data.get('records', []))} 条记录", "INFO")
                            elif isinstance(data, list):
                                self.log(f"  返回 {len(data)} 条记录", "INFO")
            else:
                self.log(f"  {status_icon} 失败 (期望: {expected_status}, 实际: {response.status_code})", "ERROR")
                if response_data:
                    self.log(f"  错误信息: {json.dumps(response_data, ensure_ascii=False, indent=2)}", "ERROR")
            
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
    
    def test_add_score(self):
        """测试增加积分API"""
        self.log("\n" + "="*60)
        self.log("测试增加积分API", "INFO")
        self.log("="*60)
        
        if not self.admin_token:
            self.log("  跳过：需要管理员token", "WARNING")
            return
        
        # 使用管理员token
        self.set_auth_token(self.admin_token)
        
        # 1. 正常增加积分（为当前用户）
        result = self.test_api(
            name="增加积分（正常）",
            method="POST",
            url="/api/scores/add/",
            expected_status=200,
            json_data={"amount": 100},
            description="为当前管理员用户增加100积分"
        )
        
        # 2. 为指定用户增加积分
        if self.test_username:
            result = self.test_api(
                name="增加积分（指定用户）",
                method="POST",
                url="/api/scores/add/",
                expected_status=200,
                json_data={
                    "username": self.test_username,
                    "amount": 50,
                    "feature": "BONUS",
                    "extra": {"reason": "测试奖励"}
                },
                description=f"为测试用户 {self.test_username} 增加50积分"
            )
        
        # 3. 增加积分（带功能类型）
        result = self.test_api(
            name="增加积分（带功能类型）",
            method="POST",
            url="/api/scores/add/",
            expected_status=200,
            json_data={
                "amount": 200,
                "feature": "RECHARGE",
                "extra": {"order_id": "test_order_123"}
            },
            description="增加200积分，功能类型为充值"
        )
        
        # 4. 无效金额（负数）
        result = self.test_api(
            name="增加积分（负数金额）",
            method="POST",
            url="/api/scores/add/",
            expected_status=400,
            json_data={"amount": -10},
            description="尝试增加负数积分，应该返回400"
        )
        
        # 5. 无效金额（零）
        result = self.test_api(
            name="增加积分（零金额）",
            method="POST",
            url="/api/scores/add/",
            expected_status=400,
            json_data={"amount": 0},
            description="尝试增加0积分，应该返回400"
        )
        
        # 6. 缺少必需参数
        result = self.test_api(
            name="增加积分（缺少amount）",
            method="POST",
            url="/api/scores/add/",
            expected_status=400,
            json_data={},
            description="缺少amount参数，应该返回400"
        )
    
    def test_deduct_score(self):
        """测试扣除积分API"""
        self.log("\n" + "="*60)
        self.log("测试扣除积分API", "INFO")
        self.log("="*60)
        
        if not self.user_token:
            self.log("  跳过：需要用户token", "WARNING")
            return
        
        # 使用普通用户token
        self.set_auth_token(self.user_token)
        
        # 1. 正常扣除积分
        result = self.test_api(
            name="扣除积分（正常）",
            method="POST",
            url="/api/scores/deduct/",
            expected_status=200,
            json_data={"amount": 10},
            description="扣除10积分"
        )
        
        # 2. 扣除积分（带功能类型）
        result = self.test_api(
            name="扣除积分（带功能类型）",
            method="POST",
            url="/api/scores/deduct/",
            expected_status=200,
            json_data={
                "amount": 20,
                "feature": "EXTRACT",
                "extra": {"work_id": "test_work_123"}
            },
            description="扣除20积分，功能类型为普通版AI提取"
        )
        
        # 3. 扣除积分（允许零余额）
        result = self.test_api(
            name="扣除积分（允许零余额）",
            method="POST",
            url="/api/scores/deduct/",
            expected_status=200,
            json_data={
                "amount": 5,
                "allow_zero": True
            },
            description="扣除5积分，允许余额为0"
        )
        
        # 4. 无效金额（负数）
        result = self.test_api(
            name="扣除积分（负数金额）",
            method="POST",
            url="/api/scores/deduct/",
            expected_status=400,
            json_data={"amount": -10},
            description="尝试扣除负数积分，应该返回400"
        )
        
        # 5. 无效金额（零）
        result = self.test_api(
            name="扣除积分（零金额）",
            method="POST",
            url="/api/scores/deduct/",
            expected_status=400,
            json_data={"amount": 0},
            description="尝试扣除0积分，应该返回400"
        )
        
        # 6. 积分不足（不允许零余额）
        # 先获取当前积分
        summary_result = self.test_api(
            name="获取积分摘要（检查余额）",
            method="GET",
            url="/api/scores/summary/",
            expected_status=200,
            description="获取当前积分余额"
        )
        if summary_result.get("passed"):
            current_score = summary_result.get("response", {}).get("data", {}).get("current_score", 0)
            if current_score > 0:
                # 尝试扣除超过余额的积分
                result = self.test_api(
                    name="扣除积分（积分不足）",
                    method="POST",
                    url="/api/scores/deduct/",
                    expected_status=400,
                    json_data={
                        "amount": current_score + 100,
                        "allow_zero": False
                    },
                    description=f"尝试扣除 {current_score + 100} 积分（当前余额: {current_score}），应该返回400"
                )
    
    def test_get_summary(self):
        """测试查询积分摘要API"""
        self.log("\n" + "="*60)
        self.log("测试查询积分摘要API", "INFO")
        self.log("="*60)
        
        if not self.user_token:
            self.log("  跳过：需要用户token", "WARNING")
            return
        
        # 使用普通用户token
        self.set_auth_token(self.user_token)
        
        # 1. 获取积分摘要
        result = self.test_api(
            name="查询积分摘要",
            method="GET",
            url="/api/scores/summary/",
            expected_status=200,
            description="获取当前用户的积分统计摘要"
        )
        
        if result.get("passed"):
            data = result.get("response", {}).get("data", {})
            if data:
                self.log(f"  当前积分: {data.get('current_score', 0)}", "INFO")
                self.log(f"  总增加: {data.get('total_added', 0)}", "INFO")
                self.log(f"  总扣除: {data.get('total_deducted', 0)}", "INFO")
                self.log(f"  今日增加: {data.get('today_added', 0)}", "INFO")
                self.log(f"  今日扣除: {data.get('today_deducted', 0)}", "INFO")
    
    def test_get_details(self):
        """测试查询积分详情API"""
        self.log("\n" + "="*60)
        self.log("测试查询积分详情API", "INFO")
        self.log("="*60)
        
        if not self.user_token:
            self.log("  跳过：需要用户token", "WARNING")
            return
        
        # 使用普通用户token
        self.set_auth_token(self.user_token)
        
        # 1. 获取积分详情（按功能类型统计）
        result = self.test_api(
            name="查询积分详情",
            method="GET",
            url="/api/scores/details/",
            expected_status=200,
            description="按功能类型统计积分变动情况"
        )
        
        if result.get("passed"):
            data = result.get("response", {}).get("data", [])
            if isinstance(data, list):
                self.log(f"  返回 {len(data)} 种功能类型", "INFO")
                for item in data[:5]:  # 只显示前5个
                    self.log(f"    {item.get('feature', 'N/A')}: 变动 {item.get('total_delta', 0)}, 次数 {item.get('count', 0)}", "INFO")
    
    def test_get_history(self):
        """测试查询积分历史API"""
        self.log("\n" + "="*60)
        self.log("测试查询积分历史API", "INFO")
        self.log("="*60)
        
        if not self.user_token:
            self.log("  跳过：需要用户token", "WARNING")
            return
        
        # 使用普通用户token
        self.set_auth_token(self.user_token)
        
        # 1. 获取积分历史（无筛选）
        result = self.test_api(
            name="查询积分历史（无筛选）",
            method="GET",
            url="/api/scores/history/",
            expected_status=200,
            description="获取所有积分历史记录"
        )
        
        # 2. 按功能类型筛选
        result = self.test_api(
            name="查询积分历史（按功能类型筛选）",
            method="GET",
            url="/api/scores/history/",
            expected_status=200,
            params={"feature": "EXTRACT"},
            description="筛选功能类型为EXTRACT的记录"
        )
        
        # 3. 按时间范围筛选（最近7天）
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=7)
        result = self.test_api(
            name="查询积分历史（按时间范围筛选）",
            method="GET",
            url="/api/scores/history/",
            expected_status=200,
            params={
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d")
            },
            description=f"筛选最近7天的记录（{start_date} 至 {end_date}）"
        )
        
        # 4. 分页查询
        result = self.test_api(
            name="查询积分历史（分页查询）",
            method="GET",
            url="/api/scores/history/",
            expected_status=200,
            params={"page": 1, "page_size": 10},
            description="分页查询，每页10条"
        )
        
        # 5. 组合筛选（功能类型 + 时间范围 + 分页）
        result = self.test_api(
            name="查询积分历史（组合筛选）",
            method="GET",
            url="/api/scores/history/",
            expected_status=200,
            params={
                "feature": "RECHARGE",
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
                "page": 1,
                "page_size": 5
            },
            description="组合筛选：充值功能 + 最近7天 + 每页5条"
        )
        
        # 6. 无效页码
        result = self.test_api(
            name="查询积分历史（无效页码）",
            method="GET",
            url="/api/scores/history/",
            expected_status=400,
            params={"page": 0},
            description="使用无效页码0，应该返回400"
        )
        
        # 7. 无效页面大小
        result = self.test_api(
            name="查询积分历史（无效页面大小）",
            method="GET",
            url="/api/scores/history/",
            expected_status=400,
            params={"page_size": 200},
            description="使用超过最大值的页面大小，应该返回400"
        )
    
    def test_permissions(self):
        """测试权限控制"""
        self.log("\n" + "="*60)
        self.log("测试权限控制", "INFO")
        self.log("="*60)
        
        # 1. 普通用户尝试增加积分（应该被拒绝）
        if self.user_token:
            self.set_auth_token(self.user_token)
            result = self.test_api(
                name="普通用户增加积分（无权限）",
                method="POST",
                url="/api/scores/add/",
                expected_status=403,
                json_data={"amount": 100},
                description="普通用户尝试增加积分，应该返回403"
            )
        
        # 2. 未认证访问（应该被拒绝）
        # 创建一个新的session来确保没有认证信息
        new_session = requests.Session()
        full_url = urljoin(self.base_url, "/api/scores/summary/")
        try:
            response = new_session.get(full_url, timeout=10)
            passed = response.status_code == 401
            status_icon = "✓" if passed else "✗"
            
            result = {
                "name": "未认证访问积分摘要",
                "method": "GET",
                "url": "/api/scores/summary/",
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
                "name": "未认证访问积分摘要",
                "method": "GET",
                "url": "/api/scores/summary/",
                "status_code": None,
                "expected_status": 401,
                "passed": False,
                "error": str(e),
                "description": "未登录用户尝试访问，应该返回401"
            }
            self.test_results.append(result)
    
    def run_all_tests(self, test_username: str = None, test_password: str = None,
                     admin_username: str = None, admin_password: str = None):
        """
        运行所有测试
        
        Args:
            test_username: 测试用户名
            test_password: 测试用户密码
            admin_username: 管理员用户名
            admin_password: 管理员密码
        """
        self.log("\n" + "="*60)
        self.log("开始积分系统API测试", "INFO")
        self.log("="*60)
        self.log(f"API基础URL: {self.base_url}")
        self.log("")
        
        # 登录获取token
        if test_username and test_password:
            self.test_username = test_username
            self.user_token = self.login(test_username, test_password)
        else:
            self.log("警告: 未提供测试用户凭据，部分测试将跳过", "WARNING")
        
        if admin_username and admin_password:
            self.admin_username = admin_username
            self.admin_token = self.login(admin_username, admin_password)
        else:
            self.log("警告: 未提供管理员凭据，增加积分测试将跳过", "WARNING")
        
        # 运行测试
        self.test_get_summary()
        self.test_get_details()
        self.test_get_history()
        self.test_deduct_score()
        self.test_add_score()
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
    parser = argparse.ArgumentParser(description="积分系统API测试脚本")
    parser.add_argument("--base-url", default="http://localhost:8000",
                       help="API基础URL (默认: http://localhost:8000)")
    parser.add_argument("--test-username", default="testuser",
                       help="测试用户名 (默认: testuser)")
    parser.add_argument("--test-password", default="password123",
                       help="测试用户密码 (默认: password123)")
    parser.add_argument("--admin-username", default="admin",
                       help="管理员用户名 (默认: admin)")
    parser.add_argument("--admin-password", default="admin123",
                       help="管理员密码 (默认: admin123)")
    
    args = parser.parse_args()
    
    tester = ScoreAPITester(base_url=args.base_url)
    summary = tester.run_all_tests(
        test_username=args.test_username,
        test_password=args.test_password,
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

