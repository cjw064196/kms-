import api from './api';
import type { PaginationParams, ListResponse } from '@/types';

export interface Team {
  id: number;
  name: string;
  description?: string;
  organization_id: number;
  created_by: number;
  member_count: number;
  created_at: string;
  updated_at?: string;
  creator?: {
    id: number;
    username: string;
    email: string;
    display_name?: string;
  };
}

export interface TeamDetail extends Team {
  members: TeamMember[];
}

export interface TeamMember {
  user_id: number;
  role: string;
  created_at: string;
  user: {
    id: number;
    username: string;
    email: string;
    display_name?: string;
  };
}

export interface TeamForm {
  name: string;
  description?: string;
  organization_id: number;
}

export interface TeamUpdateForm {
  name?: string;
  description?: string;
}

export interface TeamMemberAdd {
  user_id: number;
  role?: string;
}

export interface TeamMemberUpdate {
  role: string;
}

export const teamService = {
  // 创建团队
  createTeam: async (teamData: TeamForm): Promise<Team> => {
    const response = await api.post<{ data: Team }>('/teams', teamData);
    return response.data.data;
  },

  // 获取团队列表
  getTeams: async (params: PaginationParams & { organization_id?: number }) => {
    return api.get('/teams', { params });
  },

  // 获取我的团队
  getMyTeams: async (params: PaginationParams) => {
    return api.get('/teams/my', { params });
  },

  // 搜索团队
  searchTeams: async (q: string, organization_id?: number): Promise<Team[]> => {
    const response = await api.get<{ data: Team[] }>('/teams/search', {
      params: { q, organization_id }
    });
    return response.data.data;
  },

  // 获取团队详情
  getTeam: async (teamId: number): Promise<TeamDetail> => {
    const response = await api.get<{ data: TeamDetail }>(`/teams/${teamId}`);
    return response.data.data;
  },

  // 更新团队
  updateTeam: async (teamId: number, teamData: TeamUpdateForm): Promise<Team> => {
    const response = await api.put<{ data: Team }>(`/teams/${teamId}`, teamData);
    return response.data.data;
  },

  // 删除团队
  deleteTeam: async (teamId: number): Promise<boolean> => {
    await api.delete(`/teams/${teamId}`);
    return true;
  },

  // 获取团队成员
  getTeamMembers: async (teamId: number, params: PaginationParams) => {
    return api.get<ListResponse<TeamMember>>(`/teams/${teamId}/members`, { params });
  },

  // 添加团队成员
  addTeamMember: async (teamId: number, memberData: TeamMemberAdd): Promise<TeamMember> => {
    const response = await api.post<{ data: TeamMember }>(`/teams/${teamId}/members`, memberData);
    return response.data.data;
  },

  // 更新团队成员角色
  updateTeamMember: async (teamId: number, memberId: number, roleData: TeamMemberUpdate): Promise<TeamMember> => {
    const response = await api.put<{ data: TeamMember }>(`/teams/${teamId}/members/${memberId}`, roleData);
    return response.data.data;
  },

  // 移除团队成员
  removeTeamMember: async (teamId: number, memberId: number): Promise<boolean> => {
    await api.delete(`/teams/${teamId}/members/${memberId}`);
    return true;
  }
};