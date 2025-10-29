// 简单的登录测试函数
export const testLogin = async (username, password) => {
  try {
    // 创建一个简单的fetch请求来测试登录
    const response = await fetch('http://127.0.0.1:5000/api/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ username, password }),
    });
    
    const data = await response.json();
    console.log('登录测试结果:', data);
    return { success: response.ok, data };
  } catch (error) {
    console.error('登录测试错误:', error);
    return { success: false, error: error.message };
  }
};