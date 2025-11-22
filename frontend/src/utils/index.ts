// 格式化文件大小
export const formatFileSize = (bytes?: number): string => {
  if (!bytes || bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

// 格式化日期
export const formatDate = (date: string | Date, format = 'YYYY-MM-DD HH:mm'): string => {
  const dayjs = require('dayjs');
  return dayjs(date).format(format);
};

// 截断文本
export const truncateText = (text: string, maxLength: number): string => {
  if (text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};

// 防抖函数
export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  delay: number
): ((...args: Parameters<T>) => void) => {
  let timeoutId: ReturnType<typeof setTimeout>;
  return (...args: Parameters<T>) => {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => func.apply(null, args), delay);
  };
};

// 获取文件类型图标颜色
export const getFileTypeColor = (fileType?: string): string => {
  if (!fileType) return '#1890ff';

  const type = fileType.toLowerCase();
  if (type.includes('pdf')) return '#ff4d4f';
  if (type.includes('word') || type.includes('doc')) return '#1890ff';
  if (type.includes('excel') || type.includes('sheet')) return '#52c41a';
  if (type.includes('text') || type.includes('txt')) return '#722ed1';
  if (type.includes('image') || type.includes('png') || type.includes('jpg') || type.includes('jpeg')) return '#fa8c16';

  return '#1890ff';
};

// 获取可见性标签颜色
export const getVisibilityColor = (visibility: string): string => {
  switch (visibility) {
    case 'public': return 'green';
    case 'team': return 'blue';
    case 'private': return 'orange';
    default: return 'default';
  }
};

// 获取可见性标签文本
export const getVisibilityText = (visibility: string): string => {
  switch (visibility) {
    case 'public': return '公开';
    case 'team': return '团队';
    case 'private': return '私有';
    default: return '未知';
  }
};