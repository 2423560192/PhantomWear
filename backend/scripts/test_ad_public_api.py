#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
广告系统公开API测试脚本
专门测试：
1. GET /api/ads/list/ - 获取广告列表
2. GET /api/ads/{id}/click/ - 记录广告点击
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional, List
from urllib.parse import urljoin


class AdPublicAPITester:
    """广告公开API测试类"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        初始化测试客户端
        
        Args:
            base_url: API基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.test_results = []
        self.available_ad_ids = []  # 记录可用的广告ID
        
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
    
    def test_api(self, name: str, method: str, url: str, expected_status: int = 200, 
                 params: Dict = None, description: str = "") -> Dict[str, Any]:
        """
        测试API端点
        
        Args:
            name: 测试名称
            method: HTTP方法
            url: 请求URL
            expected_status: 期望的HTTP状态码
            params: 查询参数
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
                "status_code": response.status_code,
                "expected_status": expected_status,
                "passed": passed,
                "response": response_data,
                "description": description
            }
            
            if passed:
                self.log(f"  {status_icon} 通过 (状态码: {response.status_code})", "SUCCESS")
                # 打印响应摘要
                if isinstance(response_data, list):
                    self.log(f"  返回 {len(response_data)} 条广告", "INFO")
                elif isinstance(response_data, dict):
                    if "data" in response_data:
                        self.log(f"  返回数据: {json.dumps(response_data['data'], ensure_ascii=False)}", "INFO")
                    elif "results" in response_data:
                        self.log(f"  返回 {len(response_data.get('results', []))} 条广告", "INFO")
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
                "status_code": None,
                "expected_status": expected_status,
                "passed": False,
                "error": str(e),
                "description": description
            }
            self.test_results.append(result)
            return result
    
    def test_ad_list(self) -> List[Dict]:
        """
        测试获取广告列表API
        
        Returns:
            广告列表
        """
        self.log("\n" + "="*60)
        self.log("测试广告列表API", "INFO")
        self.log("="*60)
        
        ads = []
        
        # 1. 获取所有广告（无筛选）
        result = self.test_api(
            name="获取广告列表（无筛选）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            description="获取所有活跃的广告"
        )
        if result.get("passed"):
            response_data = result.get("response", {})
            if isinstance(response_data, list):
                ads = response_data
            elif isinstance(response_data, dict) and "results" in response_data:
                ads = response_data["results"]
            # 保存广告ID
            self.available_ad_ids = [ad.get("id") for ad in ads if isinstance(ad, dict) and ad.get("id")]
        
        # 2. 按位置筛选 - 首页横幅
        result = self.test_api(
            name="获取广告列表（按位置筛选 - 首页横幅）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "home_banner"},
            description="获取首页横幅位置的广告"
        )
        
        # 3. 按位置筛选 - 首页侧边栏
        result = self.test_api(
            name="获取广告列表（按位置筛选 - 首页侧边栏）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "home_sidebar"},
            description="获取首页侧边栏位置的广告"
        )
        
        # 4. 按位置筛选 - 作品页侧边栏
        result = self.test_api(
            name="获取广告列表（按位置筛选 - 作品页侧边栏）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "works_sidebar"},
            description="获取作品页侧边栏位置的广告"
        )
        
        # 5. 限制数量
        result = self.test_api(
            name="获取广告列表（限制数量 - 3条）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"limit": 3},
            description="限制返回3条广告"
        )
        
        # 6. 限制数量 - 边界测试
        result = self.test_api(
            name="获取广告列表（限制数量 - 1条）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"limit": 1},
            description="限制返回1条广告"
        )
        
        # 7. 限制数量 - 最大值
        result = self.test_api(
            name="获取广告列表（限制数量 - 20条）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"limit": 20},
            description="限制返回20条广告（最大值）"
        )
        
        # 8. 组合筛选
        result = self.test_api(
            name="获取广告列表（组合筛选）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "home_banner", "limit": 5},
            description="获取首页横幅位置，最多5条"
        )
        
        # 9. 无效位置筛选（应该返回空列表）
        result = self.test_api(
            name="获取广告列表（无效位置）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"position": "invalid_position"},
            description="使用无效的位置参数，应该返回空列表"
        )
        
        # 10. 无效limit参数（应该忽略）
        result = self.test_api(
            name="获取广告列表（无效limit）",
            method="GET",
            url="/api/ads/list/",
            expected_status=200,
            params={"limit": "invalid"},
            description="使用无效的limit参数，应该被忽略"
        )
        
        return ads
    
    def test_ad_click(self, ad_id: int = None) -> Dict[str, Any]:
        """
        测试广告点击API
        
        Args:
            ad_id: 广告ID，如果为None则使用第一个可用广告
            
        Returns:
            测试结果
        """
        self.log("\n" + "="*60)
        self.log("测试广告点击API", "INFO")
        self.log("="*60)
        
        # 如果没有提供广告ID，使用第一个可用广告
        if ad_id is None:
            if self.available_ad_ids:
                ad_id = self.available_ad_ids[0]
            else:
                # 尝试获取一个广告ID
                response = self.session.get(urljoin(self.base_url, "/api/ads/list/"), timeout=10)
                if response.status_code == 200:
                    ads = response.json()
                    if isinstance(ads, list) and len(ads) > 0:
                        ad_id = ads[0].get("id")
                    elif isinstance(ads, dict) and "results" in ads and len(ads["results"]) > 0:
                        ad_id = ads["results"][0].get("id")
        
        if not ad_id:
            self.log("  跳过: 没有可用的广告ID", "WARNING")
            return None
        
        # 1. 正常点击
        result = self.test_api(
            name="记录广告点击（正常）",
            method="GET",
            url=f"/api/ads/{ad_id}/click/",
            expected_status=200,
            description=f"记录广告ID {ad_id} 的点击"
        )
        
        # 验证响应格式
        if result.get("passed"):
            response_data = result.get("response", {})
            if response_data.get("success") and "data" in response_data:
                link_url = response_data["data"].get("link_url")
                self.log(f"  返回链接: {link_url}", "INFO")
        
        # 2. 多次点击（验证点击量增加）
        self.log(f"\n  测试多次点击广告ID {ad_id}", "INFO")
        for i in range(3):
            result = self.test_api(
                name=f"记录广告点击（第{i+1}次）",
                method="GET",
                url=f"/api/ads/{ad_id}/click/",
                expected_status=200,
                description=f"第{i+1}次点击广告ID {ad_id}"
            )
        
        # 3. 无效广告ID
        result = self.test_api(
            name="记录广告点击（无效ID）",
            method="GET",
            url="/api/ads/99999/click/",
            expected_status=404,
            description="使用不存在的广告ID，应该返回404"
        )
        
        # 4. 负数ID
        result = self.test_api(
            name="记录广告点击（负数ID）",
            method="GET",
            url="/api/ads/-1/click/",
            expected_status=404,
            description="使用负数ID，应该返回404"
        )
        
        return result
    
    def print_summary(self):
        """打印测试摘要"""
        self.log("\n" + "="*60)
        self.log("测试摘要", "INFO")
        self.log("="*60)
        
        total = len(self.test_results)
        passed = sum(1 for r in self.test_results if r.get("passed"))
        failed = total - passed
        
        self.log(f"总测试数: {total}")
        self.log(f"通过: {passed} ✓", "SUCCESS" if passed == total else "INFO")
        self.log(f"失败: {failed} ✗", "ERROR" if failed > 0 else "INFO")
        if total > 0:
            pass_rate = passed / total * 100
            self.log(f"通过率: {pass_rate:.1f}%", "SUCCESS" if pass_rate == 100 else "INFO")
        
        if failed > 0:
            self.log("\n失败的测试:", "ERROR")
            for result in self.test_results:
                if not result.get("passed"):
                    self.log(f"  ✗ {result['name']} - {result['method']} {result['url']}", "ERROR")
                    if result.get("error"):
                        self.log(f"    错误: {result['error']}", "ERROR")
                    elif result.get("response"):
                        self.log(f"    响应: {json.dumps(result['response'], ensure_ascii=False, indent=2)}", "ERROR")
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": passed/total*100 if total > 0 else 0
        }
    
    def run_all_tests(self):
        """运行所有测试"""
        self.log("\n" + "="*60)
        self.log("开始广告系统公开API测试", "INFO")
        self.log("="*60)
        self.log(f"API基础URL: {self.base_url}")
        
        # 运行测试
        ads = self.test_ad_list()
        self.test_ad_click()
        
        # 打印摘要
        summary = self.print_summary()
        
        return summary


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="广告系统公开API测试脚本")
    parser.add_argument("--base-url", default="http://localhost:8000", 
                       help="API基础URL (默认: http://localhost:8000)")
    
    args = parser.parse_args()
    
    # 创建测试器
    tester = AdPublicAPITester(base_url=args.base_url)
    
    # 运行测试
    try:
        summary = tester.run_all_tests()
        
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

