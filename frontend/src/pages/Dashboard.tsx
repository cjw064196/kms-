import React from 'react';
import { Card, Row, Col, Statistic, Typography, List, Tag, Button, Spin } from 'antd';
import {
  FileTextOutlined,
  UserOutlined,
  TeamOutlined,
  EyeOutlined,
  UploadOutlined,
  ClockCircleOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { documentService } from '@/services/documentService';
import { teamService } from '@/services/teamService';
import { useAuthStore } from '@/store/authStore';
import { ROUTES } from '@/constants';
import type { Document } from '@/types';
import dayjs from 'dayjs';

const { Title } = Typography;

const Dashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();

  // 获取最近文档
  const { data: recentDocuments, isLoading: recentLoading } = useQuery({
    queryKey: ['recent-documents'],
    queryFn: async () => {
      const response = await documentService.searchDocuments({
        page: 1,
        size: 5,
      });
      return response.data;
    },
  });

  // 获取我的文档统计
  const { data: myDocuments } = useQuery({
    queryKey: ['my-documents-stats'],
    queryFn: async () => {
      const response = await documentService.getMyDocuments({
        page: 1,
        size: 1,
      });
      return response.data;
    },
  });

  // 获取团队统计
  const { data: teamsData } = useQuery({
    queryKey: ['teams-stats'],
    queryFn: async () => {
      const response = await teamService.getTeams({
        page: 1,
        size: 1, // 只需要获取总数
      });
      return response.data;
    },
  });

  // 计算今日浏览数（使用所有文档的view_count总和作为近似值）
  const { data: documentsData } = useQuery({
    queryKey: ['documents-view-stats'],
    queryFn: async () => {
      const response = await documentService.searchDocuments({
        page: 1,
        size: 100, // 获取更多文档来计算总浏览数
      });
      return response.data;
    },
  });

  // 计算统计数据
  const totalViews = documentsData?.data?.reduce((sum: number, doc: any) => sum + (doc.view_count || 0), 0) || 0;

  // 真实统计数据
  const stats = {
    totalDocuments: recentDocuments?.total || 0,
    myDocuments: myDocuments?.total || 0,
    todayViews: totalViews, // 使用真实的总浏览数
    activeTeams: teamsData?.meta?.total || 0, // 使用真实的团队数量
  };
  return (
    <div>
      <div className="mb-24">
        <Title level={2}>仪表盘</Title>
        <p style={{ color: '#666' }}>欢迎回到 KMS 知识库管理系统，{user?.full_name || user?.username}</p>
      </div>

      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="文档总数"
              value={stats.totalDocuments}
              prefix={<FileTextOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="我的文档"
              value={stats.myDocuments}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="活跃团队"
              value={stats.activeTeams}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="总浏览"
              value={stats.todayViews}
              prefix={<EyeOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24} lg={12}>
          <Card
            title="最近文档"
            size="small"
            extra={
              <Button type="link" onClick={() => navigate(ROUTES.DOCUMENTS)}>
                查看全部
              </Button>
            }
          >
            {recentLoading ? (
              <div className="text-center">
                <Spin />
              </div>
            ) : (
              <List
                size="small"
                dataSource={recentDocuments?.data || []}
                renderItem={(doc: Document) => (
                  <List.Item
                    actions={[
                      <Button
                        type="link"
                        size="small"
                        onClick={() => navigate(`/documents/${doc.id}`)}
                      >
                        查看
                      </Button>
                    ]}
                  >
                    <List.Item.Meta
                      title={
                        <div>
                          {doc.title}
                          {doc.tags?.map(tag => (
                            <Tag key={tag.id} color={tag.color} style={{ marginLeft: 8 }}>
                              {tag.name}
                            </Tag>
                          ))}
                        </div>
                      }
                      description={
                        <div>
                          <ClockCircleOutlined style={{ marginRight: 4 }} />
                          {dayjs(doc.updated_at).format('YYYY-MM-DD HH:mm')}
                          <span style={{ marginLeft: 16 }}>
                            上传者: {doc.uploader?.full_name || doc.uploader?.username}
                          </span>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="快速操作" size="small">
            <div style={{ textAlign: 'center', padding: '20px 0' }}>
              <Button
                type="primary"
                size="large"
                icon={<UploadOutlined />}
                onClick={() => navigate(ROUTES.UPLOAD)}
                style={{ marginRight: 16 }}
              >
                上传文档
              </Button>
              <Button
                size="large"
                icon={<FileTextOutlined />}
                onClick={() => navigate(ROUTES.DOCUMENTS)}
              >
                浏览文档
              </Button>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;