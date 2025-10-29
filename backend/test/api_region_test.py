import requests
import os

def test_region_merge_api():
    try:
        # 假设后端运行在本地5000端口
        base_url = "http://127.0.0.1:5000"
        
        # 这里需要替换为实际的模板文件ID
        # 由于我们没有登录和认证信息，这里只是演示API调用方式
        template_id = 1  # 需要替换为实际的模板ID
        
        print("测试区域合并API...")
        
        # 测试不使用区域合并的API调用
        print("\n1. 测试不使用区域合并:")
        response = requests.post(f"{base_url}/admin/files/{template_id}/auto-detect")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"消息: {data.get('message', '无消息')}")
        
        # 测试使用区域合并的API调用
        print("\n2. 测试使用区域合并:")
        response = requests.post(f"{base_url}/admin/files/{template_id}/auto-detect?use_region_merge=true")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"消息: {data.get('message', '无消息')}")
        
        print("\nAPI测试完成")
        
    except Exception as e:
        print(f"测试过程中出错: {e}")

if __name__ == "__main__":
    test_region_merge_api()