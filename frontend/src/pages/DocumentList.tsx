import React, { useState } from 'react';
import {
  Card,
  List,
  Tag,
  Typography,
  Button,
  Input,
  Pagination,
  Select,
  Row,
  Col,
  Spin,
  message,
  Empty,
  Modal,
  Form,
  Cascader,
  Popconfirm
} from 'antd';
import {
  FileTextOutlined,
  DownloadOutlined,
  EyeOutlined,
  SearchOutlined,
  HeartOutlined,
  HeartFilled,
  UploadOutlined,
  FileOutlined,
  SettingOutlined,
  TagsOutlined,
  DeleteOutlined
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { documentService } from '@/services/documentService';
import { ROUTES, PAGINATION, STORAGE_KEYS } from '@/constants';
import type { Document } from '@/types';
import dayjs from 'dayjs';

const { Title } = Typography;
const { Search } = Input;
const { Option } = Select;

const DocumentList: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [searchKeyword, setSearchKeyword] = useState('');
  const [currentPage, setCurrentPage] = useState<number>(PAGINATION.DEFAULT_PAGE);
  const [pageSize, setPageSize] = useState<number>(PAGINATION.DEFAULT_SIZE);
  const [sortBy, setSortBy] = useState<string>('created_at');
  const [visibility, setVisibility] = useState<string>('');

  // 预览相关状态
  const [previewVisible, setPreviewVisible] = useState(false);
  // 权限管理相关状态
  const [permissionVisible, setPermissionVisible] = useState(false);
  const [currentDocument, setCurrentDocument] = useState<Document | null>(null);
  const [permissionForm] = Form.useForm();

  // 标签管理相关状态
  const [tagModalVisible, setTagModalVisible] = useState(false);
  const [tagForm] = Form.useForm();

  const [previewContent, setPreviewContent] = useState<{
    content?: string;
    file_name: string;
    mime_type: string;
    is_text: boolean;
    message?: string;
    preview_type?: string;
    document_id?: number;
  } | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);

  // 获取文档列表
  const {
    data: documentsResponse,
    isLoading
  } = useQuery({
    queryKey: ['documents', currentPage, pageSize, searchKeyword, sortBy, visibility],
    queryFn: async () => {
      return await documentService.searchDocuments({
        page: currentPage,
        size: pageSize,
        q: searchKeyword || undefined,
        visibility: visibility || undefined,
        status: 'active',
      });
    },
  });

  // 获取标签列表
  const { data: tagsResponse } = useQuery({
    queryKey: ['tags'],
    queryFn: async () => {
      const { tagService } = await import('@/services/tagService');
      return await tagService.getTags({
        page: 1,
        size: 100, // 获取更多标签用于选择
      });
    },
    staleTime: 300000 // 5分钟缓存
  });

  // 收藏/取消收藏
  const favoriteMutation = useMutation({
    mutationFn: (documentId: number) => documentService.toggleFavorite(documentId),
    onSuccess: (isFavorited, documentId) => {
      message.success(isFavorited ? '收藏成功' : '取消收藏成功');
      // 更新查询缓存
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
    onError: () => {
      message.error('操作失败');
    },
  });

  // 更新文档标签
  const updateTagsMutation = useMutation({
    mutationFn: ({ documentId, tagIds }: { documentId: number; tagIds: number[] }) =>
      documentService.updateDocumentTags(documentId, tagIds),
    onSuccess: () => {
      message.success('标签更新成功');
      setTagModalVisible(false);
      tagForm.resetFields();
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
    onError: () => {
      message.error('标签更新失败');
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (documentId: number) => documentService.deleteDocument(documentId),
    onSuccess: (_result, documentId) => {
      message.success('删除成功');
      const key = ['documents', currentPage, pageSize, searchKeyword, sortBy, visibility];
      const prev: any = queryClient.getQueryData(key);
      if (prev?.data) {
        const list = prev.data;
        const filtered = (list.data || []).filter((d: any) => d.id !== documentId);
        const next = {
          ...list,
          data: filtered,
          total: Math.max(0, (list.total || 0) - 1),
        };
        queryClient.setQueryData(key, { ...prev, data: next });
      }
      queryClient.invalidateQueries({ queryKey: ['documents'], exact: false });
    },
    onError: () => {
      message.error('删除失败');
    },
  });

  // 下载文档
  const downloadDocument = async (doc: Document) => {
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

  // 查看文档
  const viewDocument = async (doc: Document) => {
    try {
      await documentService.viewDocument(doc.id);
      navigate(`/documents/${doc.id}`);
    } catch (error) {
      message.error('查看失败');
    }
  };
  const formatFileSize = (bytes?: number | null) => {
    // 处理 null, undefined, 0 的情况
    if (bytes == null || bytes === 0) return '-';

    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    // 确保不超出数组范围
    const sizeIndex = Math.min(i, sizes.length - 1);
    const formattedSize = parseFloat((bytes / Math.pow(k, sizeIndex)).toFixed(2));

    return `${formattedSize} ${sizes[sizeIndex]}`;
  };

  const handleSearch = (value: string) => {
    setSearchKeyword(value);
    setCurrentPage(1); // 重置到第一页
  };

  const handlePageChange = (page: number, size?: number) => {
    setCurrentPage(page);
    if (size && size !== pageSize) {
      setPageSize(size as number);
    }
  };

  // 预览文档内容
  const previewDocument = async (doc: Document) => {
    setPreviewLoading(true);
    setPreviewVisible(true);
    try {
      const content = await documentService.getDocumentContent(doc.id);
      setPreviewContent({
        ...content,
        document_id: doc.id
      });
    } catch (error) {
      message.error('获取文档内容失败');
      setPreviewVisible(false);
    } finally {
      setPreviewLoading(false);
    }
  };

  // 获取预览URL
  const getPreviewUrl = (docId: number) => {
    const token = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    const baseUrl = `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/v1/documents/${docId}/preview`;
    return token ? `${baseUrl}?token=${encodeURIComponent(token)}` : baseUrl;
  };

  // 打开权限管理对话框
  const openPermissionModal = (doc: Document) => {
    setCurrentDocument(doc);
    setPermissionVisible(true);
  };

  // 关闭权限管理对话框
  const closePermissionModal = () => {
    setPermissionVisible(false);
    setCurrentDocument(null);
    permissionForm.resetFields();
  };

  // 打开标签管理对话框
  const openTagModal = (doc: Document) => {
    setCurrentDocument(doc);
    setTagModalVisible(true);
    // 设置当前文档的标签
    const currentTagIds = doc.tags?.map(tag => tag.id) || [];
    tagForm.setFieldValue('tag_ids', currentTagIds);
  };

  // 关闭标签管理对话框
  const closeTagModal = () => {
    setTagModalVisible(false);
    setCurrentDocument(null);
    tagForm.resetFields();
  };

  // 处理标签更新
  const handleUpdateTags = (values: { tag_ids: number[] }) => {
    if (!currentDocument) return;
    updateTagsMutation.mutate({
      documentId: currentDocument.id,
      tagIds: values.tag_ids || []
    });
  };

  const documents = documentsResponse?.data?.data || [];
  const total = documentsResponse?.data?.total || 0;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 24 }}>
        <div>
          <Title level={2}>文档管理</Title>
          <p style={{ color: '#666' }}>浏览和管理团队文档</p>
        </div>
        <Button
          type="primary"
          icon={<UploadOutlined />}
          onClick={() => navigate(ROUTES.UPLOAD)}
        >
          上传文档
        </Button>
      </div>

      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} md={12}>
            <Search
              placeholder="搜索文档标题、内容..."
              allowClear
              enterButton={<SearchOutlined />}
              size="large"
              onSearch={handleSearch}
              value={searchKeyword}
              onChange={(e) => setSearchKeyword(e.target.value)}
            />
          </Col>
          <Col xs={24} md={6}>
            <Select
              placeholder="可见性"
              allowClear
              size="large"
              style={{ width: '100%' }}
              value={visibility || undefined}
              onChange={setVisibility}
            >
              <Option value="public">公开</Option>
              <Option value="team">团队</Option>
              <Option value="private">私有</Option>
            </Select>
          </Col>
          <Col xs={24} md={6}>
            <Select
              placeholder="排序方式"
              size="large"
              style={{ width: '100%' }}
              value={sortBy}
              onChange={setSortBy}
            >
              <Option value="created_at">创建时间</Option>
              <Option value="updated_at">更新时间</Option>
              <Option value="download_count">下载次数</Option>
              <Option value="view_count">查看次数</Option>
            </Select>
          </Col>
        </Row>
      </Card>

      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '50px 0' }}>
          <Spin size="large" />
        </div>
      ) : (
        <Card>
          {documents.length === 0 ? (
            <Empty description="暂无文档" />
          ) : (
            <>
              <List
                itemLayout="vertical"
                dataSource={documents}
                renderItem={(doc: Document) => (
                  <List.Item
                    className="document-card"
                    key={doc.id}
                    actions={[
                      <Button
                        icon={<EyeOutlined />}
                        type="text"
                        onClick={() => viewDocument(doc)}
                      >
                        查看 ({doc.view_count})
                      </Button>,
                      <Button
                        icon={<FileOutlined />}
                        type="text"
                        onClick={() => previewDocument(doc)}
                      >
                        预览
                      </Button>,
                      <Button
                        icon={<DownloadOutlined />}
                        type="text"
                        onClick={() => downloadDocument(doc)}
                      >
                        下载 ({doc.download_count})
                      </Button>,
                      <Button
                        icon={<TagsOutlined />}
                        type="text"
                        onClick={() => openTagModal(doc)}
                        title="标签管理"
                      >
                        标签
                      </Button>,
                      <Button
                        icon={<SettingOutlined />}
                        type="text"
                        onClick={() => openPermissionModal(doc)}
                        title="权限管理"
                      >
                        权限
                      </Button>,
                      <Popconfirm
                        title="确认删除该文档?"
                        okText="删除"
                        cancelText="取消"
                        onConfirm={() => deleteMutation.mutate(doc.id)}
                      >
                        <Button
                          icon={<DeleteOutlined />}
                          type="text"
                          danger
                          loading={deleteMutation.isPending}
                        >
                          删除
                        </Button>
                      </Popconfirm>,
                      <Button
                        icon={(doc as any).is_favorited ? <HeartFilled /> : <HeartOutlined />}
                        type="text"
                        style={{ color: (doc as any).is_favorited ? '#ff4d4f' : undefined }}
                        loading={favoriteMutation.isPending}
                        onClick={() => favoriteMutation.mutate(doc.id)}
                      >
                        {(doc as any).is_favorited ? '已收藏' : '收藏'}
                      </Button>,
                    ]}
                    extra={
                      <div style={{ textAlign: 'right', color: '#666', minWidth: 100 }}>
                        <div>
                          {formatFileSize(doc.file_size)}
                        </div>
                        <div>{dayjs(doc.created_at).format('YYYY-MM-DD')}</div>
                        <Tag color={
                          doc.visibility === 'public' ? 'green' :
                          doc.visibility === 'team' ? 'blue' : 'orange'
                        }>
                          {doc.visibility === 'public' ? '公开' :
                           doc.visibility === 'team' ? '团队' : '私有'}
                        </Tag>
                      </div>
                    }
                  >
                    <List.Item.Meta
                      avatar={<FileTextOutlined style={{ fontSize: 24, color: '#1890ff' }} />}
                      title={
                        <span onClick={() => viewDocument(doc)} style={{ cursor: 'pointer' }}>
                          {doc.title}
                        </span>
                      }
                      description={
                        <div>
                          {doc.description && (
                            <p style={{ marginBottom: 8 }}>{doc.description}</p>
                          )}
                          <div style={{ marginBottom: 8 }}>
                            {doc.tags?.map(tag => (
                              <Tag key={tag.id} color={tag.color || 'blue'}>
                                {tag.name}
                              </Tag>
                            ))}
                          </div>
                          <div style={{ color: '#999', fontSize: 12 }}>
                            上传者: {doc.uploader?.full_name || doc.uploader?.username}
                            {doc.file_name && (
                              <span style={{ marginLeft: 16 }}>
                                文件: {doc.file_name}
                              </span>
                            )}
                          </div>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />

              <div style={{ textAlign: 'center', marginTop: 24 }}>
                <Pagination
                  current={currentPage}
                  pageSize={pageSize}
                  total={total}
                  showSizeChanger
                  showQuickJumper
                  showTotal={(total, range) =>
                    `第 ${range[0]}-${range[1]} 条，共 ${total} 条`
                  }
                  pageSizeOptions={PAGINATION.SIZE_OPTIONS.map(String)}
                  onChange={handlePageChange}
                />
              </div>
            </>
          )}
        </Card>
      )}

      {/* 预览Modal */}
      <Modal
        title={`预览文档: ${previewContent?.file_name || ''}`}
        open={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        footer={[
          <Button key="close" onClick={() => setPreviewVisible(false)}>
            关闭
          </Button>
        ]}
        width={800}
        style={{ top: 20 }}
      >
        <Spin spinning={previewLoading}>
          {previewContent && (
            <div style={{ maxHeight: '600px', overflow: 'auto' }}>
              {previewContent.preview_type === 'text' && previewContent.is_text ? (
                <pre style={{
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word',
                  fontFamily: 'Monaco, Consolas, "Courier New", monospace',
                  fontSize: '13px',
                  lineHeight: '1.5',
                  backgroundColor: '#f5f5f5',
                  padding: '16px',
                  borderRadius: '4px',
                  margin: 0
                }}>
                  {previewContent.content}
                </pre>
              ) : previewContent.preview_type === 'image' ? (
                <div style={{ textAlign: 'center' }}>
                  <img
                    src={getPreviewUrl(previewContent.document_id || 0)}
                    alt={previewContent.file_name}
                    style={{
                      maxWidth: '100%',
                      maxHeight: '500px',
                      objectFit: 'contain'
                    }}
                    onError={(e) => {
                      const target = e.target as HTMLImageElement;
                      target.style.display = 'none';
                      const errorDiv = target.nextElementSibling as HTMLDivElement;
                      if (errorDiv) {
                        errorDiv.style.display = 'block';
                      }
                    }}
                  />
                  <div style={{ display: 'none', padding: '40px', color: '#999' }}>
                    <FileOutlined style={{ fontSize: '48px', marginBottom: '16px' }} />
                    <div>图片加载失败</div>
                  </div>
                </div>
              ) : previewContent.preview_type === 'pdf' ? (
                <div style={{ textAlign: 'center' }}>
                  <iframe
                    src={getPreviewUrl(previewContent.document_id || 0)}
                    style={{
                      width: '100%',
                      height: '500px',
                      border: 'none'
                    }}
                    title={previewContent.file_name}
                  />
                </div>
              ) : (
                <div style={{
                  textAlign: 'center',
                  padding: '40px',
                  color: '#999'
                }}>
                  <FileOutlined style={{ fontSize: '48px', marginBottom: '16px' }} />
                  <div>{previewContent.message}</div>
                  <div style={{ marginTop: '8px', fontSize: '12px' }}>
                    文件类型: {previewContent.mime_type}
                  </div>
                </div>
              )}
            </div>
          )}
        </Spin>
      </Modal>

      {/* 权限管理Modal */}
      <Modal
        title={`权限管理: ${currentDocument?.title || ''}`}
        open={permissionVisible}
        onCancel={closePermissionModal}
        footer={[
          <Button key="close" onClick={closePermissionModal}>
            关闭
          </Button>
        ]}
        width={600}
      >
        <div>
          <p style={{ marginBottom: 16, color: '#666' }}>
            当前文档可见性:
            <Tag color={
              currentDocument?.visibility === 'public' ? 'green' :
              currentDocument?.visibility === 'team' ? 'blue' : 'orange'
            } style={{ marginLeft: 8 }}>
              {currentDocument?.visibility === 'public' ? '公开' :
               currentDocument?.visibility === 'team' ? '团队' : '私有'}
            </Tag>
          </p>

          <Form
            form={permissionForm}
            layout="inline"
            onFinish={(values) => {
              message.info('权限管理功能开发中，敬请期待！');
              console.log('权限设置:', values);
            }}
          >
            <Form.Item
              name="username"
              label="用户名"
              rules={[{ required: true, message: '请输入用户名' }]}
            >
              <Input placeholder="输入要授权的用户名" />
            </Form.Item>
            <Form.Item
              name="permission_type"
              label="权限类型"
              rules={[{ required: true, message: '请选择权限类型' }]}
            >
              <Select placeholder="选择权限类型" style={{ width: 120 }}>
                <Select.Option value="read">只读</Select.Option>
                <Select.Option value="write">读写</Select.Option>
                <Select.Option value="admin">管理</Select.Option>
              </Select>
            </Form.Item>
            <Form.Item>
              <Button type="primary" htmlType="submit">
                授权
              </Button>
            </Form.Item>
          </Form>

          <div style={{ marginTop: 24 }}>
            <h4>已授权用户</h4>
            <div style={{ color: '#999', padding: '20px 0', textAlign: 'center' }}>
              暂无特殊权限用户（功能开发中）
            </div>
          </div>
        </div>
      </Modal>

      {/* 标签管理Modal */}
      <Modal
        title={`标签管理: ${currentDocument?.title || ''}`}
        open={tagModalVisible}
        onCancel={closeTagModal}
        footer={null}
        width={600}
      >
        <Form
          form={tagForm}
          layout="vertical"
          onFinish={handleUpdateTags}
        >
          <Form.Item
            name="tag_ids"
            label="选择标签"
            help="可选择多个标签，按回车确认选择，不选择则清空所有标签"
          >
            <Select
              mode="multiple"
              placeholder="输入标签名称搜索，按回车确认"
              style={{ width: '100%' }}
              showSearch
              allowClear
              size="large"
              maxTagCount="responsive"
              options={tagsResponse?.data?.items?.map((tag: any) => ({
                label: tag.name,
                value: tag.id,
                desc: tag.description,
                color: tag.color
              }))}
              optionRender={(option) => (
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <span>
                    <Tag color={option.data.color} style={{ marginRight: 8 }}>
                      {option.data.label}
                    </Tag>
                  </span>
                  {option.data.desc && (
                    <span style={{ color: '#666', fontSize: 12 }}>
                      {option.data.desc}
                    </span>
                  )}
                </div>
              )}
              tagRender={(props) => {
                const tag = tagsResponse?.data?.items?.find((t: any) => t.id === props.value);
                return (
                  <Tag
                    color={tag?.color}
                    closable={props.closable}
                    onClose={props.onClose}
                    style={{ marginRight: 4 }}
                  >
                    {tag?.name}
                  </Tag>
                );
              }}
              filterOption={(input, option) => {
                const tag = tagsResponse?.data?.items?.find((t: any) => t.id === option?.value);
                return tag?.name?.toLowerCase().includes(input.toLowerCase()) ||
                       tag?.description?.toLowerCase().includes(input.toLowerCase());
              }}
              onKeyDown={(e) => {
                // 阻止回车键提交表单，让用户可以正常选择
                if (e.key === 'Enter') {
                  e.stopPropagation();
                }
              }}
            />
          </Form.Item>

          <Form.Item>
            <div style={{ textAlign: 'right' }}>
              <Button onClick={closeTagModal} style={{ marginRight: 8 }}>
                取消
              </Button>
              <Button
                type="primary"
                htmlType="submit"
                loading={updateTagsMutation.isPending}
              >
                更新标签
              </Button>
            </div>
          </Form.Item>
        </Form>

        {/* 当前文档标签预览 */}
        <div style={{ marginTop: 16, padding: 16, backgroundColor: '#f5f5f5', borderRadius: 4 }}>
          <div style={{ marginBottom: 8, fontWeight: 500 }}>当前标签:</div>
          <div>
            {currentDocument?.tags && currentDocument.tags.length > 0 ? (
              currentDocument.tags.map(tag => (
                <Tag key={tag.id} color={tag.color}>
                  {tag.name}
                </Tag>
              ))
            ) : (
              <span style={{ color: '#999' }}>暂无标签</span>
            )}
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default DocumentList;