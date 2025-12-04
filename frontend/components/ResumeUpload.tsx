'use client';

import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, X, Check } from 'lucide-react';
import { formatFileSize } from '@/lib/utils';

interface ResumeUploadProps {
  onResumeUpload: (text: string) => void;
  isLoading?: boolean;
}

export function ResumeUpload({ onResumeUpload, isLoading = false }: ResumeUploadProps) {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [resumeText, setResumeText] = useState<string>('');
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // 处理文件上传
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (!file) return;

    // 验证文件类型
    const allowedTypes = [
      'application/pdf',
      'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
      'text/plain',
    ];

    if (!allowedTypes.includes(file.type)) {
      setError('不支持的文件格式，请上传 PDF、Word 或纯文本文件');
      return;
    }

    // 验证文件大小（5MB限制）
    if (file.size > 5 * 1024 * 1024) {
      setError('文件大小不能超过 5MB');
      return;
    }

    setUploadedFile(file);
    setError(null);
    setIsProcessing(true);

    try {
      const text = await processFile(file);
      setResumeText(text);
      onResumeUpload(text);
    } catch (err: any) {
      setError(err.message || '文件处理失败，请重试');
    } finally {
      setIsProcessing(false);
    }
  }, [onResumeUpload]);

  // 处理文件内容提取
  const processFile = async (file: File): Promise<string> => {
    return new Promise(async (resolve, reject) => {
      try {
        let content = '';

        // 根据文件类型选择处理方式
        if (file.type === 'text/plain') {
          // 纯文本文件直接读取
          content = await readTextFile(file);
        } else if (file.type === 'application/pdf') {
          // PDF文件调用后端API解析
          content = await parsePDF(file);
        } else if (file.type.includes('word')) {
          // Word文件暂时不支持，提示用户转换为PDF或文本
          reject(new Error('Word文件解析功能开发中，请转换为PDF或文本文件'));
          return;
        } else {
          reject(new Error('不支持的文件格式'));
          return;
        }

        // 内容清理
        const cleanedContent = content
          .replace(/\s+/g, ' ') // 多个空格合并为单个
          .replace(/\n\s*\n/g, '\n') // 多个换符合并
          .trim();

        if (cleanedContent.length < 100) {
          reject(new Error('文件内容过少，请确保简历内容完整'));
          return;
        }

        resolve(cleanedContent);
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : String(error);
        reject(new Error(`文件处理失败: ${errorMessage}`));
      }
    });
  };

  // 读取纯文本文件
  const readTextFile = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        if (content) {
          resolve(content);
        } else {
          reject(new Error('文件内容为空'));
        }
      };
      reader.onerror = () => reject(new Error('文件读取失败'));
      reader.readAsText(file);
    });
  };

  // 解析PDF文件（暂时使用后端方案）
  const parsePDF = async (file: File): Promise<string> => {
    console.log('使用后端API解析PDF...');
    return await parsePDFWithBackend(file);
  };

  // 使用后端API解析PDF
  const parsePDFWithBackend = async (file: File): Promise<string> => {
    try {
      const fileData = await fileToBase64(file);

      const response = await fetch('http://localhost:8000/api/pdf/parse', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          file_data: fileData,
          filename: file.name
        })
      });

      if (!response.ok) {
        throw new Error(`后端请求失败: ${response.status}`);
      }

      const result = await response.json();

      if (!result.success) {
        throw new Error(result.error || '后端解析失败');
      }

      return result.text;
    } catch (error: any) {
      throw new Error(`后端解析失败: ${error.message || '网络连接失败'}`);
    }
  };

  // 将文件转换为base64
  const fileToBase64 = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const result = reader.result as string;
        // 移除data:application/pdf;base64,前缀
        const base64 = result.split(',')[1];
        resolve(base64);
      };
      reader.onerror = () => reject(new Error('文件读取失败'));
      reader.readAsDataURL(file);
    });
  };

  // 删除上传的文件
  const removeFile = () => {
    setUploadedFile(null);
    setResumeText('');
    setError(null);
    onResumeUpload('');
  };

  // 处理手动文本输入
  const handleTextChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const text = e.target.value;
    setResumeText(text);
    onResumeUpload(text);
    setError(null);
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    multiple: false,
    disabled: isLoading || isProcessing,
  });

  return (
    <div className="space-y-4">
      {/* 文件上传区域 */}
      {!uploadedFile ? (
        <div
          {...getRootProps()}
          className={`
            border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors
            ${isDragActive
              ? 'border-primary-400 bg-primary-50'
              : 'border-secondary-300 hover:border-secondary-400 bg-white'
            }
            ${(isLoading || isProcessing) ? 'opacity-50 cursor-not-allowed' : ''}
          `}
        >
          <input {...getInputProps()} />

          <div className="flex flex-col items-center space-y-3">
            <div className={`
              w-12 h-12 rounded-full flex items-center justify-center
              ${isDragActive ? 'bg-primary-100' : 'bg-secondary-100'}
            `}>
              {isProcessing ? (
                <div className="w-6 h-6 border-2 border-primary-600 border-t-transparent rounded-full animate-spin"></div>
              ) : (
                <Upload className={`w-6 h-6 ${isDragActive ? 'text-primary-600' : 'text-secondary-600'}`} />
              )}
            </div>

            <div>
              <p className="text-lg font-medium text-secondary-900">
                {isDragActive ? '释放文件到这里' : '拖拽简历文件到这里'}
              </p>
              <p className="text-sm text-secondary-500 mt-1">
                或者点击选择文件
              </p>
            </div>

            <div className="text-xs text-secondary-400">
              支持 PDF、Word、文本格式 • 最大 5MB
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-secondary-50 border border-secondary-200 rounded-lg p-4">
          <div className="flex items-start justify-between">
            <div className="flex items-start space-x-3">
              <div className="w-10 h-10 bg-success-100 rounded-full flex items-center justify-center">
                <Check className="w-5 h-5 text-success-600" />
              </div>
              <div>
                <div className="flex items-center space-x-2">
                  <FileText className="w-4 h-4 text-secondary-600" />
                  <span className="font-medium text-secondary-900">{uploadedFile.name}</span>
                  <span className="text-sm text-secondary-500">
                    ({formatFileSize(uploadedFile.size)})
                  </span>
                </div>
                <p className="text-sm text-secondary-600 mt-1">
                  文件已成功处理，提取了 {resumeText.length} 个字符
                </p>
              </div>
            </div>

            <button
              onClick={removeFile}
              disabled={isLoading}
              className="p-1 hover:bg-secondary-200 rounded-md transition-colors disabled:opacity-50"
            >
              <X className="w-4 h-4 text-secondary-600" />
            </button>
          </div>
        </div>
      )}

      {/* 错误提示 */}
      {error && (
        <div className="bg-error-50 border border-error-200 rounded-md p-3">
          <div className="flex items-center space-x-2">
            <X className="w-4 h-4 text-error-600" />
            <span className="text-sm text-error-800">{error}</span>
          </div>
        </div>
      )}

      {/* 手动输入文本区域 */}
      <div className="space-y-2">
        <label className="block text-sm font-medium text-secondary-700">
          或直接输入简历文本
        </label>
        <textarea
          value={resumeText}
          onChange={handleTextChange}
          disabled={isLoading}
          placeholder="在此粘贴或输入您的简历内容..."
          className="textarea min-h-[200px] disabled:opacity-50"
        />
        <div className="text-xs text-secondary-500 text-right">
          {resumeText.length} 个字符
        </div>
      </div>
    </div>
  );
}