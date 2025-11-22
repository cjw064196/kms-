import React, { useState } from 'react';
import {
  Card,
  Upload as AntUpload,
  Form,
  Input,
  Select,
  Button,
  Typography,
  message,
  Progress,
  Space
} from 'antd';
import { InboxOutlined, CheckCircleOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { documentService } from '@/services/documentService';
import { FILE_CONFIG, ROUTES, VISIBILITY } from '@/constants';
import type { DocumentForm, UploadProgress } from '@/types';

const { Title } = Typography;
const { TextArea } = Input;
const { Dragger } = AntUpload;

// 自定义样式覆盖
const customUploadStyles = `
  .custom-upload-dragger {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    position: relative !important;
  }
  .custom-upload-dragger::before,
  .custom-upload-dragger::after {
    display: none !important;
    content: none !important;
    border: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger * {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger .ant-upload.ant-upload-drag {
    border: none !important;
    background: #fafafa !important;
    border-radius: 6px !important;
    outline: none !important;
    box-shadow: none !important;
    position: relative !important;
  }
  .custom-upload-dragger .ant-upload.ant-upload-drag::before,
  .custom-upload-dragger .ant-upload.ant-upload-drag::after {
    display: none !important;
    content: none !important;
    border: none !important;
    box-shadow: none !important;
    background: none !important;
  }
  .custom-upload-dragger .ant-upload-drag-container {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger .ant-upload.ant-upload-drag:hover {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger .ant-upload.ant-upload-drag.ant-upload-drag-hover {
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger .ant-upload-btn {
    box-shadow: none !important;
    border: none !important;
  }
  .custom-upload-dragger .ant-upload-drag-icon {
    border: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger .ant-upload-text {
    border: none !important;
    box-shadow: none !important;
  }
  .custom-upload-dragger .ant-upload-hint {
    border: none !important;
    box-shadow: none !important;
  }
  .ant-form-item {
    margin-bottom: 16px !important;
  }
  .ant-form-item-label {
    padding-bottom: 0 !important;
  }
`;

// 动态注入样式
if (typeof document !== 'undefined') {
  const styleElement = document.createElement('style');
  styleElement.textContent = customUploadStyles;
  if (!document.head.querySelector('style[data-upload-custom]')) {
    styleElement.setAttribute('data-upload-custom', 'true');
    document.head.appendChild(styleElement);
  }
}

const UploadPage: React.FC = () => {
  const [form] = Form.useForm();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [uploadProgress, setUploadProgress] = useState<UploadProgress[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadedDocumentId, setUploadedDocumentId] = useState<number | null>(null);

  // 创建文档
  const createDocumentMutation = useMutation({
    mutationFn: (data: DocumentForm) => documentService.createDocument(data),
    onSuccess: (document) => {
      message.success('文档创建成功');
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      navigate(ROUTES.DOCUMENTS);
    },
    onError: () => {
      message.error('文档创建失败');
    },
  });

  // 文件上传处理
  const handleFileUpload = async (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      setIsUploading(true);

      const uploadItem: UploadProgress = {
        file,
        progress: 0,
        status: 'uploading',
      };

      setUploadProgress(prev => [...prev, uploadItem]);

      documentService.uploadFile(
        file,
        undefined,
        (progress) => {
          setUploadProgress(prev =>
            prev.map(item =>
              item.file === file
                ? { ...item, progress }
                : item
            )
          );
        }
      )
      .then(response => {
        setUploadProgress(prev =>
          prev.map(item =>
            item.file === file
              ? { ...item, progress: 100, status: 'success' }
              : item
          )
        );
        setIsUploading(false);
        const data = response.data.data;
        if (data?.document_id) {
          setUploadedDocumentId(data.document_id);
        }
        resolve(data.file_path);
      })
      .catch(error => {
        setUploadProgress(prev =>
          prev.map(item =>
            item.file === file
              ? { ...item, status: 'error', error: error.message }
              : item
          )
        );
        setIsUploading(false);
        reject(error);
      });
    });
  };

  const uploadProps = {
    name: 'file',
    multiple: false,
    showUploadList: false,
    beforeUpload: (file: File) => {
      // 文件类型检查
      if (!FILE_CONFIG.ALLOWED_TYPES.includes(file.type as any)) {
        message.error('不支持的文件类型');
        return false;
      }

      // 文件大小检查
      if (file.size > FILE_CONFIG.MAX_SIZE) {
        message.error('文件大小不能超过 100MB');
        return false;
      }

      // 自定义上传
      handleFileUpload(file).catch(error => {
        message.error(`上传失败: ${error.message}`);
      });

      return false; // 阻止默认上传
    },
    onDrop(e: any) {
      console.log('Dropped files', e.dataTransfer.files);
    },
  };

  const onFinish = async (values: DocumentForm) => {
    try {
      const successfulUploads = uploadProgress.filter(item => item.status === 'success');
      if (successfulUploads.length === 0) {
        message.warning('请先上传文件');
        return;
      }

      if (uploadedDocumentId) {
        const updated = await documentService.updateDocument(uploadedDocumentId, values);
        message.success('文档更新成功');
        queryClient.invalidateQueries({ queryKey: ['documents'] });
        navigate(ROUTES.DOCUMENTS);
        return;
      }

      await createDocumentMutation.mutateAsync(values);
    } catch (error) {
      console.error('创建或更新文档失败:', error);
    }
  };

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>上传文档</Title>
        <p style={{ color: '#666' }}>上传文档到知识库</p>
      </div>

      <Card>
        <Form
          form={form}
          layout="vertical"
          onFinish={onFinish}
        >
          <Form.Item
            label={
              <span style={{
                color: '#262626',
                position: 'relative',
                zIndex: 10,
                backgroundColor: '#fff',
                padding: '0 4px',
                marginBottom: '8px',
                display: 'inline-block'
              }}>
                <span style={{ color: '#ff4d4f', marginRight: 4 }}>*</span>
                选择文件
              </span>
            }
            style={{ marginBottom: 8 }}
          >
            <div
              onClick={() => {
                const fileInput = document.createElement('input');
                fileInput.type = 'file';
                fileInput.accept = FILE_CONFIG.ALLOWED_TYPES.join(',');
                fileInput.onchange = (e) => {
                  const file = (e.target as HTMLInputElement).files?.[0];
                  if (file) {
                    handleFileUpload(file).catch(error => {
                      message.error(`上传失败: ${error.message}`);
                    });
                  }
                };
                fileInput.click();
              }}
              onDrop={(e) => {
                e.preventDefault();
                const file = e.dataTransfer.files[0];
                if (file) {
                  // 文件类型检查
                  if (!FILE_CONFIG.ALLOWED_TYPES.includes(file.type as any)) {
                    message.error('不支持的文件类型');
                    return;
                  }
                  // 文件大小检查
                  if (file.size > FILE_CONFIG.MAX_SIZE) {
                    message.error('文件大小不能超过 100MB');
                    return;
                  }
                  handleFileUpload(file).catch(error => {
                    message.error(`上传失败: ${error.message}`);
                  });
                }
              }}
              onDragOver={(e) => e.preventDefault()}
              style={{
                backgroundColor: '#fafafa',
                border: 'none',
                borderRadius: '6px',
                padding: '40px 20px',
                textAlign: 'center',
                cursor: 'pointer',
                transition: 'all 0.3s ease',
                outline: 'none',
                boxShadow: 'none',
                marginTop: '8px'
              }}
            >
              <p style={{ marginBottom: 16 }}>
                <InboxOutlined style={{ fontSize: 48, color: '#1890ff' }} />
              </p>
              <p style={{
                fontSize: 16,
                color: '#262626',
                margin: '0 0 8px 0',
                fontWeight: 500
              }}>
                {isUploading ? '正在上传...' : '点击或拖拽文件到此区域上传'}
              </p>
              <p style={{
                fontSize: 14,
                color: '#8c8c8c',
                margin: 0,
                lineHeight: '1.5'
              }}>
                支持 PDF、Word、文本和图片文件，单个文件不超过 100MB
              </p>
            </div>

            {/* 显示上传进度 */}
            {uploadProgress.length > 0 && (
              <div style={{ marginTop: 16 }}>
                {uploadProgress.map((item, index) => (
                  <div key={index} style={{ marginBottom: 8 }}>
                    <div style={{ display: 'flex', alignItems: 'center', marginBottom: 4 }}>
                      <span style={{ flex: 1 }}>{item.file.name}</span>
                      {item.status === 'success' && (
                        <CheckCircleOutlined style={{ color: '#52c41a' }} />
                      )}
                    </div>
                    <Progress
                      percent={item.progress}
                      status={item.status === 'error' ? 'exception' : undefined}
                      showInfo={item.status !== 'success'}
                    />
                    {item.status === 'error' && item.error && (
                      <div style={{ color: '#ff4d4f', fontSize: 12, marginTop: 4 }}>
                        {item.error}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </Form.Item>

          <Form.Item
            name="title"
            label="文档标题"
            rules={[{ required: true, message: '请输入文档标题' }]}
          >
            <Input placeholder="输入文档标题" />
          </Form.Item>

          <Form.Item
            name="description"
            label="文档描述"
          >
            <TextArea
              rows={4}
              placeholder="输入文档描述（可选）"
            />
          </Form.Item>

          <Form.Item
            name="tags"
            label="标签"
          >
            <Select
              mode="tags"
              placeholder="选择或创建标签"
              options={[
                { label: '技术文档', value: '技术文档' },
                { label: '产品规划', value: '产品规划' },
                { label: '会议纪要', value: '会议纪要' },
                { label: 'API文档', value: 'API文档' },
                { label: '设计规范', value: '设计规范' },
              ]}
            />
          </Form.Item>

          <Form.Item
            name="visibility"
            label="可见性"
            initialValue={VISIBILITY.TEAM}
            rules={[{ required: true, message: '请选择可见性' }]}
          >
            <Select>
              <Select.Option value={VISIBILITY.PUBLIC}>公开</Select.Option>
              <Select.Option value={VISIBILITY.TEAM}>团队可见</Select.Option>
              <Select.Option value={VISIBILITY.PRIVATE}>仅自己可见</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                size="large"
                loading={createDocumentMutation.isPending}
                disabled={isUploading || uploadProgress.filter(item => item.status === 'success').length === 0}
              >
                创建文档
              </Button>
              <Button
                size="large"
                onClick={() => navigate(ROUTES.DOCUMENTS)}
              >
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default UploadPage;