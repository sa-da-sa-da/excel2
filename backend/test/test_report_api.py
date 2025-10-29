import requests
import json

# 测试报告API
def test_report_api():
    # 假设后端运行在本地5000端口
    base_url = "http://127.0.0.1:5000/api"
    
    # 首先登录获取token（这里需要替换为实际的用户名和密码）
    login_data = {
        "username": "student1",
        "password": "password"
    }
    
    try:
        # 登录
        login_response = requests.post(f"{base_url}/auth/login", json=login_data)
        print("登录响应:", login_response.status_code, login_response.text)
        
        if login_response.status_code == 200:
            token = login_response.json().get('token')
            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
            
            # 获取报告列表
            reports_response = requests.get(f"{base_url}/student/reports", headers=headers)
            print("报告列表响应:", reports_response.status_code, reports_response.text)
            
            if reports_response.status_code == 200 and reports_response.json():
                reports = reports_response.json()
                print("报告列表:", json.dumps(reports, indent=2, ensure_ascii=False))
                
                # 获取第一个报告的详情
                if reports:
                    report_id = reports[0]['id']
                    report_response = requests.get(f"{base_url}/student/reports/{report_id}", headers=headers)
                    print("报告详情响应:", report_response.status_code, report_response.text)
                    
                    if report_response.status_code == 200:
                        report_detail = report_response.json()
                        print("报告详情:", json.dumps(report_detail, indent=2, ensure_ascii=False))
                    else:
                        print("获取报告详情失败")
                else:
                    print("没有报告数据")
            else:
                print("获取报告列表失败或没有报告")
        else:
            print("登录失败")
            
    except Exception as e:
        print(f"测试过程中出错: {e}")

if __name__ == "__main__":
    test_report_api()