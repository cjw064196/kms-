import React, { useState } from 'react';
import {
  Card,
  Table,
  Button,
  Input,
  Space,
  Typography,
  Tag,
  message,
  Empty,
  Spin,
  Row,
  Col,
  Statistic,
  Dropdown,
  Tooltip
} from 'antd';
import {
  HeartFilled,
  HeartOutlined,
  SearchOutlined,
  DownloadOutlined,
  EyeOutlined,
  FileTextOutlined,
  CalendarOutlined,
  UserOutlined,
  MoreOutlined
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';
import { documentService } from '@/services/documentService';
import type { Document } from '@/types';
import { PAGINATION } from '@/constants';

const { Title, Text, Paragraph } = Typography;
const { Search } = Input;

const Favorites: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState<number>(PAGINATION.DEFAULT_SIZE);
  const [searchKeyword, setSearchKeyword] = useState('');

  // 获取我的收藏
  const {
    data: favoritesResponse,
    isLoading: isLoadingFavorites,
    error: favoritesError
  } = useQuery({
    queryKey: ['favorites', currentPage, pageSize],
    queryFn: async () => {
      return await documentService.getMyFavorites({
        page: currentPage,
        size: pageSize
      });
    },
  });

  // 取消收藏
  const unfavoriteMutation = useMutation({
    mutationFn: documentService.toggleFavorite,
    onSuccess: (isFavorited, documentId) => {
      message.success('取消收藏成功');
      queryClient.invalidateQueries({ queryKey: ['favorites'] });
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
    onError: () => {
      message.error('操作失败');
    },
  });

  // 处理搜索
  const handleSearch = (value: string) => {
    setSearchKeyword(value);
  };

  // 过滤收藏列表
  const favoritesList = favoritesResponse?.data?.data || [];
  const filteredFavorites = searchKeyword
    ? favoritesList.filter(doc =>
        doc.title.toLowerCase().includes(searchKeyword.toLowerCase()) ||
        (doc.description && doc.description.toLowerCase().includes(searchKeyword.toLowerCase())) ||
        (doc.file_name && doc.file_name.toLowerCase().includes(searchKeyword.toLowerCase()))
      )
    : favoritesList;

  // 处理查看文档
  const handleViewDocument = (doc: Document) => {
    navigate(`/documents/${doc.id}`);
  };

  // 处理下载文档
  const handleDownloadDocument = async (doc: Document) => {
    try {
      const response = await documentService.downloadDocument(doc.id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', doc.file_name || doc.title);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      message.success('下载成功');
    } catch (error) {
      message.error('下载失败');
    }
  };

  // 获取文件类型图标
  const getFileTypeIcon = (mimeType?: string) => {
    if (!mimeType) return <FileTextOutlined />;

    if (mimeType.includes('pdf')) return <FileTextOutlined style={{ color: '#f40' }} />;
    if (mimeType.includes('word')) return <FileTextOutlined style={{ color: '#1890ff' }} />;
    if (mimeType.includes('excel')) return <FileTextOutlined style={{ color: '#52c41a' }} />;
    if (mimeType.includes('image')) return <FileTextOutlined style={{ color: '#722ed1' }} />;
    return <FileTextOutlined />;
  };

  // 获取文件大小显示
  const formatFileSize = (bytes?: number) => {
    if (!bytes) return '-';
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
  };

  // 表格列定义
  const columns = [
    {
      title: '文档',
      dataIndex: 'title',
      key: 'title',
      render: (text: string, record: Document) => (
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          {getFileTypeIcon(record.mime_type)}
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 'bold', marginBottom: 4 }}>
              <Button
                type="link"
                style={{ padding: 0, height: 'auto', fontWeight: 'bold' }}
                onClick={() => handleViewDocument(record)}
              >
                {text}
              </Button>
            </div>
            {record.description && (
              <Paragraph
                ellipsis={{ rows: 2, tooltip: record.description }}
                style={{ margin: 0, color: '#666', fontSize: 12 }}
              >
                {record.description}
              </Paragraph>
            )}
            <div style={{ marginTop: 4, fontSize: 12, color: '#999' }}>
              {record.file_name && (
                <span style={{ marginRight: 12 }}>
                  文件: {record.file_name}
                </span>
              )}
              {record.file_size && (
                <span style={{ marginRight: 12 }}>
                  大小: {formatFileSize(record.file_size)}
                </span>
              )}
            </div>
          </div>
        </div>
      ),
    },
    {
      title: '上传者',
      dataIndex: 'uploader',
      key: 'uploader',
      width: 120,
      render: (uploader: any) => (
        <Space>
          <UserOutlined />
          <span>{uploader?.display_name || uploader?.username || '未知'}</span>
        </Space>
      ),
    },
    {
      title: '收藏时间',
      dataIndex: 'favorite_created_at',
      key: 'favorite_created_at',
      width: 150,
      render: (text: string, record: Document) => (
        <div>
          <CalendarOutlined style={{ marginRight: 4 }} />
          {/* 优先使用收藏时间，如果没有则使用文档创建时间 */}
          {dayjs(text || record.created_at).format('MM-DD HH:mm')}
        </div>
      ),
    },
    {
      title: '操作',
      key: 'actions',
      width: 200,
      render: (_: any, record: Document) => (
        <Space>
          <Tooltip title="查看">
            <Button
              type="text"
              icon={<EyeOutlined />}
              onClick={() => handleViewDocument(record)}
            />
          </Tooltip>
          <Tooltip title="下载">
            <Button
              type="text"
              icon={<DownloadOutlined />}
              onClick={() => handleDownloadDocument(record)}
            />
          </Tooltip>
          <Tooltip title="取消收藏">
            <Button
              type="text"
              danger
              icon={<HeartFilled />}
              loading={unfavoriteMutation.isPending}
              onClick={() => unfavoriteMutation.mutate(record.id)}
            />
          </Tooltip>
        </Space>
      ),
    },
  ];

  const total = favoritesResponse?.data?.total || 0;

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>
          <HeartFilled style={{ color: '#ff4d4f', marginRight: 8 }} />
          我的收藏
        </Title>
        <Text type="secondary">管理您收藏的文档</Text>
      </div>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="收藏总数"
              value={total}
              prefix={<HeartFilled style={{ color: '#ff4d4f' }} />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="今日收藏"
              value={favoritesList.filter(doc =>
                dayjs(doc.favorite_created_at || doc.created_at).isSame(dayjs(), 'day')
              ).length}
              prefix={<CalendarOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="本周收藏"
              value={favoritesList.filter(doc =>
                dayjs(doc.favorite_created_at || doc.created_at).isSame(dayjs(), 'week')
              ).length}
              prefix={<CalendarOutlined />}
            />
          </Card>
        </Col>
      </Row>

      {/* 搜索栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} md={16}>
            <Search
              placeholder="搜索收藏的文档..."
              allowClear
              enterButton={<SearchOutlined />}
              size="large"
              onSearch={handleSearch}
            />
          </Col>
        </Row>
      </Card>

      {/* 收藏列表 */}
      <Card>
        {isLoadingFavorites ? (
          <div style={{ textAlign: 'center', padding: '50px 0' }}>
            <Spin size="large" />
            <div style={{ marginTop: 16 }}>加载中...</div>
          </div>
        ) : favoritesError ? (
          <Empty
            description="加载失败，请重试"
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          />
        ) : filteredFavorites.length === 0 ? (
          <Empty
            description={searchKeyword ? "未找到相关收藏" : "您还没有收藏任何文档"}
            image={Empty.PRESENTED_IMAGE_SIMPLE}
          >
            {!searchKeyword && (
              <Button
                type="primary"
                onClick={() => navigate('/documents')}
              >
                去浏览文档
              </Button>
            )}
          </Empty>
        ) : (
          <>
            <Table
              columns={columns}
              dataSource={filteredFavorites}
              rowKey="id"
              loading={isLoadingFavorites}
              pagination={{
                current: currentPage,
                pageSize: pageSize,
                total: total,
                showSizeChanger: true,
                showQuickJumper: true,
                showTotal: (total, range) =>
                  `第 ${range[0]}-${range[1]} 条，共 ${total} 条收藏`,
                pageSizeOptions: PAGINATION.SIZE_OPTIONS.map(String),
                onChange: (page, size) => {
                  setCurrentPage(page);
                  if (size && size !== pageSize) {
                    setPageSize(size as number);
                  }
                },
              }}
            />
          </>
        )}
      </Card>
    </div>
  );
};

export default Favorites;