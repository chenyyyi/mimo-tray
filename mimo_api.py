# -*- coding: utf-8 -*-
"""
MiMo 平台内部 API 客户端
"""
import requests
import json
from datetime import datetime

BASE_URL = "https://platform.xiaomimimo.com"
API_PREFIX = "/api/v1"

ENDPOINTS = {
    "usage": f"{API_PREFIX}/usage",
    "user_profile": f"{API_PREFIX}/userProfile",
    "balance_alert": f"{API_PREFIX}/balanceAlertConfig",
    "token_plan_usage": f"{API_PREFIX}/tokenPlan/usage",
    "token_plan_status": f"{API_PREFIX}/tokenPlan/subscription/status",
}


class MiMoClient:
    """MiMo 平台 API 客户端"""
    
    def __init__(self, cookies_dict):
        self.cookies = cookies_dict
        self.session = requests.Session()
        self.session.cookies.update(cookies_dict)
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        self.raw_responses = {}
    
    def _get(self, endpoint, params=None):
        url = f"{BASE_URL}{endpoint}"
        try:
            resp = self.session.get(url, params=params, timeout=15)
            data = resp.json()
            self.raw_responses[endpoint] = data
            return data
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "code": -1}
    
    def get_usage(self):
        return self._get(ENDPOINTS["usage"])
    
    def get_user_profile(self):
        return self._get(ENDPOINTS["user_profile"])
    
    def get_token_plan_usage(self):
        return self._get(ENDPOINTS["token_plan_usage"])
    
    def get_token_plan_status(self):
        return self._get(ENDPOINTS["token_plan_status"])
    
    def get_all_info(self):
        result = {
            "timestamp": datetime.now().isoformat(),
            "usage": None,
            "user_profile": None,
            "token_plan_usage": None,
            "token_plan_status": None,
            "error": None
        }
        
        try:
            usage = self.get_usage()
            if usage.get("code") == 401:
                result["error"] = "Cookie 已过期，请重新登录 MiMo 控制台"
                return result
            result["usage"] = usage
            
            result["user_profile"] = self.get_user_profile()
            result["token_plan_usage"] = self.get_token_plan_usage()
            result["token_plan_status"] = self.get_token_plan_status()
            
        except Exception as e:
            result["error"] = str(e)
        
        return result


def parse_summary(data):
    """
    解析 API 返回数据
    实际格式:
    {
      "data": {
        "tokenUsage": {
          "inputToken": 324572910,
          "outputToken": 1789779,
          "cacheToken": 310166579,
          "totalToken": 326362689
        },
        "costUsage": {
          "totalCost": "60.49",
          "currentMonthCost": "27.65"
        }
      }
    }
    """
    summary = {
        "balance": "N/A",
        "consumed_today": "N/A",
        "plan_type": "按量计费",
        "plan_remaining": "N/A",
        "cache_hit_rate": "N/A",
        "total_consumed": "N/A",
        "total_tokens": "N/A",
        "input_tokens": "N/A",
        "output_tokens": "N/A",
        "cache_tokens": "N/A",
        "error": None,
        "raw": data
    }
    
    if not data:
        summary["error"] = "无数据"
        return summary
    
    if data.get("error"):
        summary["error"] = data["error"]
        return summary
    
    # 解析用量数据
    usage = data.get("usage", {})
    if usage and usage.get("code") == 0:
        ud = usage.get("data", {})
        
        # Token 用量
        token_usage = ud.get("tokenUsage", {})
        if token_usage:
            input_token = token_usage.get("inputToken", 0)
            output_token = token_usage.get("outputToken", 0)
            cache_token = token_usage.get("cacheToken", 0)
            total_token = token_usage.get("totalToken", 0)
            
            # 格式化显示
            summary["total_tokens"] = _format_number(total_token)
            summary["input_tokens"] = _format_number(input_token)
            summary["output_tokens"] = _format_number(output_token)
            summary["cache_tokens"] = _format_number(cache_token)
            
            # 计算缓存命中率
            if input_token > 0:
                hit_rate = (cache_token / input_token) * 100
                summary["cache_hit_rate"] = f"{hit_rate:.0f}%"
        
        # 费用
        cost_usage = ud.get("costUsage", {})
        if cost_usage:
            total_cost = cost_usage.get("totalCost", "0")
            month_cost = cost_usage.get("currentMonthCost", "0")
            
            summary["total_consumed"] = f"¥{float(total_cost):.2f}"
            summary["consumed_today"] = f"¥{float(month_cost):.2f}/月"
    
    # 解析用户信息（可能包含余额）
    user_profile = data.get("user_profile", {})
    if user_profile and user_profile.get("code") == 0:
        upd = user_profile.get("data", {})
        # 检查是否有余额字段
        for key in ["balance", "cashBalance", "availableBalance"]:
            if key in upd:
                val = upd[key]
                if isinstance(val, (int, float)):
                    summary["balance"] = f"¥{val:.2f}"
                break
    
    # 解析 Token Plan 数据
    token_usage = data.get("token_plan_usage", {})
    if token_usage and token_usage.get("code") == 0:
        tud = token_usage.get("data", {})
        items = tud.get("monthUsage", {}).get("items")
        if items:
            summary["plan_type"] = "Token Plan"
    
    return summary


def _format_number(num):
    """格式化数字显示"""
    if num >= 100000000:
        return f"{num/100000000:.2f}亿"
    elif num >= 10000:
        return f"{num/10000:.1f}万"
    else:
        return str(int(num))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from cookie_reader_manual import get_cookies
    
    cookies = get_cookies()
    if cookies:
        client = MiMoClient(cookies)
        data = client.get_all_info()
        
        print("=" * 60)
        print("原始 API 响应:")
        print("=" * 60)
        for endpoint, resp in client.raw_responses.items():
            print(f"\n{endpoint}:")
            print(json.dumps(resp, indent=2, ensure_ascii=False))
        
        print("\n" + "=" * 60)
        print("解析后的摘要:")
        print("=" * 60)
        summary = parse_summary(data)
        for k, v in summary.items():
            if k != "raw":
                print(f"  {k}: {v}")
