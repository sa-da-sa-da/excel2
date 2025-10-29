import requests
import json

# 首先登录获取token
login_data = {
    "username": "admin",
    "password": "admin123"
}

try:
    # 登录
    response = requests.post('http://127.0.0.1:5000/api/auth/login', json=login_data)
    print(f"登录响应状态码: {response.status_code}")
    print(f"登录响应内容: {response.text}")
    
    if response.status_code != 200:
        print(f"登录失败: {response.text}")
        exit(1)
        
    token = response.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    print("登录成功，开始测试用户模板下载功能...")
    print(f"使用的token: {token}")
    
    # 测试用户模板下载
    response = requests.get('http://127.0.0.1:5000/api/admin/users/template', headers=headers)
    print(f"用户模板下载状态码: {response.status_code}")
    print(f"响应头: {response.headers}")
    
    if response.status_code == 200:
        # 保存下载的文件
        with open('downloaded_template.xlsx', 'wb') as f:
            f.write(response.content)
        print("模板文件下载成功并保存为 downloaded_template.xlsx")
    else:
        print(f"下载失败: {response.text}")
        
except Exception as e:
    print(f"测试出错: {e}")
    import traceback
    traceback.print_exc()