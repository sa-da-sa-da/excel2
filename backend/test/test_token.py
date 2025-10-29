import requests
import json
import time

def test_token():
    # 1. 先登录获取令牌
    login_url = "http://127.0.0.1:5000/api/auth/login"
    login_payload = {
        "username": "admin",
        "password": "admin123"
    }
    login_headers = {
        "Content-Type": "application/json"
    }
    
    print("1. 登录获取令牌...")
    login_response = requests.post(login_url, data=json.dumps(login_payload), headers=login_headers)
    print(f"登录状态码: {login_response.status_code}")
    
    if login_response.status_code != 200:
        print("登录失败，无法继续测试")
        print(f"错误信息: {login_response.text}")
        return
    
    # 获取访问令牌
    response_data = login_response.json()
    access_token = response_data.get('access_token')
    if not access_token:
        print("未获取到访问令牌")
        return
    
    print(f"访问令牌: {access_token[:20]}...")  # 只显示前20个字符
    
    # 2. 使用令牌访问受保护的API
    reports_url = "http://127.0.0.1:5000/api/student/reports"
    reports_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print("\n2. 第一次访问学生报告API...")
    reports_response = requests.get(reports_url, headers=reports_headers)
    print(f"第一次报告API状态码: {reports_response.status_code}")
    
    # 3. 等待几秒后再次访问
    print("\n3. 等待5秒后再次访问...")
    time.sleep(5)
    
    print("4. 第二次访问学生报告API...")
    reports_response2 = requests.get(reports_url, headers=reports_headers)
    print(f"第二次报告API状态码: {reports_response2.status_code}")
    
    if reports_response2.status_code == 200:
        print("令牌正常工作")
    else:
        print(f"第二次访问失败: {reports_response2.text}")

if __name__ == "__main__":
    test_token()