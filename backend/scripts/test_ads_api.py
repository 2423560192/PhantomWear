#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广告管理API测试脚本
测试广告系统的所有API端点
"""

import requests
import json
import sys
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from urllib.parse import urljoin


class AdAPITester:
    """广告API测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000", admin_username: str = None, admin_password: str = None):
        """
        初始化测试客户端
        
        Args:
            base_url: API基础URL
            admin_username: 管理员用户名
            admin_password: 管理员密码
        """
        self.base_url = base_url.rstrip('/')
        self.admin_username = admin_username
        self.admin_password = admin_password
        self.token = None
        self.session = requests.Session()
        self.test_results = []
        self.created_ad_ids = []  # 记录创建的广告ID，用于清理
        
    def log(self, message: str, level: str = "INFO"):
        """打印日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
    
    def login(self) -> bool:
        """登录获取管理员token"""
        if not self.admin_username or not self.admin_password:
            self.log("未提供管理员用户名或密码，跳过需要认证的测试", "WARNING")
            return False
        
        url = urljoin(self.base_url, "/api/auth/login/")
        data = {
            "username": self.admin_username,
            "password": self.admin_password
        }
        
        try:
            response = self.session.post(url, json=data, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    self.token = result["data"]["tokens"]["access"]
                    self.session.headers.update({
                        "Authorization": f"Bearer {self.token}"
                    })
                    self.log(f"登录成功: {self.admin_username}", "SUCCESS")
                    return True
                else:
                    self.log(f"登录失败: {result.get('message', '未知错误')}", "ERROR")
                    return False
            else:
                self.log(f"登录失败: HTTP {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"登录异常: {str(e)}", "ERROR")
            return False
    
    def test_api(self, name: str, method: str, url: str, expected_status: int = 200, 
                 data: Dict = None, params: Dict = None, description: str = "", use_auth: bool = True) -> Dict[str, Any]:
        """
        测试API端点
        
        Args:
            name: 测试名称
            method: HTTP方法
            url: 请求URL
            expected_status: 期望的HTTP状态码
            data: 请求数据
            params: 查询参数
            description: 测试描述
            use_auth: 是否使用认证（默认True，公开API应设为False）
            
        Returns:
            测试结果字典
        """
        full_url = urljoin(self.base_url, url)
        self.log(f"测试: {name} - {method} {url}")
        if description:
            self.log(f"  描述: {description}")
        
        # 选择使用的session：公开API不使用认证
        session = self.session if use_auth else requests.Session()
        
        try:
            if method.upper() == "GET":
                response = session.get(full_url, params=params, timeout=10)
            elif method.upper() == "POST":
                response = session.post(full_url, json=data, params=params, timeout=10)
            elif method.upper() == "PUT":
                response = session.put(full_url, json=data, params=params, timeout=10)
            elif method.upper() == "PATCH":
                response = session.patch(full_url, json=data, params=params, timeout=10)
            elif method.upper() == "DELETE":
                response = session.delete(full_url, params=params, timeout=10)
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
                "status_code": response.status_code,
                "expected_status": expected_status,
                "passed": passed,
                "response": response_data,
                "description": description
            }
            
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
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
                "status_code": None,
                "expected_status": expected_status,
                "passed": False,
                "error": str(e),
                "description": description
            }
            self.test_results.append(result)
            return result
    
    def test_public_ad_list(self):
        """测试前台广告列表API"""
        self.log("\n" + "="*60)
        self.log("测试前台广告列表API", "INFO")
        self.log("="*60)
        
        # 1. 获取所有广告（公开API，不使用认证）
        result = self.test_api(
            name="获取广告列表（无筛选）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            description="获取所有活跃的广告",
            use_auth=False
        )
        
        # 2. 按位置筛选（公开API，不使用认证）
        result = self.test_api(
            name="获取广告列表（按位置筛选）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "home_banner"},
            description="获取首页横幅位置的广告",
            use_auth=False
        )
        
        # 3. 限制数量（公开API，不使用认证）
        result = self.test_api(
            name="获取广告列表（限制数量）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"limit": 3},
            description="限制返回3条广告",
            use_auth=False
        )
        
        # 4. 组合筛选（公开API，不使用认证）
        result = self.test_api(
            name="获取广告列表（组合筛选）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "home_sidebar", "limit": 5},
            description="获取首页侧边栏位置，最多5条",
            use_auth=False
        )
        
        return result
    
    def test_ad_click(self, ad_id: int = None):
        """测试广告点击API"""
        self.log("\n" + "="*60)
        self.log("测试广告点击API", "INFO")
        self.log("="*60)
        
        if ad_id is None:
            # 先获取一个广告ID（公开API，不使用认证）
            public_session = requests.Session()
            response = public_session.get(urljoin(self.base_url, "/api/ads/list/"), timeout=10)
            if response.status_code == 200:
                ads = response.json()
                if isinstance(ads, list) and len(ads) > 0:
                    ad_id = ads[0].get("id")
                elif isinstance(ads, dict) and "results" in ads and len(ads["results"]) > 0:
                    ad_id = ads["results"][0].get("id")
        
        if ad_id:
            result = self.test_api(
                name="记录广告点击",
                method="GET",
                url=f"/api/ads/{ad_id}/click/",
                expected_status=200,
                description=f"记录广告ID {ad_id} 的点击",
                use_auth=False  # 广告点击API也是公开的
            )
            return result
        else:
            self.log("  跳过: 没有可用的广告ID", "WARNING")
            return None
    
    def test_admin_ad_list(self):
        """测试管理员广告列表API"""
        self.log("\n" + "="*60)
        self.log("测试管理员广告列表API", "INFO")
        self.log("="*60)
        
        if not self.token:
            self.log("  跳过: 未登录", "WARNING")
            return None
        
        # 1. 获取所有广告
        result = self.test_api(
            name="管理员获取广告列表（无筛选）",
            method="GET",
            url="/api/ads/admin/",
            expected_status=200,
            description="管理员获取所有广告（包括草稿、暂停等）"
        )
        
        # 2. 按位置筛选
        result = self.test_api(
            name="管理员获取广告列表（按位置筛选）",
            method="GET",
            url="/api/ads/admin/",
            expected_status=200,
            params={"position": "home_banner"},
            description="按位置筛选广告"
        )
        
        # 3. 按状态筛选
        result = self.test_api(
            name="管理员获取广告列表（按状态筛选）",
            method="GET",
            url="/api/ads/admin/",
            expected_status=200,
            params={"status": "active"},
            description="只获取活跃状态的广告"
        )
        
        # 4. 组合筛选
        result = self.test_api(
            name="管理员获取广告列表（组合筛选）",
            method="GET",
            url="/api/ads/admin/",
            expected_status=200,
            params={"position": "home_sidebar", "status": "draft"},
            description="组合筛选：首页侧边栏 + 草稿状态"
        )
        
        return result
    
    def test_admin_create_ad(self):
        """测试管理员创建广告API"""
        self.log("\n" + "="*60)
        self.log("测试管理员创建广告API", "INFO")
        self.log("="*60)
        
        if not self.token:
            self.log("  跳过: 未登录", "WARNING")
            return None
        
        # 创建测试广告数据
        now = datetime.now()
        test_data = {
            "title": f"测试广告_{now.strftime('%Y%m%d%H%M%S')}",
            "description": "这是一个测试广告",
            "image_url": "https://example.com/test_ad.jpg",
            "link_url": "https://example.com/test_link",
            "position": "home_banner",
            "status": "active",
            "priority": 10,
            "start_time": None,
            "end_time": None
        }
        
        result = self.test_api(
            name="创建广告（基本）",
            method="POST",
            url="/api/ads/admin/",
            expected_status=201,
            data=test_data,
            description="创建一条基本广告"
        )
        
        # 保存创建的广告ID
        if result.get("passed") and result.get("response", {}).get("id"):
            ad_id = result["response"]["id"]
            self.created_ad_ids.append(ad_id)
            self.log(f"  创建的广告ID: {ad_id}", "INFO")
        
        # 创建带时间范围的广告
        test_data2 = {
            "title": f"测试广告_定时_{now.strftime('%Y%m%d%H%M%S')}",
            "description": "这是一个带时间范围的测试广告",
            "image_url": "https://example.com/test_ad2.jpg",
            "link_url": "https://example.com/test_link2",
            "position": "home_sidebar",
            "status": "active",
            "priority": 5,
            "start_time": (now + timedelta(days=1)).isoformat(),
            "end_time": (now + timedelta(days=30)).isoformat()
        }
        
        result2 = self.test_api(
            name="创建广告（带时间范围）",
            method="POST",
            url="/api/ads/admin/",
            expected_status=201,
            data=test_data2,
            description="创建一条带开始和结束时间的广告"
        )
        
        if result2.get("passed") and result2.get("response", {}).get("id"):
            ad_id = result2["response"]["id"]
            self.created_ad_ids.append(ad_id)
            self.log(f"  创建的广告ID: {ad_id}", "INFO")
        
        # 测试验证错误（结束时间早于开始时间）
        test_data3 = {
            "title": "测试广告_验证错误",
            "image_url": "https://example.com/test_ad3.jpg",
            "position": "home_banner",
            "status": "active",
            "start_time": (now + timedelta(days=10)).isoformat(),
            "end_time": (now + timedelta(days=5)).isoformat()  # 错误：结束时间早于开始时间
        }
        
        result3 = self.test_api(
            name="创建广告（验证错误）",
            method="POST",
            url="/api/ads/admin/",
            expected_status=400,
            data=test_data3,
            description="测试验证：结束时间必须大于开始时间"
        )
        
        return result
    
    def test_admin_ad_detail(self, ad_id: int = None):
        """测试管理员广告详情API"""
        self.log("\n" + "="*60)
        self.log("测试管理员广告详情API", "INFO")
        self.log("="*60)
        
        if not self.token:
            self.log("  跳过: 未登录", "WARNING")
            return None
        
        if ad_id is None:
            # 使用第一个创建的广告ID
            if self.created_ad_ids:
                ad_id = self.created_ad_ids[0]
            else:
                # 尝试获取一个广告ID
                response = self.session.get(urljoin(self.base_url, "/api/ads/admin/"), timeout=10)
                if response.status_code == 200:
                    ads = response.json()
                    if isinstance(ads, list) and len(ads) > 0:
                        ad_id = ads[0].get("id")
                    elif isinstance(ads, dict) and "results" in ads and len(ads["results"]) > 0:
                        ad_id = ads["results"][0].get("id")
        
        if not ad_id:
            self.log("  跳过: 没有可用的广告ID", "WARNING")
            return None
        
        # 1. 获取广告详情
        result = self.test_api(
            name="获取广告详情",
            method="GET",
            url=f"/api/ads/admin/{ad_id}/",
            expected_status=200,
            description=f"获取广告ID {ad_id} 的详细信息"
        )
        
        # 2. 更新广告（PATCH部分更新）
        update_data = {
            "title": "更新后的广告标题",
            "priority": 20
        }
        result2 = self.test_api(
            name="更新广告（部分）",
            method="PATCH",
            url=f"/api/ads/admin/{ad_id}/",
            expected_status=200,
            data=update_data,
            description="使用PATCH部分更新广告"
        )
        
        # 3. 更新广告（PUT完整更新）
        full_update_data = {
            "title": "完整更新的广告标题",
            "description": "完整更新的描述",
            "image_url": "https://example.com/updated_ad.jpg",
            "link_url": "https://example.com/updated_link",
            "position": "works_sidebar",
            "status": "paused",
            "priority": 15
        }
        result3 = self.test_api(
            name="更新广告（完整）",
            method="PUT",
            url=f"/api/ads/admin/{ad_id}/",
            expected_status=200,
            data=full_update_data,
            description="使用PUT完整更新广告"
        )
        
        return result
    
    def test_admin_delete_ad(self, ad_id: int = None):
        """测试管理员删除广告API"""
        self.log("\n" + "="*60)
        self.log("测试管理员删除广告API", "INFO")
        self.log("="*60)
        
        if not self.token:
            self.log("  跳过: 未登录", "WARNING")
            return None
        
        if ad_id is None:
            # 使用最后一个创建的广告ID
            if self.created_ad_ids:
                ad_id = self.created_ad_ids[-1]
            else:
                # 创建一个临时广告用于删除测试
                test_data = {
                    "title": f"待删除的测试广告_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "image_url": "https://example.com/to_delete.jpg",
                    "position": "home_banner",
                    "status": "draft"
                }
                response = self.session.post(
                    urljoin(self.base_url, "/api/ads/admin/"),
                    json=test_data,
                    timeout=10
                )
                if response.status_code == 201:
                    ad_id = response.json().get("id")
        
        if not ad_id:
            self.log("  跳过: 没有可用的广告ID", "WARNING")
            return None
        
        result = self.test_api(
            name="删除广告",
            method="DELETE",
            url=f"/api/ads/admin/{ad_id}/",
            expected_status=204,
            description=f"删除广告ID {ad_id}"
        )
        
        # 验证删除后无法获取
        if result.get("passed"):
            result2 = self.test_api(
                name="验证广告已删除",
                method="GET",
                url=f"/api/ads/admin/{ad_id}/",
                expected_status=404,
                description="验证删除后无法获取该广告"
            )
        
        return result
    
    def test_unauthorized_access(self):
        """测试未授权访问"""
        self.log("\n" + "="*60)
        self.log("测试未授权访问", "INFO")
        self.log("="*60)
        
        # 清除token
        original_token = self.token
        self.token = None
        if "Authorization" in self.session.headers:
            del self.session.headers["Authorization"]
        
        # 测试未登录访问管理接口
        result = self.test_api(
            name="未登录访问管理接口",
            method="GET",
            url="/api/ads/admin/",
            expected_status=401,
            description="测试未登录时访问管理接口应返回401"
        )
        
        # 恢复token
        self.token = original_token
        if self.token:
            self.session.headers.update({
                "Authorization": f"Bearer {self.token}"
            })
        
        return result
    
    def cleanup(self):
        """清理测试数据"""
        self.log("\n" + "="*60)
        self.log("清理测试数据", "INFO")
        self.log("="*60)
        
        if not self.token:
            self.log("  跳过: 未登录，无法清理", "WARNING")
            return
        
        for ad_id in self.created_ad_ids:
            try:
                response = self.session.delete(
                    urljoin(self.base_url, f"/api/ads/admin/{ad_id}/"),
                    timeout=10
                )
                if response.status_code == 204:
                    self.log(f"  已删除广告ID: {ad_id}", "INFO")
                else:
                    self.log(f"  删除广告ID {ad_id} 失败: HTTP {response.status_code}", "WARNING")
            except Exception as e:
                self.log(f"  删除广告ID {ad_id} 异常: {str(e)}", "WARNING")
    
    def print_summary(self):
        """打印测试摘要"""
        self.log("\n" + "="*60)
        self.log("测试摘要", "INFO")
        self.log("="*60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r.get("passed"))
        failed = total - passed
        
        self.log(f"总测试数: {total}")
        self.log(f"通过: {passed} ✓")
        self.log(f"失败: {failed} ✗")
        self.log(f"通过率: {passed/total*100:.1f}%")
        
        if failed > 0:
            self.log("\n失败的测试:", "ERROR")
            for result in self.test_results:
                if not result.get("passed"):
                    self.log(f"  ✗ {result['name']} - {result['method']} {result['url']}", "ERROR")
                    if result.get("error"):
                        self.log(f"    错误: {result['error']}", "ERROR")
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": passed/total*100 if total > 0 else 0
        }
    
    def run_all_tests(self, cleanup: bool = True):
        """运行所有测试"""
        self.log("\n" + "="*60)
        self.log("开始广告管理API测试", "INFO")
        self.log("="*60)
        self.log(f"API基础URL: {self.base_url}")
        self.log(f"管理员用户名: {self.admin_username or '未设置'}")
        
        # 登录
        if self.admin_username and self.admin_password:
            self.login()
        
        # 运行测试
        self.test_public_ad_list()
        self.test_ad_click()
        self.test_admin_ad_list()
        self.test_admin_create_ad()
        
        # 使用创建的广告进行详情和删除测试
        if self.created_ad_ids:
            self.test_admin_ad_detail(self.created_ad_ids[0])
            # 只删除最后一个，保留其他的用于验证
            if len(self.created_ad_ids) > 1:
                self.test_admin_delete_ad(self.created_ad_ids[-1])
        
        self.test_unauthorized_access()
        
        # 打印摘要
        summary = self.print_summary()
        
        # 清理测试数据
        if cleanup:
            self.cleanup()
        
        return summary


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="广告管理API测试脚本")
    parser.add_argument("--base-url", default="http://localhost:8000", help="API基础URL (默认: http://localhost:8000)")
    parser.add_argument("--username", help="管理员用户名")
    parser.add_argument("--password", help="管理员密码")
    parser.add_argument("--no-cleanup", action="store_true", help="不清理测试数据")
    
    args = parser.parse_args()
    
    # 创建测试器
    tester = AdAPITester(
        base_url=args.base_url,
        admin_username=args.username,
        admin_password=args.password
    )
    
    # 运行测试
    try:
        summary = tester.run_all_tests(cleanup=not args.no_cleanup)
        
        # 根据测试结果设置退出码
        sys.exit(0 if summary["failed"] == 0 else 1)
    except KeyboardInterrupt:
        print("\n\n测试被用户中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n测试异常: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

