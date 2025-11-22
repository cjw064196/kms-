import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { message } from 'antd';
import { API_BASE_URL, STORAGE_KEYS } from '@/constants';
import type { ApiResponse, ListResponse } from '@/types';

// 创建 axios 实例
const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器 - 添加认证令牌
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器 - 处理错误和令牌刷新
api.interceptors.response.use(
  (response: AxiosResponse) => {
    // 直接返回响应数据
    return response;
  },
  async (error) => {
    const { response } = error;

    if (response?.status === 401) {
      // 清除本地存储的令牌
      localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN);
      localStorage.removeItem(STORAGE_KEYS.REFRESH_TOKEN);
      localStorage.removeItem(STORAGE_KEYS.USER_INFO);

      // 跳转到登录页
      window.location.href = '/login';
      return Promise.reject(error);
    }

    // 显示错误消息
    const errorMessage = response?.data?.message || '网络错误，请稍后重试';
    if (response?.status !== 401) {
      message.error(errorMessage);
    }

    return Promise.reject(error);
  }
);

// API 响应类型包装器
export const createApiCall = <T>(
  apiCall: () => Promise<AxiosResponse<ApiResponse<T>>>
) => {
  return async (): Promise<T> => {
    const response = await apiCall();
    return response.data.data as T;
  };
};

export const createListApiCall = <T>(
  apiCall: () => Promise<AxiosResponse<ListResponse<T>>>
) => {
  return async (): Promise<ListResponse<T>> => {
    const response = await apiCall();
    return response.data;
  };
};

export default api;