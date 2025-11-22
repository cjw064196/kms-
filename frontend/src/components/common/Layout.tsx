import React, { useState } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import {
  Layout as AntLayout,
  Menu,
  Avatar,
  Dropdown,
  Button,
  Typography,
  theme,
  message
} from 'antd';
import {
  DashboardOutlined,
  FileTextOutlined,
  UploadOutlined,
  SearchOutlined,
  TeamOutlined,
  TagsOutlined,
  HeartOutlined,
  UserOutlined,
  SettingOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
} from '@ant-design/icons';
import { ROUTES } from '@/constants';
import { useAuthStore } from '@/store/authStore';
import { authService } from '@/services/authService';
import ProtectedRoute from './ProtectedRoute';

const { Header, Sider, Content } = AntLayout;
const { Title } = Typography;

const Layout: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { token } = theme.useToken();
  const { user, clearAuth } = useAuthStore();

  // 处理退出登录
  const handleLogout = async () => {
    try {
      await authService.logout();
      clearAuth();
      message.success('退出登录成功');
      navigate(ROUTES.LOGIN);
    } catch (error) {
      // 即使接口调用失败，也清除本地状态
      clearAuth();
      navigate(ROUTES.LOGIN);
    }
  };

  // 菜单项配置
  const menuItems = [
    {
      key: ROUTES.DASHBOARD.slice(1),
      icon: <DashboardOutlined />,
      label: '仪表盘',
    },
    {
      key: ROUTES.DOCUMENTS.slice(1),
      icon: <FileTextOutlined />,
      label: '文档管理',
    },
    {
      key: ROUTES.UPLOAD.slice(1),
      icon: <UploadOutlined />,
      label: '上传文档',
    },
    {
      key: ROUTES.SEARCH.slice(1),
      icon: <SearchOutlined />,
      label: '搜索',
    },
    {
      key: ROUTES.TEAMS.slice(1),
      icon: <TeamOutlined />,
      label: '团队管理',
    },
    {
      key: ROUTES.TAGS.slice(1),
      icon: <TagsOutlined />,
      label: '标签管理',
    },
    {
      key: ROUTES.FAVORITES.slice(1),
      icon: <HeartOutlined />,
      label: '我的收藏',
    },
  ];

  // 用户下拉菜单
  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人资料',
      onClick: () => navigate(ROUTES.PROFILE),
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: '系统设置',
      onClick: () => navigate(ROUTES.ADMIN),
    },
    {
      type: 'divider' as const,
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: handleLogout,
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(`/${key}`);
  };

  // 获取当前选中的菜单项
  const selectedKeys = [location.pathname.slice(1) || 'dashboard'];

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider
        trigger={null}
        collapsible
        collapsed={collapsed}
        width={250}
        style={{
          background: token.colorBgContainer,
          borderRight: `1px solid ${token.colorBorder}`,
        }}
      >
        <div
          style={{
            height: 64,
            padding: '16px',
            borderBottom: `1px solid ${token.colorBorder}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: collapsed ? 'center' : 'flex-start',
          }}
        >
          {!collapsed && (
            <Title level={4} style={{ margin: 0, color: token.colorPrimary }}>
              KMS 知识库
            </Title>
          )}
          {collapsed && (
            <Title level={4} style={{ margin: 0, color: token.colorPrimary }}>
              KMS
            </Title>
          )}
        </div>

        <Menu
          mode="inline"
          selectedKeys={selectedKeys}
          items={menuItems}
          onClick={handleMenuClick}
          style={{ border: 'none' }}
        />
      </Sider>

      <AntLayout>
        <Header
          style={{
            padding: '0 16px',
            background: token.colorBgContainer,
            borderBottom: `1px solid ${token.colorBorder}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <Button
            type="text"
            icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
            onClick={() => setCollapsed(!collapsed)}
            style={{
              fontSize: '16px',
              width: 64,
              height: 64,
            }}
          />

          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <Dropdown
              menu={{ items: userMenuItems }}
              placement="bottomRight"
            >
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                  cursor: 'pointer',
                  padding: '8px 12px',
                  borderRadius: 6,
                  transition: 'background-color 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.backgroundColor = token.colorBgTextHover;
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.backgroundColor = 'transparent';
                }}
              >
                <Avatar size="small" src={user?.avatar_url} icon={<UserOutlined />} />
                <span>{user?.full_name || user?.username || '用户'}</span>
              </div>
            </Dropdown>
          </div>
        </Header>

        <Content
          style={{
            margin: 0,
            padding: 24,
            background: token.colorBgLayout,
            overflow: 'auto',
          }}
        >
          <div className="fade-in">
            <ProtectedRoute>
              <Outlet />
            </ProtectedRoute>
          </div>
        </Content>
      </AntLayout>
    </AntLayout>
  );
};

export default Layout;