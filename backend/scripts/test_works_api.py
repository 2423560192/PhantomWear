#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
作品管理API测试脚本
测试以下API：
1. GET /api/works/ - 作品列表
2. POST /api/works/ - 创建作品
3. GET /api/works/{id}/ - 作品详情
4. PUT /api/works/{id}/ - 更新作品
5. PATCH /api/works/{id}/ - 部分更新作品
6. DELETE /api/works/{id}/ - 删除作品
7. POST /api/works/{id}/download/ - 获取下载令牌
8. GET /api/works/mine/ - 我的作品列表
9. GET /api/works/admin/works/ - 作品列表（管理员）
10. POST /api/works/admin/works/{id}/approve/ - 审核通过作品
11. POST /api/works/admin/works/{id}/block/ - 屏蔽/取消屏蔽作品
12. POST /api/works/admin/works/{id}/reject/ - 拒绝作品
13. GET /api/works/admin/works/pending/ - 待审核作品列表（重点测试）
"""

import requests
import json
import sys
import argparse
from datetime import datetime
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class WorksAPITester:
    """作品管理API测试类"""
    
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
        self.user_username = None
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
    
    def test_api(self, name: str, method: str, url: str, expected_status: int = 200, 
                 params: Dict = None, json_data: Dict = None, description: str = "") -> Dict[str, Any]:
        """
        测试API端点
        
        Args:
            name: 测试名称
            method: HTTP方法
            url: 完整URL
            expected_status: 期望的HTTP状态码
            params: 查询参数
            json_data: JSON请求体
            description: 测试描述
            
        Returns:
            测试结果字典
        """
        self.log(f"\n{'='*60}")
        self.log(f"测试: {name}")
        if description:
            self.log(f"描述: {description}")
        self.log(f"URL: {method} {url}")
        if params:
            self.log(f"参数: {params}")
        if json_data:
            self.log(f"请求体: {json.dumps(json_data, ensure_ascii=False, indent=2)}")
        self.log(f"{'='*60}")
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, params=params, timeout=10)
            elif method.upper() == 'POST':
                response = self.session.post(url, json=json_data, params=params, timeout=10)
            elif method.upper() == 'PUT':
                response = self.session.put(url, json=json_data, params=params, timeout=10)
            elif method.upper() == 'PATCH':
                response = self.session.patch(url, json=json_data, params=params, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, params=params, timeout=10)
            else:
                raise ValueError(f"不支持的HTTP方法: {method}")
            
            result = {
                'name': name,
                'method': method,
                'url': url,
                'status_code': response.status_code,
                'expected_status': expected_status,
                'success': response.status_code == expected_status,
                'response': None,
                'error': None
            }
            
            try:
                result['response'] = response.json()
                if result['success']:
                    self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                    self.log(f"响应: {json.dumps(result['response'], ensure_ascii=False, indent=2)}")
                else:
                    self.log(f"✗ 测试失败: 期望 {expected_status}, 实际 {response.status_code}", "ERROR")
                    self.log(f"响应: {json.dumps(result['response'], ensure_ascii=False, indent=2)}")
            except:
                result['response'] = response.text[:500]  # 限制长度
                if result['success']:
                    self.log(f"✓ 测试通过: HTTP {response.status_code}", "SUCCESS")
                    self.log(f"响应: {result['response']}")
                else:
                    self.log(f"✗ 测试失败: 期望 {expected_status}, 实际 {response.status_code}", "ERROR")
                    self.log(f"响应: {result['response']}")
            
            self.test_results.append(result)
            return result
            
        except Exception as e:
            error_msg = str(e)
            self.log(f"✗ 测试异常: {error_msg}", "ERROR")
            result = {
                'name': name,
                'method': method,
                'url': url,
                'status_code': None,
                'expected_status': expected_status,
                'success': False,
                'response': None,
                'error': error_msg
            }
            self.test_results.append(result)
            return result
    
    def test_work_list(self):
        """测试作品列表"""
        url = urljoin(self.base_url, "/api/works/")
        return self.test_api(
            name="获取作品列表",
            method="GET",
            url=url,
            expected_status=200,
            params={"page": 1, "page_size": 10},
            description="获取公开作品列表（无需认证）"
        )
    
    def test_create_work(self, token: str) -> Optional[int]:
        """测试创建作品"""
        url = urljoin(self.base_url, "/api/works/")
        work_data = {
            "title": f"测试作品_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "description": "这是一个测试作品",
            "cover_url": "https://example.com/cover.jpg",
            "file_url": "https://example.com/file.jpg",
            "category": "测试分类",
            "ai_type": "测试AI",
            "tags": ["测试", "API"],
            "price": 100,
            "visibility": "public"
        }
        
        result = self.test_api(
            name="创建作品",
            method="POST",
            url=url,
            expected_status=201,
            json_data=work_data,
            description="创建新作品（默认状态为pending）"
        )
        
        if result['success'] and result['response']:
            response_data = result['response']
            # 处理不同的响应格式
            if isinstance(response_data, dict):
                if 'data' in response_data and isinstance(response_data['data'], dict):
                    work_id = response_data['data'].get('id')
                elif 'id' in response_data:
                    work_id = response_data.get('id')
                else:
                    work_id = None
                
                if work_id:
                    self.test_works.append(work_id)
                    self.log(f"✓ 创建的作品ID: {work_id}", "SUCCESS")
                    return work_id
        
        return None
    
    def test_work_detail(self, work_id: int):
        """测试作品详情"""
        url = urljoin(self.base_url, f"/api/works/{work_id}/")
        return self.test_api(
            name="获取作品详情",
            method="GET",
            url=url,
            expected_status=200,
            description="获取作品详细信息（无需认证）"
        )
    
    def test_update_work(self, work_id: int, token: str):
        """测试更新作品"""
        url = urljoin(self.base_url, f"/api/works/{work_id}/")
        update_data = {
            "title": f"更新后的标题_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "description": "更新后的描述",
            "cover_url": "https://example.com/cover_updated.jpg",
            "file_url": "https://example.com/file_updated.jpg",
            "category": "更新分类",
            "ai_type": "更新AI",
            "tags": ["更新", "标签"],
            "price": 200,
            "visibility": "public"
        }
        return self.test_api(
            name="更新作品（PUT）",
            method="PUT",
            url=url,
            expected_status=200,
            json_data=update_data,
            description="完整更新作品信息"
        )
    
    def test_partial_update_work(self, work_id: int, token: str):
        """测试部分更新作品"""
        url = urljoin(self.base_url, f"/api/works/{work_id}/")
        update_data = {
            "description": f"部分更新描述_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        }
        return self.test_api(
            name="部分更新作品（PATCH）",
            method="PATCH",
            url=url,
            expected_status=200,
            json_data=update_data,
            description="部分更新作品信息"
        )
    
    def test_my_works(self, token: str):
        """测试我的作品列表"""
        url = urljoin(self.base_url, "/api/works/mine/")
        return self.test_api(
            name="我的作品列表",
            method="GET",
            url=url,
            expected_status=200,
            params={"page": 1, "page_size": 10},
            description="获取当前用户的所有作品"
        )
    
    def test_download_token(self, work_id: int, token: str):
        """测试获取下载令牌"""
        url = urljoin(self.base_url, f"/api/works/{work_id}/download/")
        return self.test_api(
            name="获取下载令牌",
            method="POST",
            url=url,
            expected_status=200,
            description="获取作品下载临时令牌"
        )
    
    def test_admin_work_list(self, admin_token: str):
        """测试管理员作品列表"""
        url = urljoin(self.base_url, "/api/works/admin/works/")
        return self.test_api(
            name="作品列表（管理员）",
            method="GET",
            url=url,
            expected_status=200,
            params={"page": 1, "page_size": 10},
            description="管理员查看所有作品列表"
        )
    
    def test_admin_pending_works(self, admin_token: str):
        """测试待审核作品列表（重点测试）"""
        url = urljoin(self.base_url, "/api/works/admin/works/pending/")
        return self.test_api(
            name="待审核作品列表",
            method="GET",
            url=url,
            expected_status=200,
            params={"page": 1, "page_size": 10},
            description="获取所有待审核的作品列表（重点测试）"
        )
    
    def test_admin_approve_work(self, work_id: int, admin_token: str):
        """测试审核通过作品"""
        url = urljoin(self.base_url, f"/api/works/admin/works/{work_id}/approve/")
        return self.test_api(
            name="审核通过作品",
            method="POST",
            url=url,
            expected_status=200,
            json_data={"comment": "审核通过，内容符合规范"},
            description="管理员审核通过作品"
        )
    
    def test_admin_reject_work(self, work_id: int, admin_token: str):
        """测试拒绝作品"""
        url = urljoin(self.base_url, f"/api/works/admin/works/{work_id}/reject/")
        return self.test_api(
            name="拒绝作品",
            method="POST",
            url=url,
            expected_status=200,
            json_data={"reason": "内容不符合规范"},
            description="管理员拒绝作品审核"
        )
    
    def test_admin_block_work(self, work_id: int, admin_token: str):
        """测试屏蔽作品"""
        url = urljoin(self.base_url, f"/api/works/admin/works/{work_id}/block/")
        return self.test_api(
            name="屏蔽作品",
            method="POST",
            url=url,
            expected_status=200,
            json_data={"action": "block", "reason": "违规内容"},
            description="管理员屏蔽作品"
        )
    
    def test_admin_unblock_work(self, work_id: int, admin_token: str):
        """测试取消屏蔽作品"""
        url = urljoin(self.base_url, f"/api/works/admin/works/{work_id}/block/")
        return self.test_api(
            name="取消屏蔽作品",
            method="POST",
            url=url,
            expected_status=200,
            json_data={"action": "unblock"},
            description="管理员取消屏蔽作品"
        )
    
    def test_delete_work(self, work_id: int, token: str):
        """测试删除作品"""
        url = urljoin(self.base_url, f"/api/works/{work_id}/")
        return self.test_api(
            name="删除作品",
            method="DELETE",
            url=url,
            expected_status=204,
            description="删除作品（仅作者可删除）"
        )
    
    def run_all_tests(self, user_username: str, user_password: str, 
                     admin_username: str, admin_password: str):
        """
        运行所有测试
        
        Args:
            user_username: 普通用户名
            user_password: 普通用户密码
            admin_username: 管理员用户名
            admin_password: 管理员密码
        """
        self.log("\n" + "="*60)
        self.log("开始作品管理API测试", "SUCCESS")
        self.log("="*60)
        
        # 1. 登录普通用户
        self.log("\n[步骤 1] 登录普通用户")
        self.user_token = self.login(user_username, user_password)
        if not self.user_token:
            self.log("无法登录普通用户，测试终止", "ERROR")
            return
        self.user_username = user_username
        self.set_auth_token(self.user_token)
        
        # 2. 登录管理员
        self.log("\n[步骤 2] 登录管理员")
        self.admin_token = self.login(admin_username, admin_password)
        if not self.admin_token:
            self.log("无法登录管理员，部分测试将跳过", "WARNING")
        else:
            self.admin_username = admin_username
        
        # 3. 测试作品列表（无需认证）
        self.log("\n[步骤 3] 测试作品列表（公开接口）")
        self.session.headers.pop("Authorization", None)  # 移除认证
        self.test_work_list()
        
        # 4. 创建作品
        self.log("\n[步骤 4] 测试创建作品")
        self.set_auth_token(self.user_token)
        work_id = self.test_create_work(self.user_token)
        
        if not work_id:
            self.log("创建作品失败，部分测试将跳过", "WARNING")
        else:
            # 5. 测试作品详情（使用作者身份，因为待审核作品不允许未登录用户查看）
            self.log("\n[步骤 5] 测试作品详情")
            self.set_auth_token(self.user_token)  # 使用作者身份查看
            self.test_work_detail(work_id)
            
            # 6. 测试我的作品列表
            self.log("\n[步骤 6] 测试我的作品列表")
            self.set_auth_token(self.user_token)
            self.test_my_works(self.user_token)
            
            # 7. 测试更新作品
            self.log("\n[步骤 7] 测试更新作品")
            self.test_update_work(work_id, self.user_token)
            self.test_partial_update_work(work_id, self.user_token)
            
            # 8. 测试管理员接口
            if self.admin_token:
                self.log("\n[步骤 8] 测试管理员接口")
                self.set_auth_token(self.admin_token)
                
                # 8.1 测试管理员作品列表
                self.test_admin_work_list(self.admin_token)
                
                # 8.2 测试待审核作品列表（重点）
                self.log("\n[重点测试] 待审核作品列表")
                pending_result = self.test_admin_pending_works(self.admin_token)
                
                # 8.3 测试审核通过
                self.log("\n[步骤 8.3] 测试审核通过作品")
                self.test_admin_approve_work(work_id, self.admin_token)
                
                # 8.4 再次测试待审核列表（应该减少）
                self.log("\n[验证] 审核后再次查询待审核列表")
                self.test_admin_pending_works(self.admin_token)
                
                # 8.5 创建新作品用于测试拒绝和屏蔽
                self.log("\n[步骤 8.5] 创建新作品用于测试拒绝和屏蔽")
                self.set_auth_token(self.user_token)
                work_id2 = self.test_create_work(self.user_token)
                
                if work_id2:
                    self.set_auth_token(self.admin_token)
                    # 8.6 测试拒绝作品
                    self.log("\n[步骤 8.6] 测试拒绝作品")
                    self.test_admin_reject_work(work_id2, self.admin_token)
                    
                    # 8.7 创建新作品用于测试屏蔽
                    self.log("\n[步骤 8.7] 创建新作品用于测试屏蔽")
                    self.set_auth_token(self.user_token)
                    work_id3 = self.test_create_work(self.user_token)
                    
                    if work_id3:
                        self.set_auth_token(self.admin_token)
                        # 8.8 测试屏蔽作品
                        self.log("\n[步骤 8.8] 测试屏蔽作品")
                        self.test_admin_approve_work(work_id3, self.admin_token)  # 先审核通过
                        self.test_admin_block_work(work_id3, self.admin_token)
                        self.test_admin_unblock_work(work_id3, self.admin_token)
            
            # 9. 测试下载令牌
            if work_id:
                self.log("\n[步骤 9] 测试获取下载令牌")
                self.set_auth_token(self.user_token)
                self.test_download_token(work_id, self.user_token)
            
            # 10. 测试删除作品（可选，会删除测试数据）
            # self.log("\n[步骤 10] 测试删除作品")
            # self.test_delete_work(work_id, self.user_token)
        
        # 输出测试总结
        self.print_summary()
    
    def print_summary(self):
        """打印测试总结"""
        self.log("\n" + "="*60)
        self.log("测试总结", "SUCCESS")
        self.log("="*60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r['success'])
        failed = total - passed
        
        self.log(f"总测试数: {total}")
        self.log(f"通过: {passed}", "SUCCESS" if passed > 0 else "INFO")
        self.log(f"失败: {failed}", "ERROR" if failed > 0 else "INFO")
        
        if failed > 0:
            self.log("\n失败的测试:", "ERROR")
            for result in self.test_results:
                if not result['success']:
                    status_code = result.get('status_code')
                    error_msg = result.get('error', f'HTTP {status_code}' if status_code else '未知错误')
                    self.log(f"  - {result['name']}: {error_msg}", "ERROR")
        
        # 重点检查待审核作品列表
        pending_tests = [r for r in self.test_results if '待审核' in r['name']]
        if pending_tests:
            self.log("\n待审核作品列表测试详情:", "INFO")
            for test in pending_tests:
                status = "✓" if test['success'] else "✗"
                self.log(f"  {status} {test['name']}: {test.get('status_code', 'N/A')}")
                if test['response']:
                    if isinstance(test['response'], dict):
                        if 'results' in test['response']:
                            count = len(test['response']['results'])
                            total_count = test['response'].get('count', count)
                            self.log(f"    返回作品数: {count}/{total_count}")
                        elif isinstance(test['response'], list):
                            self.log(f"    返回作品数: {len(test['response'])}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='作品管理API测试脚本')
    parser.add_argument('--base-url', type=str, default='http://localhost:8000',
                       help='API基础URL (默认: http://localhost:8000)')
    parser.add_argument('--user', type=str, required=True,
                       help='普通用户名')
    parser.add_argument('--password', type=str, required=True,
                       help='普通用户密码')
    parser.add_argument('--admin', type=str, required=True,
                       help='管理员用户名')
    parser.add_argument('--admin-password', type=str, required=True,
                       help='管理员密码')
    
    args = parser.parse_args()
    
    tester = WorksAPITester(base_url=args.base_url)
    tester.run_all_tests(
        user_username=args.user,
        user_password=args.password,
        admin_username=args.admin,
        admin_password=args.admin_password
    )
    
    # 返回退出码
    failed_count = sum(1 for r in tester.test_results if not r['success'])
    sys.exit(0 if failed_count == 0 else 1)


if __name__ == '__main__':
    main()

