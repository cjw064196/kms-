import api from './api';
import type { LoginRequest, LoginResponse, RegisterRequest, User } from '@/types';

export const authService = {
  // 用户登录
  login: async (loginData: LoginRequest): Promise<LoginResponse> => {
    const response = await api.post<LoginResponse>('/auth/login', loginData);
    return response.data;
  },

  // 用户注册
  register: async (registerData: RegisterRequest): Promise<User> => {
    const response = await api.post<User>('/auth/register', registerData);
    return response.data;
  },

  // 获取当前用户信息
  getCurrentUser: async (): Promise<User> => {
    const response = await api.get<{ data: User }>('/auth/me');
    return response.data.data;
  },

  // 刷新令牌
  refreshToken: async (refreshToken: string): Promise<LoginResponse> => {
    const response = await api.post<{ data: LoginResponse }>('/auth/refresh', {
      refresh_token: refreshToken
    });
    return response.data.data;
  },

  // 修改密码
  changePassword: async (passwordData: any): Promise<{ message: string }> => {
    const response = await api.post<{ message: string }>('/auth/change-password', passwordData);
    return response.data;
  },

  // 更新用户资料
  updateProfile: async (profileData: any): Promise<User> => {
    const response = await api.put<{ data: User }>('/auth/me', profileData);
    return response.data.data;
  },

  // 登出
  logout: async (): Promise<{ message: string }> => {
    const response = await api.post<{ message: string }>('/auth/logout');
    return response.data;
  },
};