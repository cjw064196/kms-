import React, { useState } from 'react';
import {
  Card,
  Table,
  Button,
  Input,
  Modal,
  Form,
  Space,
  Typography,
  Tag as AntdTag,
  Popconfirm,
  Select,
  message,
  Row,
  Col,
  Statistic,
  ColorPicker,
  Tabs,
  Empty,
  Badge
} from 'antd';
import {
  TagsOutlined,
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  SearchOutlined,
  FileTextOutlined,
  FireOutlined,
  UserOutlined
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import dayjs from 'dayjs';
import {
  tagService,
  type Tag as TagType,
  type TagForm,
  type TagUpdateForm,
  type PopularTag
} from '@/services/tagService';
import { PAGINATION } from '@/constants';

const { Title, Text } = Typography;
const { Search } = Input;
const { Option } = Select;

const Tags: React.FC = () => {
  const queryClient = useQueryClient();
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState<number>(PAGINATION.DEFAULT_SIZE);
  const [searchKeyword, setSearchKeyword] = useState('');
  const [selectedTeam, setSelectedTeam] = useState<number | undefined>();
  const [activeTab, setActiveTab] = useState('all');

  // Modal 状态
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [selectedTag, setSelectedTag] = useState<TagType | null>(null);

  // 表单实例
  const [createForm] = Form.useForm();
  const [editForm] = Form.useForm();

  // 获取标签列表
  const {
    data: tagsResponse,
    isLoading: isLoadingTags
  } = useQuery({
    queryKey: ['tags', currentPage, pageSize, selectedTeam, activeTab],
    queryFn: async () => {
      if (activeTab === 'my') {
        return await tagService.getMyTags({
          page: currentPage,
          size: pageSize
        });
      }
      return await tagService.getTags({
        page: currentPage,
        size: pageSize,
        team_id: selectedTeam
      });
    },
  });

  // 获取热门标签
  const { data: popularTags } = useQuery({
    queryKey: ['popular-tags', selectedTeam],
    queryFn: () => tagService.getPopularTags(selectedTeam),
    staleTime: 300000 // 5分钟缓存
  });

  // 获取团队列表
  const { data: teamsResponse } = useQuery({
    queryKey: ['teams-for-tags'],
    queryFn: async () => {
      const { teamService } = await import('@/services/teamService');
      return await teamService.getTeams({
        page: 1,
        size: 100, // 获取更多团队用于选择
      });
    },
    staleTime: 300000 // 5分钟缓存
  });

  // 搜索标签
  const {
    data: searchResults,
    isLoading: isSearching
  } = useQuery({
    queryKey: ['search-tags', searchKeyword, selectedTeam],
    queryFn: () => tagService.searchTags(searchKeyword, selectedTeam),
    enabled: searchKeyword.length > 0,
    staleTime: 30000
  });

  // 创建标签
  const createTagMutation = useMutation({
    mutationFn: tagService.createTag,
    onSuccess: () => {
      message.success('标签创建成功');
      setCreateModalVisible(false);
      createForm.resetFields();
      queryClient.invalidateQueries({ queryKey: ['tags'] });
      queryClient.invalidateQueries({ queryKey: ['popular-tags'] });
    },
    onError: () => {
      message.error('标签创建失败');
    },
  });

  // 更新标签
  const updateTagMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: TagUpdateForm }) =>
      tagService.updateTag(id, data),
    onSuccess: () => {
      message.success('标签更新成功');
      setEditModalVisible(false);
      editForm.resetFields();
      queryClient.invalidateQueries({ queryKey: ['tags'] });
      queryClient.invalidateQueries({ queryKey: ['popular-tags'] });
    },
    onError: () => {
      message.error('标签更新失败');
    },
  });

  // 删除标签
  const deleteTagMutation = useMutation({
    mutationFn: tagService.deleteTag,
    onSuccess: () => {
      message.success('标签删除成功');
      queryClient.invalidateQueries({ queryKey: ['tags'] });
      queryClient.invalidateQueries({ queryKey: ['popular-tags'] });
    },
    onError: () => {
      message.error('标签删除失败');
    },
  });

  // 处理创建标签
  const handleCreateTag = async (values: TagForm) => {
    const tagData = {
      ...values,
      color: values.color || '#1890ff',
      team_id: selectedTeam
    };
    createTagMutation.mutate(tagData);
  };

  // 处理编辑标签
  const handleEditTag = (tag: TagType) => {
    setSelectedTag(tag);
    editForm.setFieldsValue({
      name: tag.name,
      description: tag.description,
      color: tag.color
    });
    setEditModalVisible(true);
  };

  // 处理更新标签
  const handleUpdateTag = async (values: TagUpdateForm) => {
    if (!selectedTag) return;
    updateTagMutation.mutate({ id: selectedTag.id, data: values });
  };

  // 处理删除标签
  const handleDeleteTag = (tagId: number) => {
    deleteTagMutation.mutate(tagId);
  };

  // 预定义颜色选项
  const colorPresets = [
    '#1890ff', '#52c41a', '#faad14', '#f5222d', '#722ed1',
    '#13c2c2', '#eb2f96', '#fa541c', '#a0d911', '#2f54eb'
  ];

  // 标签表格列定义
  const tagColumns = [
    {
      title: '标签',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: TagType) => (
        <Space>
          <AntdTag color={record.color} style={{ margin: 0, padding: '4px 8px' }}>
            {text}
          </AntdTag>
          {record.description && (
            <Text type="secondary" style={{ fontSize: 12 }}>
              {record.description}
            </Text>
          )}
        </Space>
      ),
    },
    {
      title: '关联文档',
      dataIndex: 'document_count',
      key: 'document_count',
      width: 120,
      render: (count: number) => (
        <Badge
          count={count}
          style={{ backgroundColor: '#52c41a' }}
          showZero
        />
      ),
    },
    {
      title: '所属团队',
      dataIndex: 'team_id',
      key: 'team_id',
      width: 120,
      render: (teamId: number) => (
        teamId ? <AntdTag icon={<UserOutlined />}>团队 {teamId}</AntdTag> : <Text type="secondary">全局</Text>
      ),
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '操作',
      key: 'actions',
      width: 150,
      render: (_: any, record: TagType) => (
        <Space>
          <Button
            type="text"
            icon={<EditOutlined />}
            onClick={() => handleEditTag(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定删除这个标签吗？"
            description="删除后将从所有关联文档中移除"
            onConfirm={() => handleDeleteTag(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="text" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  // 渲染热门标签卡片
  const renderPopularTags = () => {
    if (!popularTags || popularTags.length === 0) {
      return <Empty description="暂无热门标签" image={Empty.PRESENTED_IMAGE_SIMPLE} />;
    }

    return (
      <Row gutter={[16, 16]}>
        {popularTags.map((tag, index) => (
          <Col key={tag.id} xs={24} sm={12} md={8} lg={6}>
            <Card size="small" hoverable>
              <div style={{ textAlign: 'center' }}>
                <div style={{ marginBottom: 8 }}>
                  <AntdTag color={tag.color} style={{ fontSize: 14, padding: '4px 12px' }}>
                    {tag.name}
                  </AntdTag>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    #{index + 1}
                  </Text>
                  <Badge
                    count={tag.count}
                    style={{ backgroundColor: '#52c41a' }}
                    showZero
                  />
                </div>
              </div>
            </Card>
          </Col>
        ))}
      </Row>
    );
  };

  const tags = searchKeyword ? searchResults || [] : tagsResponse?.data?.items || [];
  const total = tagsResponse?.data?.meta?.total || 0;

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>标签管理</Title>
        <Text type="secondary">管理文档标签，提高内容组织效率</Text>
      </div>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="全部标签"
              value={total}
              prefix={<TagsOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="我创建的"
              value={tags.filter((tag: any) => tag.created_by).length}
              prefix={<UserOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="关联文档"
              value={tags.reduce((sum: number, tag: any) => sum + tag.document_count, 0)}
              prefix={<FileTextOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="热门标签"
              value={popularTags?.length || 0}
              prefix={<FireOutlined />}
            />
          </Card>
        </Col>
      </Row>

      {/* 操作栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} md={12}>
            <Search
              placeholder="搜索标签名称..."
              allowClear
              enterButton={<SearchOutlined />}
              size="large"
              onSearch={setSearchKeyword}
              loading={isSearching}
            />
          </Col>
          <Col xs={24} md={6}>
            <Select
              placeholder="选择团队"
              allowClear
              size="large"
              style={{ width: '100%' }}
              value={selectedTeam}
              onChange={setSelectedTeam}
            >
              {teamsResponse?.data?.items?.map((team: any) => (
                <Option key={team.id} value={team.id}>
                  {team.name}
                </Option>
              ))}
            </Select>
          </Col>
          <Col xs={24} md={6}>
            <Space style={{ float: 'right' }}>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => setCreateModalVisible(true)}
              >
                创建标签
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 主要内容 */}
      <Card>
        <Tabs
          activeKey={activeTab}
          onChange={setActiveTab}
          items={[
            {
              key: 'all',
              label: (
                <span>
                  <TagsOutlined />
                  全部标签
                </span>
              ),
              children: (
                <Table
                  columns={tagColumns}
                  dataSource={tags}
                  rowKey="id"
                  loading={isLoadingTags || isSearching}
                  pagination={searchKeyword ? false : {
                    current: currentPage,
                    pageSize: pageSize,
                    total: total,
                    showSizeChanger: true,
                    showQuickJumper: true,
                    showTotal: (total, range) =>
                      `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
                    pageSizeOptions: PAGINATION.SIZE_OPTIONS.map(String),
                    onChange: (page, size) => {
                      setCurrentPage(page);
                      if (size && size !== pageSize) {
                        setPageSize(size as number);
                      }
                    },
                  }}
                />
              )
            },
            {
              key: 'my',
              label: (
                <span>
                  <UserOutlined />
                  我的标签
                </span>
              ),
              children: (
                <Table
                  columns={tagColumns}
                  dataSource={tags}
                  rowKey="id"
                  loading={isLoadingTags}
                  pagination={{
                    current: currentPage,
                    pageSize: pageSize,
                    total: total,
                    showSizeChanger: true,
                    showQuickJumper: true,
                    showTotal: (total, range) =>
                      `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
                    pageSizeOptions: PAGINATION.SIZE_OPTIONS.map(String),
                    onChange: (page, size) => {
                      setCurrentPage(page);
                      if (size && size !== pageSize) {
                        setPageSize(size as number);
                      }
                    },
                  }}
                />
              )
            },
            {
              key: 'popular',
              label: (
                <span>
                  <FireOutlined />
                  热门标签
                </span>
              ),
              children: renderPopularTags()
            }
          ]}
        />
      </Card>

      {/* 创建标签 Modal */}
      <Modal
        title="创建标签"
        open={createModalVisible}
        onCancel={() => {
          setCreateModalVisible(false);
          createForm.resetFields();
        }}
        footer={null}
        width={500}
      >
        <Form
          form={createForm}
          layout="vertical"
          onFinish={handleCreateTag}
          initialValues={{ color: '#1890ff' }}
        >
          <Form.Item
            name="name"
            label="标签名称"
            rules={[
              { required: true, message: '请输入标签名称' },
              { max: 50, message: '标签名称不能超过50个字符' }
            ]}
          >
            <Input placeholder="输入标签名称" />
          </Form.Item>

          <Form.Item
            name="description"
            label="标签描述"
          >
            <Input.TextArea
              rows={3}
              placeholder="输入标签描述（可选）"
              maxLength={200}
              showCount
            />
          </Form.Item>

          <Form.Item
            name="color"
            label="标签颜色"
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <ColorPicker
                presets={[
                  {
                    label: '推荐颜色',
                    colors: colorPresets
                  }
                ]}
              />
              <Space wrap>
                {colorPresets.map(color => (
                  <Button
                    key={color}
                    size="small"
                    style={{
                      backgroundColor: color,
                      border: 'none',
                      width: 24,
                      height: 24,
                      padding: 0
                    }}
                    onClick={() => createForm.setFieldValue('color', color)}
                  />
                ))}
              </Space>
            </div>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={createTagMutation.isPending}
              >
                创建
              </Button>
              <Button onClick={() => setCreateModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      {/* 编辑标签 Modal */}
      <Modal
        title="编辑标签"
        open={editModalVisible}
        onCancel={() => {
          setEditModalVisible(false);
          editForm.resetFields();
          setSelectedTag(null);
        }}
        footer={null}
        width={500}
      >
        <Form
          form={editForm}
          layout="vertical"
          onFinish={handleUpdateTag}
        >
          <Form.Item
            name="name"
            label="标签名称"
            rules={[
              { required: true, message: '请输入标签名称' },
              { max: 50, message: '标签名称不能超过50个字符' }
            ]}
          >
            <Input placeholder="输入标签名称" />
          </Form.Item>

          <Form.Item
            name="description"
            label="标签描述"
          >
            <Input.TextArea
              rows={3}
              placeholder="输入标签描述（可选）"
              maxLength={200}
              showCount
            />
          </Form.Item>

          <Form.Item
            name="color"
            label="标签颜色"
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <ColorPicker
                presets={[
                  {
                    label: '推荐颜色',
                    colors: colorPresets
                  }
                ]}
              />
              <Space wrap>
                {colorPresets.map(color => (
                  <Button
                    key={color}
                    size="small"
                    style={{
                      backgroundColor: color,
                      border: 'none',
                      width: 24,
                      height: 24,
                      padding: 0
                    }}
                    onClick={() => editForm.setFieldValue('color', color)}
                  />
                ))}
              </Space>
            </div>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={updateTagMutation.isPending}
              >
                更新
              </Button>
              <Button onClick={() => setEditModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Tags;