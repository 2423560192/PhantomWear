#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
作品互动API测试脚本
测试以下API：
1. POST /api/works/{id}/favorite/ - 收藏/取消收藏
2. GET /api/works/{id}/favorites/ - 获取作品收藏用户列表
3. POST /api/works/{id}/like/ - 点赞/取消点赞
4. GET /api/works/{id}/likes/ - 获取作品点赞列表
5. GET /api/works/favorites/ - 获取用户收藏列表
"""

import requests
import json
import sys
import argparse
from datetime import datetime
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class WorksInteractionsAPITester:
    """作品互动API测试类"""
    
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
        self.user2_token = None
        self.user_username = None
        self.user2_username = None
        self.test_work_id = None
        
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
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})
        else:
            self.session.headers.pop("Authorization", None)
    
    def create_test_work(self, token: str) -> Optional[int]:
        """
        创建测试作品
        
        Args:
            token: 用户token
            
        Returns:
            作品ID或None
        """
        url = urljoin(self.base_url, "/api/works/")
        self.set_auth_token(token)
        
        work_data = {
            "title": f"测试作品_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "description": "这是一个用于测试互动的作品",
            "cover_url": "https://example.com/cover.jpg",
            "file_url": "https://example.com/file.jpg",
            "category": "测试分类",
            "ai_type": "测试AI",
            "tags": ["测试", "互动"],
            "price": 0,
            "visibility": "public"
        }
        
        try:
            response = self.session.post(url, json=work_data, timeout=10)
            if response.status_code == 201:
                data = response.json()
                work_id = data.get("id")
                self.log(f"✓ 创建测试作品成功: ID={work_id}", "SUCCESS")
                return work_id
            else:
                self.log(f"✗ 创建测试作品失败: HTTP {response.status_code}", "ERROR")
                try:
                    error_data = response.json()
                    self.log(f"  错误信息: {json.dumps(error_data, ensure_ascii=False, indent=2)}", "ERROR")
                except:
                    pass
                return None
        except Exception as e:
            self.log(f"✗ 创建测试作品异常: {str(e)}", "ERROR")
            return None
    
    def approve_work(self, work_id: int, admin_token: str) -> bool:
        """
        审核通过作品（需要管理员权限）
        
        Args:
            work_id: 作品ID
            admin_token: 管理员token
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, f"/api/works/admin/works/{work_id}/approve/")
        self.set_auth_token(admin_token)
        
        try:
            response = self.session.post(url, json={"comment": "测试审核通过"}, timeout=10)
            if response.status_code == 200:
                self.log(f"✓ 审核通过作品成功: ID={work_id}", "SUCCESS")
                return True
            else:
                self.log(f"✗ 审核通过作品失败: HTTP {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"✗ 审核通过作品异常: {str(e)}", "ERROR")
            return False
    
    def test_favorite_toggle(self, work_id: int, action: str = "favorite") -> bool:
        """
        测试收藏/取消收藏
        
        Args:
            work_id: 作品ID
            action: 操作类型 (favorite/unfavorite)
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, f"/api/works/{work_id}/favorite/")
        
        self.log(f"\n{'='*60}")
        self.log(f"测试: {'收藏' if action == 'favorite' else '取消收藏'}作品")
        self.log(f"描述: {'收藏作品' if action == 'favorite' else '取消收藏作品'}")
        self.log(f"URL: POST {url}")
        self.log(f"请求体: {{'action': '{action}'}}")
        self.log(f"{'='*60}")
        
        try:
            response = self.session.post(url, json={"action": action}, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                    self.log(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
                    self.test_results.append({"test": f"收藏/取消收藏 ({action})", "status": "PASS", "code": response.status_code})
                    return True
                else:
                    self.log(f"✗ 测试失败: {data.get('message', '未知错误')}", "ERROR")
                    self.test_results.append({"test": f"收藏/取消收藏 ({action})", "status": "FAIL", "code": response.status_code})
                    return False
            else:
                try:
                    error_data = response.json()
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                    self.log(f"响应: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                self.test_results.append({"test": f"收藏/取消收藏 ({action})", "status": "FAIL", "code": response.status_code})
                return False
        except Exception as e:
            self.log(f"✗ 测试异常: {str(e)}", "ERROR")
            self.test_results.append({"test": f"收藏/取消收藏 ({action})", "status": "ERROR", "code": 0})
            return False
    
    def test_like_toggle(self, work_id: int, action: str = "like") -> bool:
        """
        测试点赞/取消点赞
        
        Args:
            work_id: 作品ID
            action: 操作类型 (like/unlike)
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, f"/api/works/{work_id}/like/")
        
        self.log(f"\n{'='*60}")
        self.log(f"测试: {'点赞' if action == 'like' else '取消点赞'}作品")
        self.log(f"描述: {'点赞作品' if action == 'like' else '取消点赞作品'}")
        self.log(f"URL: POST {url}")
        self.log(f"请求体: {{'action': '{action}'}}")
        self.log(f"{'='*60}")
        
        try:
            response = self.session.post(url, json={"action": action}, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("success"):
                    self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                    self.log(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
                    self.test_results.append({"test": f"点赞/取消点赞 ({action})", "status": "PASS", "code": response.status_code})
                    return True
                else:
                    self.log(f"✗ 测试失败: {data.get('message', '未知错误')}", "ERROR")
                    self.test_results.append({"test": f"点赞/取消点赞 ({action})", "status": "FAIL", "code": response.status_code})
                    return False
            else:
                try:
                    error_data = response.json()
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                    self.log(f"响应: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                self.test_results.append({"test": f"点赞/取消点赞 ({action})", "status": "FAIL", "code": response.status_code})
                return False
        except Exception as e:
            self.log(f"✗ 测试异常: {str(e)}", "ERROR")
            self.test_results.append({"test": f"点赞/取消点赞 ({action})", "status": "ERROR", "code": 0})
            return False
    
    def test_work_favorites_list(self, work_id: int) -> bool:
        """
        测试获取作品收藏用户列表
        
        Args:
            work_id: 作品ID
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, f"/api/works/{work_id}/favorites/")
        
        self.log(f"\n{'='*60}")
        self.log("测试: 获取作品收藏用户列表")
        self.log("描述: 获取指定作品的所有收藏用户列表")
        self.log(f"URL: GET {url}")
        self.log(f"{'='*60}")
        
        try:
            # 移除认证，测试公开访问
            self.session.headers.pop("Authorization", None)
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                self.log(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
                count = len(data.get("results", [])) if isinstance(data, dict) else len(data) if isinstance(data, list) else 0
                self.log(f"收藏用户数: {count}")
                self.test_results.append({"test": "获取作品收藏用户列表", "status": "PASS", "code": response.status_code})
                return True
            else:
                try:
                    error_data = response.json()
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                    self.log(f"响应: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                self.test_results.append({"test": "获取作品收藏用户列表", "status": "FAIL", "code": response.status_code})
                return False
        except Exception as e:
            self.log(f"✗ 测试异常: {str(e)}", "ERROR")
            self.test_results.append({"test": "获取作品收藏用户列表", "status": "ERROR", "code": 0})
            return False
    
    def test_work_likes_list(self, work_id: int) -> bool:
        """
        测试获取作品点赞列表
        
        Args:
            work_id: 作品ID
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, f"/api/works/{work_id}/likes/")
        
        self.log(f"\n{'='*60}")
        self.log("测试: 获取作品点赞列表")
        self.log("描述: 获取指定作品的所有点赞用户列表")
        self.log(f"URL: GET {url}")
        self.log(f"{'='*60}")
        
        try:
            # 移除认证，测试公开访问
            self.session.headers.pop("Authorization", None)
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                self.log(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
                count = len(data.get("results", [])) if isinstance(data, dict) else len(data) if isinstance(data, list) else 0
                self.log(f"点赞用户数: {count}")
                self.test_results.append({"test": "获取作品点赞列表", "status": "PASS", "code": response.status_code})
                return True
            else:
                try:
                    error_data = response.json()
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                    self.log(f"响应: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                self.test_results.append({"test": "获取作品点赞列表", "status": "FAIL", "code": response.status_code})
                return False
        except Exception as e:
            self.log(f"✗ 测试异常: {str(e)}", "ERROR")
            self.test_results.append({"test": "获取作品点赞列表", "status": "ERROR", "code": 0})
            return False
    
    def test_user_favorites_list(self, token: str, username: str = None) -> bool:
        """
        测试获取用户收藏列表
        
        Args:
            token: 用户token
            username: 可选，指定用户名（管理员可查看其他用户）
            
        Returns:
            是否成功
        """
        url = urljoin(self.base_url, "/api/works/favorites/")
        if username:
            url += f"?username={username}"
        
        self.log(f"\n{'='*60}")
        self.log("测试: 获取用户收藏列表")
        self.log(f"描述: 获取{'指定用户' if username else '当前用户'}的收藏作品列表")
        self.log(f"URL: GET {url}")
        self.log(f"{'='*60}")
        
        self.set_auth_token(token)
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                self.log(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
                count = len(data.get("results", [])) if isinstance(data, dict) else len(data) if isinstance(data, list) else 0
                self.log(f"收藏作品数: {count}")
                self.test_results.append({"test": "获取用户收藏列表", "status": "PASS", "code": response.status_code})
                return True
            else:
                try:
                    error_data = response.json()
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                    self.log(f"响应: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    self.log(f"✗ 测试失败: HTTP {response.status_code}", "ERROR")
                self.test_results.append({"test": "获取用户收藏列表", "status": "FAIL", "code": response.status_code})
                return False
        except Exception as e:
            self.log(f"✗ 测试异常: {str(e)}", "ERROR")
            self.test_results.append({"test": "获取用户收藏列表", "status": "ERROR", "code": 0})
            return False
    
    def run_all_tests(self, user: str, password: str, user2: str = None, password2: str = None, admin: str = None, admin_password: str = None):
        """
        运行所有测试
        
        Args:
            user: 测试用户1用户名
            password: 测试用户1密码
            user2: 测试用户2用户名（可选）
            password2: 测试用户2密码（可选）
            admin: 管理员用户名（可选，用于审核作品）
            admin_password: 管理员密码（可选）
        """
        self.log("\n" + "="*60)
        self.log("开始测试作品互动API")
        self.log("="*60)
        
        # 1. 登录用户1
        self.log("\n[步骤 1] 登录用户1")
        self.user_token = self.login(user, password)
        if not self.user_token:
            self.log("用户1登录失败，测试终止", "ERROR")
            return
        self.user_username = user
        self.set_auth_token(self.user_token)
        
        # 2. 创建测试作品
        self.log("\n[步骤 2] 创建测试作品")
        self.test_work_id = self.create_test_work(self.user_token)
        if not self.test_work_id:
            self.log("创建测试作品失败，部分测试将跳过", "WARNING")
            return
        
        # 3. 审核通过作品（如果需要）
        if admin and admin_password:
            self.log("\n[步骤 3] 审核通过作品")
            admin_token = self.login(admin, admin_password)
            if admin_token:
                self.approve_work(self.test_work_id, admin_token)
                # 恢复用户1的token
                self.set_auth_token(self.user_token)
        
        # 4. 测试收藏功能
        self.log("\n[步骤 4] 测试收藏功能")
        self.set_auth_token(self.user_token)
        self.test_favorite_toggle(self.test_work_id, "favorite")
        
        # 5. 测试点赞功能
        self.log("\n[步骤 5] 测试点赞功能")
        self.set_auth_token(self.user_token)
        self.test_like_toggle(self.test_work_id, "like")
        
        # 6. 测试获取作品收藏用户列表
        self.log("\n[步骤 6] 测试获取作品收藏用户列表")
        self.test_work_favorites_list(self.test_work_id)
        
        # 7. 测试获取作品点赞列表
        self.log("\n[步骤 7] 测试获取作品点赞列表")
        self.test_work_likes_list(self.test_work_id)
        
        # 8. 测试获取用户收藏列表
        self.log("\n[步骤 8] 测试获取用户收藏列表")
        self.set_auth_token(self.user_token)
        self.test_user_favorites_list(self.user_token)
        
        # 9. 测试用户2的互动（如果提供了用户2）
        if user2 and password2:
            self.log("\n[步骤 9] 测试用户2的互动")
            self.user2_token = self.login(user2, password2)
            if self.user2_token:
                self.user2_username = user2
                self.set_auth_token(self.user2_token)
                
                # 用户2收藏
                self.test_favorite_toggle(self.test_work_id, "favorite")
                # 用户2点赞
                self.test_like_toggle(self.test_work_id, "like")
                
                # 再次查看收藏和点赞列表
                self.log("\n[步骤 9.1] 验证用户2的互动")
                self.test_work_favorites_list(self.test_work_id)
                self.test_work_likes_list(self.test_work_id)
        
        # 10. 测试取消收藏
        self.log("\n[步骤 10] 测试取消收藏")
        self.set_auth_token(self.user_token)
        self.test_favorite_toggle(self.test_work_id, "unfavorite")
        
        # 11. 测试取消点赞
        self.log("\n[步骤 11] 测试取消点赞")
        self.set_auth_token(self.user_token)
        self.test_like_toggle(self.test_work_id, "unlike")
        
        # 12. 最终验证
        self.log("\n[步骤 12] 最终验证")
        self.test_work_favorites_list(self.test_work_id)
        self.test_work_likes_list(self.test_work_id)
        self.set_auth_token(self.user_token)
        self.test_user_favorites_list(self.user_token)
        
        # 打印测试总结
        self.print_summary()
    
    def print_summary(self):
        """打印测试总结"""
        self.log("\n" + "="*60)
        self.log("测试总结")
        self.log("="*60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r["status"] == "PASS")
        failed = sum(1 for r in self.test_results if r["status"] == "FAIL")
        errors = sum(1 for r in self.test_results if r["status"] == "ERROR")
        
        self.log(f"总测试数: {total}")
        self.log(f"通过: {passed}", "SUCCESS" if passed > 0 else "INFO")
        self.log(f"失败: {failed}", "ERROR" if failed > 0 else "INFO")
        self.log(f"错误: {errors}", "ERROR" if errors > 0 else "INFO")
        
        if failed > 0 or errors > 0:
            self.log("\n失败的测试:")
            for result in self.test_results:
                if result["status"] != "PASS":
                    self.log(f"  ✗ {result['test']}: {result['status']} (HTTP {result['code']})", "ERROR")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="作品互动API测试脚本")
    parser.add_argument("--user", required=True, help="测试用户1用户名")
    parser.add_argument("--password", required=True, help="测试用户1密码")
    parser.add_argument("--user2", help="测试用户2用户名（可选）")
    parser.add_argument("--password2", help="测试用户2密码（可选）")
    parser.add_argument("--admin", help="管理员用户名（可选，用于审核作品）")
    parser.add_argument("--admin-password", help="管理员密码（可选）")
    parser.add_argument("--base-url", default="http://localhost:8000", help="API基础URL")
    
    args = parser.parse_args()
    
    tester = WorksInteractionsAPITester(base_url=args.base_url)
    tester.run_all_tests(
        user=args.user,
        password=args.password,
        user2=args.user2,
        password2=args.password2,
        admin=args.admin,
        admin_password=args.admin_password
    )
    
    # 根据测试结果返回退出码
    failed = sum(1 for r in tester.test_results if r["status"] in ["FAIL", "ERROR"])
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()

