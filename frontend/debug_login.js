// 调试登录过程的脚本
console.log('=== 登录调试信息 ===');

// 检查localStorage中的令牌
const token = localStorage.getItem('token');
const user = localStorage.getItem('user');

console.log('令牌存在:', !!token);
console.log('用户信息存在:', !!user);

if (token) {
  console.log('令牌长度:', token.length);
  console.log('令牌前缀:', token.substring(0, 20) + '...');
}

if (user) {
  try {
    const userData = JSON.parse(user);
    console.log('用户信息:', userData);
  } catch (e) {
    console.log('用户信息解析失败:', e);
  }
}

// 检查当前路由
console.log('当前路径:', window.location.pathname);

// 模拟登录过程
async function debugLogin() {
  console.log('=== 模拟登录 ===');
  
  try {
    const response = await fetch('http://127.0.0.1:5000/api/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        username: 'admin',
        password: 'admin123'
      })
    });
    
    console.log('登录响应状态:', response.status);
    
    if (response.ok) {
      const data = await response.json();
      console.log('登录成功数据:', data);
      
      // 保存令牌
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      
      console.log('令牌已保存到localStorage');
      
      // 尝试访问受保护的API
      console.log('=== 测试受保护API ===');
      const apiResponse = await fetch('http://127.0.0.1:5000/api/student/reports', {
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${data.access_token}`,
          'Content-Type': 'application/json'
        }
      });
      
      console.log('API响应状态:', apiResponse.status);
      if (apiResponse.ok) {
        const apiData = await apiResponse.json();
        console.log('API数据:', apiData);
      } else {
        console.log('API错误:', await apiResponse.text());
      }
    } else {
      console.log('登录失败:', await response.text());
    }
  } catch (error) {
    console.log('登录过程出错:', error);
  }
}

// 运行调试
debugLogin();