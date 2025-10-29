import requests
import json

# 测试管理员任务管理功能
def test_admin_assignments():
    # 首先登录获取token
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        # 登录
        response = requests.post('http://127.0.0.1:5000/api/auth/login', json=login_data)
        print(f"登录状态码: {response.status_code}")
        print(f"登录响应: {response.text}")
        
        if response.status_code != 200:
            print(f"登录失败: {response.text}")
            return
            
        token = response.json()['access_token']
        headers = {'Authorization': f'Bearer {token}'}
        
        print("登录成功，开始测试任务管理功能...")
        
        # 获取任务列表
        response = requests.get('http://127.0.0.1:5000/api/admin/assignments', headers=headers)
        print(f"获取任务列表状态码: {response.status_code}")
        print(f"任务列表: {response.text}")
        
        # 创建任务
        assignment_data = {
            "title": "测试任务",
            "description": "这是一个测试任务",
            "template_id": 1
        }
        response = requests.post('http://127.0.0.1:5000/api/admin/assignments', 
                                json=assignment_data, headers=headers)
        print(f"创建任务状态码: {response.status_code}")
        print(f"创建任务响应: {response.text}")
        
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_admin_assignments()