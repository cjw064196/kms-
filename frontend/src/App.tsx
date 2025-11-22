import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { message } from 'antd';
import { ROUTES } from '@/constants';
import { useAuthStore } from '@/store/authStore';
import Layout from '@/components/common/Layout';
import Login from '@/pages/Login';
import Register from '@/pages/Register';
import Dashboard from '@/pages/Dashboard';
import DocumentList from '@/pages/DocumentList';
import DocumentDetail from '@/pages/DocumentDetail';
import Upload from '@/pages/Upload';
import Search from '@/pages/Search';
import Teams from '@/pages/Teams';
import Tags from '@/pages/Tags';
import Favorites from '@/pages/Favorites';

// 创建 QueryClient 实例
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
    mutations: {
      onError: (error: any) => {
        const errorMessage = error?.response?.data?.message || '操作失败';
        message.error(errorMessage);
      },
    },
  },
});

// 配置全局消息
message.config({
  top: 100,
  duration: 3,
  maxCount: 3,
});

const App: React.FC = () => {
  const { initializeAuth, isAuthenticated } = useAuthStore();

  useEffect(() => {
    // 初始化认证状态
    initializeAuth();
  }, [initializeAuth]);

  // 根路径重定向组件
  const RootRedirect = () => {
    return isAuthenticated ?
      <Navigate to={ROUTES.DASHBOARD} replace /> :
      <Navigate to={ROUTES.LOGIN} replace />;
  };

  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <Routes>
          {/* 根路径重定向 */}
          <Route path="/" element={<RootRedirect />} />

          {/* 公开路由 */}
          <Route path={ROUTES.LOGIN} element={<Login />} />
          <Route path={ROUTES.REGISTER} element={<Register />} />

          {/* 需要认证的路由 */}
          <Route path="/*" element={<Layout />}>
            <Route path={ROUTES.DASHBOARD.slice(1)} element={<Dashboard />} />
            <Route path={ROUTES.DOCUMENTS.slice(1)} element={<DocumentList />} />
            <Route path={ROUTES.DOCUMENT_DETAIL.slice(1)} element={<DocumentDetail />} />
            <Route path={ROUTES.UPLOAD.slice(1)} element={<Upload />} />
            <Route path={ROUTES.SEARCH.slice(1)} element={<Search />} />
            <Route path={ROUTES.TEAMS.slice(1)} element={<Teams />} />
            <Route path={ROUTES.TAGS.slice(1)} element={<Tags />} />
            <Route path={ROUTES.FAVORITES.slice(1)} element={<Favorites />} />
          </Route>
        </Routes>
      </Router>
    </QueryClientProvider>
  );
};

export default App;