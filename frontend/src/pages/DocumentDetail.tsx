import React, { useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, Typography, Tag, Button, Space, Spin, message } from 'antd';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { documentService } from '@/services/documentService';
import { ROUTES, STORAGE_KEYS } from '@/constants';
import type { Document } from '@/types';
import dayjs from 'dayjs';
import { FileOutlined, DownloadOutlined, DeleteOutlined } from '@ant-design/icons';

const { Title } = Typography;

const DocumentDetail: React.FC = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const docId = useMemo(() => Number(id), [id]);

  const { data: doc, isLoading } = useQuery({
    queryKey: ['document', docId],
    queryFn: async () => await documentService.getDocument(docId),
    enabled: !!docId,
  });

  const { data: contentData, isLoading: contentLoading } = useQuery({
    queryKey: ['document-content', docId],
    queryFn: async () => await documentService.getDocumentContent(docId),
    enabled: !!docId,
  });

  const deleteMutation = useMutation({
    mutationFn: (documentId: number) => documentService.deleteDocument(documentId),
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      navigate(ROUTES.DOCUMENTS);
    },
    onError: () => {
      message.error('删除失败');
    },
  });

  const downloadMutation = useMutation({
    mutationFn: async () => documentService.downloadDocument(docId),
    onSuccess: (response) => {
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', doc?.file_name || doc?.title || 'download');
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      message.success('下载成功');
    },
    onError: () => {
      message.error('下载失败');
    },
  });

  const getPreviewUrl = (documentId: number) => {
    const token = localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
    const baseUrl = `${process.env.REACT_APP_API_URL || 'http://localhost:8000'}/api/v1/documents/${documentId}/preview`;
    return token ? `${baseUrl}?token=${encodeURIComponent(token)}` : baseUrl;
  };

  return (
    <Card>
      {isLoading || !doc ? (
        <div style={{ textAlign: 'center', padding: 50 }}>
          <Spin size="large" />
        </div>
      ) : (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <div>
              <Title level={3}>{doc.title}</Title>
              <div style={{ color: '#999' }}>
                {dayjs(doc.created_at).format('YYYY-MM-DD HH:mm')}
                <Tag color={
                  doc.visibility === 'public' ? 'green' :
                  doc.visibility === 'team' ? 'blue' : 'orange'
                } style={{ marginLeft: 8 }}>
                  {doc.visibility === 'public' ? '公开' : doc.visibility === 'team' ? '团队' : '私有'}
                </Tag>
              </div>
            </div>
            <Space>
              <Button onClick={() => navigate(ROUTES.DOCUMENTS)}>返回</Button>
              <Button icon={<DownloadOutlined />} onClick={() => downloadMutation.mutate()} disabled={!doc.file_path}>下载</Button>
              <Button icon={<DeleteOutlined />} danger loading={deleteMutation.isPending} onClick={() => deleteMutation.mutate(docId)}>删除</Button>
            </Space>
          </div>

          {doc.description && (
            <div style={{ marginBottom: 16 }}>{doc.description}</div>
          )}

          <Card>
            <Spin spinning={contentLoading}>
              {contentData ? (
                contentData.preview_type === 'text' && contentData.is_text ? (
                  <pre style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word', fontFamily: 'Monaco, Consolas, "Courier New", monospace', fontSize: 13, lineHeight: 1.5, backgroundColor: '#f5f5f5', padding: 16, borderRadius: 4, margin: 0 }}>
                    {contentData.content}
                  </pre>
                ) : contentData.preview_type === 'image' ? (
                  <div style={{ textAlign: 'center' }}>
                    <img src={getPreviewUrl(docId)} alt={contentData.file_name} style={{ maxWidth: '100%', maxHeight: 500, objectFit: 'contain' }} />
                  </div>
                ) : contentData.preview_type === 'pdf' ? (
                  <div style={{ textAlign: 'center' }}>
                    <iframe src={getPreviewUrl(docId)} style={{ width: '100%', height: 500, border: 'none' }} title={contentData.file_name} />
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', padding: 40, color: '#999' }}>
                    <FileOutlined style={{ fontSize: 48, marginBottom: 16 }} />
                    <div>{contentData.message || '此文件类型不支持在线预览，请下载查看'}</div>
                    <div style={{ marginTop: 8, fontSize: 12 }}>文件类型: {contentData.mime_type}</div>
                  </div>
                )
              ) : (
                <div style={{ textAlign: 'center', padding: 40 }}>
                  <Spin />
                </div>
              )}
            </Spin>
          </Card>
        </div>
      )}
    </Card>
  );
};

export default DocumentDetail;