import requests
import json

def test_jwt():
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
    print(f"登录响应: {login_response.text}")
    
    if login_response.status_code != 200:
        print("登录失败，无法继续测试")
        return
    
    # 获取访问令牌
    access_token = login_response.json().get('access_token')
    if not access_token:
        print("未获取到访问令牌")
        return
    
    print(f"访问令牌: {access_token}")
    
    # 2. 使用令牌访问受保护的API
    reports_url = "http://127.0.0.1:5000/api/student/reports"
    reports_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    print("\n2. 访问学生报告API...")
    reports_response = requests.get(reports_url, headers=reports_headers)
    print(f"报告API状态码: {reports_response.status_code}")
    print(f"报告API响应: {reports_response.text}")

if __name__ == "__main__":
    test_jwt()