#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天系统API测试脚本
测试以下API：
1. GET /api/chat/rooms/ - 获取聊天室列表
2. GET /api/chat/rooms/{id}/messages/ - 获取聊天室消息
3. POST /api/chat/rooms/{id}/send/ - 发送消息（HTTP方式）

注意：
- 系统同时支持HTTP和WebSocket两种方式发送消息
- HTTP POST是备用方式，主要用于测试和非实时场景
- WebSocket是实时聊天的主要方式（/ws/chat/{room_id}/），需要WebSocket客户端测试
"""

import requests
import json
import sys
import argparse
from datetime import datetime
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class ChatAPITester:
    """聊天系统API测试类"""
    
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
        self.user_username = None
        self.test_room_id = None  # 存储测试用的聊天室ID
        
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
                if isinstance(response_data, list) and len(response_data) > 0:
                    self.log(f"  返回数据: {len(response_data)} 条记录")
                elif isinstance(response_data, dict):
                    if "data" in response_data:
                        data = response_data["data"]
                        if isinstance(data, list):
                            self.log(f"  返回数据: {len(data)} 条记录")
                        elif isinstance(data, dict):
                            self.log(f"  返回数据: {list(data.keys())}")
                    elif "success" in response_data:
                        self.log(f"  操作结果: {'成功' if response_data.get('success') else '失败'}")
            else:
                self.log(f"  {status_icon} 失败 (期望: {expected_status}, 实际: {response.status_code})", "ERROR")
                if isinstance(response_data, dict):
                    error_msg = response_data.get('message') or response_data.get('detail') or str(response_data)
                    self.log(f"  错误信息: {error_msg}", "ERROR")
            
            self.test_results.append(result)
            return result
            
        except requests.exceptions.RequestException as e:
            self.log(f"  ✗ 请求异常: {str(e)}", "ERROR")
            result = {
                "name": name,
                "method": method,
                "url": url,
                "status_code": None,
                "expected_status": expected_status,
                "passed": False,
                "error": str(e),
                "description": description
            }
            self.test_results.append(result)
            return result
    
    def test_get_rooms(self):
        """测试获取聊天室列表"""
        self.log("")
        self.log("=" * 60)
        self.log("测试获取聊天室列表API")
        self.log("=" * 60)
        
        # 测试1: 获取聊天室列表（正常）
        result = self.test_api(
            name="获取聊天室列表",
            method="GET",
            url="/api/chat/rooms/",
            expected_status=200,
            description="获取所有活跃的聊天室列表"
        )
        
        # 如果成功，保存第一个聊天室ID用于后续测试
        if result["passed"]:
            response_data = result["response"]
            rooms = []
            
            # 处理不同的响应格式
            if isinstance(response_data, list):
                rooms = response_data
            elif isinstance(response_data, dict):
                # 处理分页格式
                if "results" in response_data:
                    rooms = response_data["results"]
                elif "data" in response_data:
                    data = response_data["data"]
                    if isinstance(data, list):
                        rooms = data
                    elif isinstance(data, dict) and "results" in data:
                        rooms = data["results"]
            
            if len(rooms) > 0:
                self.test_room_id = rooms[0].get("id")
                self.log(f"  使用聊天室ID {self.test_room_id} 进行后续测试", "INFO")
            else:
                self.log("  警告：聊天室列表为空，部分测试将被跳过", "WARNING")
        
        # 测试2: 未认证访问（应该返回401）
        self.log("")
        self.log("测试未认证访问")
        # 使用新的session来测试未认证访问，避免cookie干扰
        unauthenticated_session = requests.Session()
        full_url = urljoin(self.base_url, "/api/chat/rooms/")
        try:
            response = unauthenticated_session.get(full_url, timeout=10)
            passed = response.status_code == 401
            status_icon = "✓" if passed else "✗"
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
            else:
                self.log(f"  {status_icon} 失败 (期望: 401, 实际: {response.status_code})", "ERROR")
            self.test_results.append({
                "name": "未认证访问聊天室列表",
                "method": "GET",
                "url": "/api/chat/rooms/",
                "status_code": response.status_code,
                "expected_status": 401,
                "passed": passed,
                "description": "未登录用户应该被拒绝访问"
            })
        except Exception as e:
            self.log(f"  ✗ 请求异常: {str(e)}", "ERROR")
            self.test_results.append({
                "name": "未认证访问聊天室列表",
                "method": "GET",
                "url": "/api/chat/rooms/",
                "status_code": None,
                "expected_status": 401,
                "passed": False,
                "error": str(e),
                "description": "未登录用户应该被拒绝访问"
            })
    
    def test_get_messages(self):
        """测试获取聊天室消息"""
        self.log("")
        self.log("=" * 60)
        self.log("测试获取聊天室消息API")
        self.log("=" * 60)
        
        if not self.test_room_id:
            self.log("  跳过：没有可用的聊天室ID", "WARNING")
            return
        
        # 测试1: 获取消息列表（无限制）
        self.test_api(
            name="获取聊天室消息（无限制）",
            method="GET",
            url=f"/api/chat/rooms/{self.test_room_id}/messages/",
            expected_status=200,
            description="获取指定聊天室的所有消息"
        )
        
        # 测试2: 获取消息列表（限制数量）
        self.test_api(
            name="获取聊天室消息（限制10条）",
            method="GET",
            url=f"/api/chat/rooms/{self.test_room_id}/messages/",
            expected_status=200,
            params={"limit": 10},
            description="限制返回最近10条消息"
        )
        
        # 测试3: 获取消息列表（限制数量边界测试）
        self.test_api(
            name="获取聊天室消息（限制1条）",
            method="GET",
            url=f"/api/chat/rooms/{self.test_room_id}/messages/",
            expected_status=200,
            params={"limit": 1},
            description="限制返回最近1条消息"
        )
        
        # 测试4: 获取消息列表（无效限制值）
        self.test_api(
            name="获取聊天室消息（无效限制值）",
            method="GET",
            url=f"/api/chat/rooms/{self.test_room_id}/messages/",
            expected_status=200,
            params={"limit": "invalid"},
            description="无效的limit参数应该被忽略，返回所有消息"
        )
        
        # 测试5: 获取不存在的聊天室消息
        self.test_api(
            name="获取不存在聊天室的消息",
            method="GET",
            url="/api/chat/rooms/99999/messages/",
            expected_status=404,
            description="不存在的聊天室应该返回404"
        )
        
        # 测试6: 未认证访问
        self.log("")
        self.log("测试未认证访问")
        unauthenticated_session = requests.Session()
        full_url = urljoin(self.base_url, f"/api/chat/rooms/{self.test_room_id}/messages/")
        try:
            response = unauthenticated_session.get(full_url, timeout=10)
            passed = response.status_code == 401
            status_icon = "✓" if passed else "✗"
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
            else:
                self.log(f"  {status_icon} 失败 (期望: 401, 实际: {response.status_code})", "ERROR")
            self.test_results.append({
                "name": "未认证访问聊天室消息",
                "method": "GET",
                "url": f"/api/chat/rooms/{self.test_room_id}/messages/",
                "status_code": response.status_code,
                "expected_status": 401,
                "passed": passed,
                "description": "未登录用户应该被拒绝访问"
            })
        except Exception as e:
            self.log(f"  ✗ 请求异常: {str(e)}", "ERROR")
            self.test_results.append({
                "name": "未认证访问聊天室消息",
                "method": "GET",
                "url": f"/api/chat/rooms/{self.test_room_id}/messages/",
                "status_code": None,
                "expected_status": 401,
                "passed": False,
                "error": str(e),
                "description": "未登录用户应该被拒绝访问"
            })
    
    def test_send_message(self):
        """测试发送消息"""
        self.log("")
        self.log("=" * 60)
        self.log("测试发送消息API")
        self.log("=" * 60)
        
        if not self.test_room_id:
            self.log("  跳过：没有可用的聊天室ID", "WARNING")
            return
        
        # 测试1: 发送普通文本消息
        result = self.test_api(
            name="发送普通文本消息",
            method="POST",
            url=f"/api/chat/rooms/{self.test_room_id}/send/",
            expected_status=201,
            json_data={
                "content": f"测试消息 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            },
            description="发送一条普通文本消息"
        )
        
        # 测试2: 发送带消息类型的消息
        self.test_api(
            name="发送带消息类型的消息",
            method="POST",
            url=f"/api/chat/rooms/{self.test_room_id}/send/",
            expected_status=201,
            json_data={
                "content": "这是一条带类型的消息",
                "message_type": "text"
            },
            description="发送指定消息类型的消息"
        )
        
        # 测试3: 发送带元数据的消息
        self.test_api(
            name="发送带元数据的消息",
            method="POST",
            url=f"/api/chat/rooms/{self.test_room_id}/send/",
            expected_status=201,
            json_data={
                "content": "这是一条带元数据的消息",
                "metadata": {
                    "source": "test",
                    "version": "1.0"
                }
            },
            description="发送包含元数据的消息"
        )
        
        # 测试4: 发送空消息（应该失败）
        self.test_api(
            name="发送空消息",
            method="POST",
            url=f"/api/chat/rooms/{self.test_room_id}/send/",
            expected_status=400,
            json_data={
                "content": ""
            },
            description="空消息应该被拒绝"
        )
        
        # 测试5: 发送超长消息（应该失败）
        self.test_api(
            name="发送超长消息",
            method="POST",
            url=f"/api/chat/rooms/{self.test_room_id}/send/",
            expected_status=400,
            json_data={
                "content": "x" * 2001  # 超过2000字符限制
            },
            description="超过2000字符的消息应该被拒绝"
        )
        
        # 测试6: 发送到不存在的聊天室
        self.test_api(
            name="发送到不存在的聊天室",
            method="POST",
            url="/api/chat/rooms/99999/send/",
            expected_status=404,
            json_data={
                "content": "测试消息"
            },
            description="不存在的聊天室应该返回404"
        )
        
        # 测试7: 未认证访问
        self.log("")
        self.log("测试未认证访问")
        unauthenticated_session = requests.Session()
        full_url = urljoin(self.base_url, f"/api/chat/rooms/{self.test_room_id}/send/")
        try:
            response = unauthenticated_session.post(full_url, json={"content": "测试消息"}, timeout=10)
            passed = response.status_code == 401
            status_icon = "✓" if passed else "✗"
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
            else:
                self.log(f"  {status_icon} 失败 (期望: 401, 实际: {response.status_code})", "ERROR")
            self.test_results.append({
                "name": "未认证发送消息",
                "method": "POST",
                "url": f"/api/chat/rooms/{self.test_room_id}/send/",
                "status_code": response.status_code,
                "expected_status": 401,
                "passed": passed,
                "description": "未登录用户应该被拒绝访问"
            })
        except Exception as e:
            self.log(f"  ✗ 请求异常: {str(e)}", "ERROR")
            self.test_results.append({
                "name": "未认证发送消息",
                "method": "POST",
                "url": f"/api/chat/rooms/{self.test_room_id}/send/",
                "status_code": None,
                "expected_status": 401,
                "passed": False,
                "error": str(e),
                "description": "未登录用户应该被拒绝访问"
            })
    
    def create_test_room(self) -> Optional[int]:
        """
        创建测试聊天室（通过Django管理命令或直接API调用）
        
        Returns:
            聊天室ID或None
        """
        # 注意：这里假设有创建聊天室的API，如果没有，需要通过Django shell创建
        # 暂时返回None，让测试脚本能够处理没有聊天室的情况
        self.log("  提示：如需创建测试聊天室，请使用Django shell或管理后台", "INFO")
        return None
    
    def run_all_tests(self, username: str = "testuser", password: str = "testpass123"):
        """
        运行所有测试
        
        Args:
            username: 测试用户名
            password: 测试用户密码
        """
        self.log("")
        self.log("=" * 60)
        self.log("开始聊天系统API测试")
        self.log("=" * 60)
        self.log(f"API基础URL: {self.base_url}")
        self.log("")
        
        # 登录
        self.user_token = self.login(username, password)
        if not self.user_token:
            self.log("无法获取认证token，部分测试将被跳过", "WARNING")
            # 即使登录失败，也尝试运行一些测试（权限测试）
        else:
            self.set_auth_token(self.user_token)
            self.user_username = username
        
        # 运行测试
        self.test_get_rooms()
        self.test_get_messages()
        self.test_send_message()
        
        # 打印测试摘要
        self.print_summary()
    
    def print_summary(self):
        """打印测试摘要"""
        self.log("")
        self.log("=" * 60)
        self.log("测试摘要")
        self.log("=" * 60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r.get("passed", False))
        failed = total - passed
        
        self.log(f"总测试数: {total}")
        if passed > 0:
            self.log(f"通过: {passed} ✓", "SUCCESS")
        if failed > 0:
            self.log(f"失败: {failed} ✗", "ERROR")
        
        if total > 0:
            pass_rate = (passed / total) * 100
            self.log(f"通过率: {pass_rate:.1f}%")
        
        # 打印失败的测试详情
        failed_tests = [r for r in self.test_results if not r.get("passed", False)]
        if failed_tests:
            self.log("")
            self.log("失败的测试:", "ERROR")
            for test in failed_tests:
                self.log(f"  - {test['name']}: 期望 {test.get('expected_status')}, 实际 {test.get('status_code')}", "ERROR")
        
        self.log("")
        self.log("注意：WebSocket实时聊天功能需要WebSocket客户端测试", "INFO")
        self.log("WebSocket地址: ws://localhost:8000/ws/chat/{room_id}/", "INFO")
        self.log("")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="聊天系统API测试脚本")
    parser.add_argument(
        "--base-url",
        type=str,
        default="http://localhost:8000",
        help="API基础URL（默认: http://localhost:8000）"
    )
    parser.add_argument(
        "--username",
        type=str,
        default="testuser",
        help="测试用户名（默认: testuser）"
    )
    parser.add_argument(
        "--password",
        type=str,
        default="testpass123",
        help="测试用户密码（默认: testpass123）"
    )
    
    args = parser.parse_args()
    
    tester = ChatAPITester(base_url=args.base_url)
    tester.run_all_tests(username=args.username, password=args.password)
    
    # 根据测试结果设置退出码
    failed_count = sum(1 for r in tester.test_results if not r.get("passed", False))
    sys.exit(0 if failed_count == 0 else 1)


if __name__ == "__main__":
    main()

