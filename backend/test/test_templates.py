import requests
import json

# 测试模板管理功能
def test_templates():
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
            return
            
        token = response.json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        print("登录成功，开始测试模板管理功能...")
        print(f"使用的token: {token}")
        
        # 获取模板列表
        response = requests.get('http://127.0.0.1:5000/api/admin/templates', headers=headers)
        print(f"获取模板列表状态码: {response.status_code}")
        print(f"模板列表响应: {response.text}")
        
        # 测试创建模板（需要实际文件上传）
        # 这里我们只测试删除功能（如果存在模板的话）
        
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_templates()