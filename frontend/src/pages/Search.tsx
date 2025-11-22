import React, { useState } from 'react';
import {
  Card,
  Input,
  Select,
  DatePicker,
  Button,
  Row,
  Col,
  List,
  Tag,
  Typography,
  Spin,
  Empty,
  Pagination,
  AutoComplete,
  Tabs,
  Space,
  Badge,
  message
} from 'antd';
import {
  SearchOutlined,
  FileTextOutlined,
  TagsOutlined,
  TeamOutlined,
  CalendarOutlined,
  FilterOutlined,
  EyeOutlined,
  DownloadOutlined
} from '@ant-design/icons';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import dayjs from 'dayjs';
import {
  searchService,
  SearchType,
  SearchSortBy,
  SearchOrder,
  type SearchParams,
  type SearchResult,
  type SearchResultItem
} from '@/services/searchService';
import { documentService } from '@/services/documentService';
import { ROUTES, PAGINATION } from '@/constants';

const { Title, Text, Paragraph } = Typography;
const { RangePicker } = DatePicker;
const { Option } = Select;

const Search: React.FC = () => {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  // 搜索状态
  const [searchQuery, setSearchQuery] = useState('');
  const [searchType, setSearchType] = useState<SearchType>(SearchType.ALL);
  const [sortBy, setSortBy] = useState<SearchSortBy>(SearchSortBy.RELEVANCE);
  const [sortOrder, setSortOrder] = useState<SearchOrder>(SearchOrder.DESC);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState<number>(PAGINATION.DEFAULT_SIZE);

  // 过滤器状态
  const [teamId, setTeamId] = useState<number | undefined>();
  const [uploaderId, setUploaderId] = useState<number | undefined>();
  const [fileTypes, setFileTypes] = useState<string[]>([]);
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs, dayjs.Dayjs] | null>(null);

  // 搜索建议
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [showAdvancedFilters, setShowAdvancedFilters] = useState(false);

  // 构建搜索参数
  const buildSearchParams = (): SearchParams => {
    const params: SearchParams = {
      q: searchQuery,
      search_type: searchType,
      sort_by: sortBy,
      sort_order: sortOrder,
      page: currentPage,
      size: pageSize
    };

    if (teamId) params.team_id = teamId;
    if (uploaderId) params.uploader_id = uploaderId;
    if (fileTypes.length > 0) params.file_types = fileTypes.join(',');
    if (dateRange) {
      params.start_date = dateRange[0].format('YYYY-MM-DD');
      params.end_date = dateRange[1].format('YYYY-MM-DD');
    }

    return params;
  };

  // 搜索查询
  const {
    data: searchResult,
    isLoading: isSearching,
    error: searchError
  } = useQuery({
    queryKey: ['search', buildSearchParams()],
    queryFn: () => searchService.search(buildSearchParams()),
    enabled: searchQuery.length > 0,
    staleTime: 30000 // 30秒内不重新请求
  });

  // 热门搜索查询
  const { data: popularSearches } = useQuery({
    queryKey: ['popular-searches'],
    queryFn: () => searchService.getPopularSearches(),
    staleTime: 300000 // 5分钟缓存
  });

  // 搜索建议查询
  const handleSearchSuggestions = async (value: string) => {
    if (value.length < 2) {
      setSuggestions([]);
      return;
    }
    try {
      const suggestionResults = await searchService.getSearchSuggestions(value);
      setSuggestions(suggestionResults.map(s => s.text));
    } catch (error) {
      console.error('获取搜索建议失败:', error);
    }
  };

  // 执行搜索
  const handleSearch = (value: string) => {
    if (!value.trim()) {
      message.warning('请输入搜索关键词');
      return;
    }
    setSearchQuery(value.trim());
    setCurrentPage(1); // 重置页码
  };

  // 清空搜索
  const handleClearSearch = () => {
    setSearchQuery('');
    setCurrentPage(1);
  };

  // 重置过滤器
  const handleResetFilters = () => {
    setTeamId(undefined);
    setUploaderId(undefined);
    setFileTypes([]);
    setDateRange(null);
    setCurrentPage(1);
  };

  // 查看文档
  const handleViewDocument = async (item: SearchResultItem) => {
    if (item.type === SearchType.DOCUMENTS) {
      try {
        await documentService.viewDocument(item.id);
        navigate(`/documents/${item.id}`);
      } catch (error) {
        message.error('查看文档失败');
      }
    }
  };

  // 下载文档
  const handleDownloadDocument = async (item: SearchResultItem) => {
    if (item.type === SearchType.DOCUMENTS) {
      try {
        const response = await documentService.downloadDocument(item.id);
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', item.title);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);
        message.success('下载成功');
      } catch (error) {
        message.error('下载失败');
      }
    }
  };

  // 渲染搜索结果项
  const renderSearchResultItem = (item: SearchResultItem) => {
    const getIcon = () => {
      switch (item.type) {
        case SearchType.DOCUMENTS:
          return <FileTextOutlined style={{ fontSize: 20, color: '#1890ff' }} />;
        case SearchType.TAGS:
          return <TagsOutlined style={{ fontSize: 20, color: '#52c41a' }} />;
        case SearchType.TEAMS:
          return <TeamOutlined style={{ fontSize: 20, color: '#722ed1' }} />;
        default:
          return <FileTextOutlined style={{ fontSize: 20, color: '#666' }} />;
      }
    };

    const getTypeTag = () => {
      const typeMap: Record<SearchType, { color: string; text: string }> = {
        [SearchType.DOCUMENTS]: { color: 'blue', text: '文档' },
        [SearchType.TAGS]: { color: 'green', text: '标签' },
        [SearchType.TEAMS]: { color: 'purple', text: '团队' },
        [SearchType.USERS]: { color: 'orange', text: '用户' },
        [SearchType.ALL]: { color: 'default', text: '全部' }
      };
      const type = typeMap[item.type];
      return <Tag color={type.color}>{type.text}</Tag>;
    };

    const actions = [];
    if (item.type === SearchType.DOCUMENTS) {
      actions.push(
        <Button
          type="text"
          icon={<EyeOutlined />}
          onClick={() => handleViewDocument(item)}
        >
          查看
        </Button>
      );
      actions.push(
        <Button
          type="text"
          icon={<DownloadOutlined />}
          onClick={() => handleDownloadDocument(item)}
        >
          下载
        </Button>
      );
    }

    return (
      <List.Item key={`${item.type}-${item.id}`} actions={actions}>
        <List.Item.Meta
          avatar={getIcon()}
          title={
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span
                dangerouslySetInnerHTML={{
                  __html: item.highlight || item.title
                }}
                style={{ cursor: 'pointer' }}
                onClick={() => handleViewDocument(item)}
              />
              {getTypeTag()}
              {item.score > 0 && (
                <Badge
                  count={`${(item.score * 100).toFixed(0)}%`}
                  style={{ backgroundColor: '#52c41a' }}
                />
              )}
            </div>
          }
          description={
            <div>
              {item.description && (
                <Paragraph ellipsis={{ rows: 2 }}>
                  {item.description}
                </Paragraph>
              )}
              {item.content && (
                <Text type="secondary" style={{ fontSize: 12 }}>
                  匹配内容: {item.content}
                </Text>
              )}
              <div style={{ marginTop: 8, color: '#999', fontSize: 12 }}>
                创建时间: {dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}
                {item.updated_at && (
                  <span style={{ marginLeft: 16 }}>
                    更新时间: {dayjs(item.updated_at).format('YYYY-MM-DD HH:mm')}
                  </span>
                )}
              </div>
            </div>
          }
        />
      </List.Item>
    );
  };

  // 搜索类型标签
  const searchTypeTabs = [
    { key: SearchType.ALL, label: `全部 (${searchResult?.total || 0})`, icon: <SearchOutlined /> },
    { key: SearchType.DOCUMENTS, label: `文档 (${searchResult?.document_count || 0})`, icon: <FileTextOutlined /> },
    { key: SearchType.TAGS, label: `标签 (${searchResult?.tag_count || 0})`, icon: <TagsOutlined /> },
    { key: SearchType.TEAMS, label: `团队 (${searchResult?.team_count || 0})`, icon: <TeamOutlined /> },
  ];

  return (
    <div>
      <div style={{ marginBottom: 24 }}>
        <Title level={2}>搜索</Title>
        <Text type="secondary">在知识库中搜索文档、标签和团队</Text>
      </div>

      {/* 搜索框 */}
      <Card style={{ marginBottom: 16 }}>
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={16}>
            <AutoComplete
              style={{ width: '100%' }}
              options={suggestions.map(text => ({ value: text }))}
              onSearch={handleSearchSuggestions}
              onSelect={handleSearch}
            >
              <Input.Search
                size="large"
                placeholder="搜索文档、标签、团队..."
                allowClear
                enterButton={<SearchOutlined />}
                onSearch={handleSearch}
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
              />
            </AutoComplete>
          </Col>
          <Col xs={24} lg={8}>
            <Space>
              <Button
                icon={<FilterOutlined />}
                onClick={() => setShowAdvancedFilters(!showAdvancedFilters)}
              >
                高级筛选
              </Button>
              {searchQuery && (
                <Button onClick={handleClearSearch}>
                  清空搜索
                </Button>
              )}
            </Space>
          </Col>
        </Row>

        {/* 高级筛选 */}
        {showAdvancedFilters && (
          <div style={{ marginTop: 16, padding: 16, background: '#fafafa', borderRadius: 8 }}>
            <Row gutter={[16, 16]}>
              <Col xs={24} md={8}>
                <Select
                  placeholder="排序方式"
                  style={{ width: '100%' }}
                  value={sortBy}
                  onChange={setSortBy}
                >
                  <Option value={SearchSortBy.RELEVANCE}>相关性</Option>
                  <Option value={SearchSortBy.CREATED_AT}>创建时间</Option>
                  <Option value={SearchSortBy.UPDATED_AT}>更新时间</Option>
                  <Option value={SearchSortBy.TITLE}>标题</Option>
                  <Option value={SearchSortBy.POPULARITY}>热度</Option>
                </Select>
              </Col>
              <Col xs={24} md={8}>
                <Select
                  mode="multiple"
                  placeholder="文件类型"
                  style={{ width: '100%' }}
                  value={fileTypes}
                  onChange={setFileTypes}
                >
                  <Option value="application/pdf">PDF</Option>
                  <Option value="application/msword">Word</Option>
                  <Option value="text/plain">文本</Option>
                  <Option value="image/jpeg">图片</Option>
                </Select>
              </Col>
              <Col xs={24} md={8}>
                <RangePicker
                  style={{ width: '100%' }}
                  placeholder={['开始日期', '结束日期']}
                  value={dateRange}
                  onChange={(dates) => setDateRange(dates as [dayjs.Dayjs, dayjs.Dayjs] | null)}
                />
              </Col>
            </Row>
            <div style={{ marginTop: 16 }}>
              <Button onClick={handleResetFilters}>重置筛选</Button>
            </div>
          </div>
        )}
      </Card>

      {/* 热门搜索 */}
      {!searchQuery && popularSearches && popularSearches.length > 0 && (
        <Card title="热门搜索" style={{ marginBottom: 16 }}>
          <Space wrap>
            {popularSearches.map((query, index) => (
              <Tag
                key={index}
                style={{ cursor: 'pointer' }}
                onClick={() => handleSearch(query)}
              >
                {query}
              </Tag>
            ))}
          </Space>
        </Card>
      )}

      {/* 搜索结果 */}
      {searchQuery && (
        <Card>
          {isSearching ? (
            <div style={{ textAlign: 'center', padding: '50px 0' }}>
              <Spin size="large" />
              <div style={{ marginTop: 16 }}>搜索中...</div>
            </div>
          ) : searchError ? (
            <Empty
              description="搜索失败，请重试"
              image={Empty.PRESENTED_IMAGE_SIMPLE}
            />
          ) : searchResult ? (
            <>
              {/* 搜索类型标签 */}
              <Tabs
                activeKey={searchType}
                onChange={(key) => {
                  setSearchType(key as SearchType);
                  setCurrentPage(1);
                }}
                items={searchTypeTabs.map(tab => ({
                  key: tab.key,
                  label: (
                    <span>
                      {tab.icon}
                      <span style={{ marginLeft: 8 }}>{tab.label}</span>
                    </span>
                  )
                }))}
              />

              {/* 搜索建议 */}
              {searchResult.suggestions.length > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <Text type="secondary">您是否要找: </Text>
                  {searchResult.suggestions.map((suggestion, index) => (
                    <Tag
                      key={index}
                      style={{ cursor: 'pointer' }}
                      onClick={() => handleSearch(suggestion)}
                    >
                      {suggestion}
                    </Tag>
                  ))}
                </div>
              )}

              {/* 搜索结果列表 */}
              {searchResult.items.length === 0 ? (
                <Empty description="未找到相关结果" />
              ) : (
                <>
                  <List
                    itemLayout="vertical"
                    dataSource={searchResult.items}
                    renderItem={renderSearchResultItem}
                  />

                  {/* 分页 */}
                  <div style={{ textAlign: 'center', marginTop: 24 }}>
                    <Pagination
                      current={currentPage}
                      pageSize={pageSize}
                      total={searchResult.total}
                      showSizeChanger
                      showQuickJumper
                      showTotal={(total, range) =>
                        `第 ${range[0]}-${range[1]} 条，共 ${total} 条`
                      }
                      pageSizeOptions={PAGINATION.SIZE_OPTIONS.map(String)}
                      onChange={(page, size) => {
                        setCurrentPage(page);
                        if (size && size !== pageSize) {
                          setPageSize(size as number);
                        }
                      }}
                    />
                  </div>
                </>
              )}
            </>
          ) : (
            <Empty description="请输入搜索关键词" />
          )}
        </Card>
      )}
    </div>
  );
};

export default Search;