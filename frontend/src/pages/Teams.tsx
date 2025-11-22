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
  Tag,
  Avatar,
  Popconfirm,
  Select,
  message,
  Row,
  Col,
  Statistic,
  Divider,
  Tabs
} from 'antd';
import {
  TeamOutlined,
  PlusOutlined,
  EditOutlined,
  DeleteOutlined,
  UserOutlined,
  SearchOutlined,
  UsergroupAddOutlined,
  CrownOutlined,
  UserDeleteOutlined
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import dayjs from 'dayjs';
import {
  teamService,
  type Team,
  type TeamDetail,
  type TeamMember,
  type TeamForm,
  type TeamUpdateForm,
  type TeamMemberAdd
} from '@/services/teamService';
import { authService } from '@/services/authService';
import type { User } from '@/types';
import { PAGINATION } from '@/constants';

const { Title, Text } = Typography;
const { Search } = Input;
const { Option } = Select;

const Teams: React.FC = () => {
  const queryClient = useQueryClient();
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState<number>(PAGINATION.DEFAULT_SIZE);
  const [searchKeyword, setSearchKeyword] = useState('');
  const [selectedOrganization, setSelectedOrganization] = useState<number | undefined>();

  // Modal 状态
  const [createModalVisible, setCreateModalVisible] = useState(false);
  const [editModalVisible, setEditModalVisible] = useState(false);
  const [memberModalVisible, setMemberModalVisible] = useState(false);
  const [addMemberModalVisible, setAddMemberModalVisible] = useState(false);
  const [selectedTeam, setSelectedTeam] = useState<Team | null>(null);

  // 表单实例
  const [createForm] = Form.useForm();
  const [editForm] = Form.useForm();
  const [memberForm] = Form.useForm();

  // 获取团队列表
  const {
    data: teamsResponse,
    isLoading: isLoadingTeams
  } = useQuery({
    queryKey: ['teams', currentPage, pageSize, selectedOrganization, searchKeyword],
    queryFn: async () => {
      if (searchKeyword) {
        // 使用搜索API
        return {
          data: {
            items: await teamService.searchTeams(searchKeyword, selectedOrganization),
            meta: { total: 0 } // 搜索结果不需要分页信息
          }
        };
      } else {
        // 使用常规分页API
        return await teamService.getTeams({
          page: currentPage,
          size: pageSize,
          organization_id: selectedOrganization
        });
      }
    },
  });

  // 获取当前用户信息
  const {
    data: currentUser
  } = useQuery({
    queryKey: ['current-user'],
    queryFn: authService.getCurrentUser,
  });

  // 获取团队详情
  const {
    data: teamDetail,
    isLoading: isLoadingDetail
  } = useQuery({
    queryKey: ['team-detail', selectedTeam?.id],
    queryFn: () => teamService.getTeam(selectedTeam!.id),
    enabled: !!selectedTeam && memberModalVisible,
  });

  // 创建团队
  const createTeamMutation = useMutation({
    mutationFn: teamService.createTeam,
    onSuccess: () => {
      message.success('团队创建成功');
      setCreateModalVisible(false);
      createForm.resetFields();
      queryClient.invalidateQueries({ queryKey: ['teams'] });
    },
    onError: () => {
      message.error('团队创建失败');
    },
  });

  // 更新团队
  const updateTeamMutation = useMutation({
    mutationFn: ({ id, data }: { id: number; data: TeamUpdateForm }) =>
      teamService.updateTeam(id, data),
    onSuccess: () => {
      message.success('团队更新成功');
      setEditModalVisible(false);
      editForm.resetFields();
      queryClient.invalidateQueries({ queryKey: ['teams'] });
    },
    onError: () => {
      message.error('团队更新失败');
    },
  });

  // 删除团队
  const deleteTeamMutation = useMutation({
    mutationFn: teamService.deleteTeam,
    onSuccess: () => {
      message.success('团队删除成功');
      queryClient.invalidateQueries({ queryKey: ['teams'] });
    },
    onError: () => {
      message.error('团队删除失败');
    },
  });

  // 添加团队成员
  const addMemberMutation = useMutation({
    mutationFn: ({ teamId, data }: { teamId: number; data: TeamMemberAdd }) =>
      teamService.addTeamMember(teamId, data),
    onSuccess: () => {
      message.success('成员添加成功');
      setAddMemberModalVisible(false);
      memberForm.resetFields();
      queryClient.invalidateQueries({ queryKey: ['team-detail'] });
    },
    onError: () => {
      message.error('成员添加失败');
    },
  });

  // 移除团队成员
  const removeMemberMutation = useMutation({
    mutationFn: ({ teamId, memberId }: { teamId: number; memberId: number }) =>
      teamService.removeTeamMember(teamId, memberId),
    onSuccess: () => {
      message.success('成员移除成功');
      queryClient.invalidateQueries({ queryKey: ['team-detail'] });
    },
    onError: () => {
      message.error('成员移除失败');
    },
  });

  // 处理创建团队
  const handleCreateTeam = async (values: TeamForm) => {
    createTeamMutation.mutate(values);
  };

  // 处理编辑团队
  const handleEditTeam = (team: Team) => {
    setSelectedTeam(team);
    editForm.setFieldsValue({
      name: team.name,
      description: team.description,
    });
    setEditModalVisible(true);
  };

  // 处理更新团队
  const handleUpdateTeam = async (values: TeamUpdateForm) => {
    if (!selectedTeam) return;
    updateTeamMutation.mutate({ id: selectedTeam.id, data: values });
  };

  // 处理删除团队
  const handleDeleteTeam = (teamId: number) => {
    deleteTeamMutation.mutate(teamId);
  };

  // 查看团队成员
  const handleViewMembers = (team: Team) => {
    setSelectedTeam(team);
    setMemberModalVisible(true);
  };

  // 添加团队成员
  const handleAddMember = async (values: TeamMemberAdd) => {
    if (!selectedTeam) return;
    addMemberMutation.mutate({ teamId: selectedTeam.id, data: values });
  };

  // 移除团队成员
  const handleRemoveMember = (memberId: number) => {
    if (!selectedTeam) return;
    removeMemberMutation.mutate({ teamId: selectedTeam.id, memberId });
  };

  // 获取角色标签颜色
  const getRoleColor = (role: string) => {
    switch (role) {
      case 'owner':
        return 'gold';
      case 'admin':
        return 'red';
      case 'member':
        return 'blue';
      default:
        return 'default';
    }
  };

  // 获取角色显示名称
  const getRoleName = (role: string) => {
    switch (role) {
      case 'owner':
        return '所有者';
      case 'admin':
        return '管理员';
      case 'member':
        return '成员';
      default:
        return role;
    }
  };

  // 团队表格列定义
  const teamColumns = [
    {
      title: '团队名称',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: Team) => (
        <Space>
          <Avatar icon={<TeamOutlined />} />
          <div>
            <div style={{ fontWeight: 'bold' }}>{text}</div>
            {record.description && (
              <Text type="secondary" style={{ fontSize: 12 }}>
                {record.description}
              </Text>
            )}
          </div>
        </Space>
      ),
    },
    {
      title: '成员数量',
      dataIndex: 'member_count',
      key: 'member_count',
      width: 100,
      render: (count: number) => (
        <Tag icon={<UserOutlined />} color="blue">
          {count} 人
        </Tag>
      ),
    },
    {
      title: '创建者',
      dataIndex: 'creator',
      key: 'creator',
      width: 120,
      render: (creator: any) => (
        <Space>
          <Avatar size="small" icon={<UserOutlined />} />
          <span>{creator?.display_name || creator?.username || '未知'}</span>
        </Space>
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
      width: 200,
      render: (_: any, record: Team) => (
        <Space>
          <Button
            type="text"
            icon={<UserOutlined />}
            onClick={() => handleViewMembers(record)}
          >
            成员
          </Button>
          <Button
            type="text"
            icon={<EditOutlined />}
            onClick={() => handleEditTeam(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定删除这个团队吗？"
            onConfirm={() => handleDeleteTeam(record.id)}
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

  // 成员表格列定义
  const memberColumns = [
    {
      title: '用户',
      dataIndex: 'user',
      key: 'user',
      render: (user: any) => (
        <Space>
          <Avatar size="small" icon={<UserOutlined />} />
          <div>
            <div>{user.display_name || user.username}</div>
            <Text type="secondary" style={{ fontSize: 12 }}>
              {user.email}
            </Text>
          </div>
        </Space>
      ),
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      render: (role: string) => (
        <Tag color={getRoleColor(role)} icon={role === 'owner' ? <CrownOutlined /> : undefined}>
          {getRoleName(role)}
        </Tag>
      ),
    },
    {
      title: '加入时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '操作',
      key: 'actions',
      render: (_: any, record: TeamMember) => (
        <Space>
          {record.role !== 'owner' && (
            <Popconfirm
              title="确定移除这个成员吗？"
              onConfirm={() => handleRemoveMember(record.user_id)}
              okText="确定"
              cancelText="取消"
            >
              <Button type="text" danger size="small" icon={<UserDeleteOutlined />}>
                移除
              </Button>
            </Popconfirm>
          )}
        </Space>
      ),
    },
  ];

  const teams = teamsResponse?.data?.items || [];
  const total = teamsResponse?.data?.meta?.total || 0;

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>团队管理</Title>
        <Text type="secondary">管理您的团队和成员</Text>
      </div>

      {/* 统计卡片 */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="我的团队"
              value={total}
              prefix={<TeamOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="团队成员"
              value={teams.reduce((sum: number, team: any) => sum + team.member_count, 0)}
              prefix={<UserOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="我创建的"
              value={teams.filter((team: any) => team.created_by === currentUser?.id).length}
              prefix={<CrownOutlined />}
            />
          </Card>
        </Col>
      </Row>

      {/* 操作栏 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} md={12}>
            <Search
              placeholder="搜索团队名称..."
              allowClear
              enterButton={<SearchOutlined />}
              size="large"
              onSearch={setSearchKeyword}
            />
          </Col>
          <Col xs={24} md={12}>
            <Space style={{ float: 'right' }}>
              <Button
                type="primary"
                icon={<PlusOutlined />}
                onClick={() => setCreateModalVisible(true)}
              >
                创建团队
              </Button>
            </Space>
          </Col>
        </Row>
      </Card>

      {/* 团队列表 */}
      <Card>
        <Table
          columns={teamColumns}
          dataSource={teams}
          rowKey="id"
          loading={isLoadingTeams}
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
      </Card>

      {/* 创建团队 Modal */}
      <Modal
        title="创建团队"
        open={createModalVisible}
        onCancel={() => {
          setCreateModalVisible(false);
          createForm.resetFields();
        }}
        footer={null}
        width={600}
      >
        <Form
          form={createForm}
          layout="vertical"
          onFinish={handleCreateTeam}
        >
          <Form.Item
            name="name"
            label="团队名称"
            rules={[{ required: true, message: '请输入团队名称' }]}
          >
            <Input placeholder="输入团队名称" />
          </Form.Item>

          <Form.Item
            name="description"
            label="团队描述"
          >
            <Input.TextArea
              rows={3}
              placeholder="输入团队描述（可选）"
            />
          </Form.Item>

          <Form.Item
            name="organization_id"
            label="所属组织"
            rules={[{ required: true, message: '请选择所属组织' }]}
          >
            <Select placeholder="选择所属组织">
              <Option value={1}>默认组织</Option>
            </Select>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={createTeamMutation.isPending}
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

      {/* 编辑团队 Modal */}
      <Modal
        title="编辑团队"
        open={editModalVisible}
        onCancel={() => {
          setEditModalVisible(false);
          editForm.resetFields();
          setSelectedTeam(null);
        }}
        footer={null}
        width={600}
      >
        <Form
          form={editForm}
          layout="vertical"
          onFinish={handleUpdateTeam}
        >
          <Form.Item
            name="name"
            label="团队名称"
            rules={[{ required: true, message: '请输入团队名称' }]}
          >
            <Input placeholder="输入团队名称" />
          </Form.Item>

          <Form.Item
            name="description"
            label="团队描述"
          >
            <Input.TextArea
              rows={3}
              placeholder="输入团队描述（可选）"
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={updateTeamMutation.isPending}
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

      {/* 团队成员 Modal */}
      <Modal
        title={`团队成员 - ${selectedTeam?.name}`}
        open={memberModalVisible}
        onCancel={() => {
          setMemberModalVisible(false);
          setSelectedTeam(null);
        }}
        footer={[
          <Button
            key="add"
            type="primary"
            icon={<UsergroupAddOutlined />}
            onClick={() => setAddMemberModalVisible(true)}
          >
            添加成员
          </Button>,
          <Button key="close" onClick={() => setMemberModalVisible(false)}>
            关闭
          </Button>
        ]}
        width={800}
      >
        <Table
          columns={memberColumns}
          dataSource={teamDetail?.members || []}
          rowKey="user_id"
          loading={isLoadingDetail}
          pagination={false}
          size="small"
        />
      </Modal>

      {/* 添加成员 Modal */}
      <Modal
        title="添加团队成员"
        open={addMemberModalVisible}
        onCancel={() => {
          setAddMemberModalVisible(false);
          memberForm.resetFields();
        }}
        footer={null}
        width={500}
      >
        <Form
          form={memberForm}
          layout="vertical"
          onFinish={handleAddMember}
        >
          <Form.Item
            name="user_id"
            label="用户ID"
            rules={[{ required: true, message: '请输入用户ID' }]}
          >
            <Input placeholder="输入要添加的用户ID" type="number" />
          </Form.Item>

          <Form.Item
            name="role"
            label="角色"
            initialValue="member"
          >
            <Select>
              <Option value="member">成员</Option>
              <Option value="admin">管理员</Option>
            </Select>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={addMemberMutation.isPending}
              >
                添加
              </Button>
              <Button onClick={() => setAddMemberModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default Teams;