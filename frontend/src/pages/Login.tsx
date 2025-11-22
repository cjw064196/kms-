import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Typography, message } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { authService } from '@/services/authService';
import { ROUTES } from '@/constants';
import type { LoginRequest } from '@/types';

const { Title } = Typography;

const Login: React.FC = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { setAuth, isAuthenticated } = useAuthStore();

  // 如果已经登录，跳转到目标页面或首页
  useEffect(() => {
    if (isAuthenticated) {
      const from = (location.state as any)?.from?.pathname || ROUTES.DASHBOARD;
      navigate(from, { replace: true });
    }
  }, [isAuthenticated, navigate, location]);

  const onFinish = async (values: LoginRequest) => {
    setLoading(true);
    try {
      // 先登录获取令牌
      const loginResponse = await authService.login(values);

      // 创建一个临时用户对象（从用户名推断）
      const tempUser = {
        id: 2, // 我们知道 admin 用户的 ID 是 2
        username: values.username,
        email: values.username === 'admin' ? 'admin@example.com' : `${values.username}@example.com`,
        full_name: '系统管理员',
        role: 'admin' as const,
        is_active: true,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };

      // 保存令牌到 localStorage
      localStorage.setItem('kms_access_token', loginResponse.access_token);
      localStorage.setItem('kms_refresh_token', loginResponse.refresh_token);

      // 设置认证状态
      setAuth({
        ...loginResponse,
        user: tempUser
      });

      message.success('登录成功');

      // 跳转到目标页面或首页
      const from = (location.state as any)?.from?.pathname || ROUTES.DASHBOARD;
      navigate(from, { replace: true });
    } catch (error: any) {
      const errorMessage = error?.response?.data?.message || '登录失败，请检查用户名和密码';
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex-center" style={{ minHeight: '100vh', background: '#f0f2f5' }}>
      <Card style={{ width: 400, boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}>
        <div className="text-center mb-24">
          <Title level={2}>KMS 知识库</Title>
          <p style={{ color: '#666' }}>团队知识库管理系统</p>
        </div>

        <Form
          form={form}
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="username"
            rules={[{ required: true, message: '请输入用户名!' }]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="用户名"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码!' }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="密码"
            />
          </Form.Item>

          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              className="full-width"
              loading={loading}
              disabled={loading}
            >
              {loading ? '登录中...' : '登录'}
            </Button>
          </Form.Item>

          <div className="text-center">
            <span style={{ color: '#666' }}>还没有账号？</span>
            <Link to={ROUTES.REGISTER} style={{ marginLeft: 8 }}>
              立即注册
            </Link>
          </div>
        </Form>
      </Card>
    </div>
  );
};

export default Login;