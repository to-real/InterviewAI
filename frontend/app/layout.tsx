import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import '../styles/globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'InterviewAI - AI面试准备系统',
  description: '通过AI智能体模拟真实面试场景，帮助您提升面试表现',
  keywords: ['AI面试', '面试准备', '产品经理面试', '智能体', 'InterviewAI'],
  authors: [{ name: 'InterviewAI Team' }],
  viewport: 'width=device-width, initial-scale=1',
  themeColor: '#3b82f6',
  icons: {
    icon: '/favicon.ico',
    apple: '/apple-touch-icon.png',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN" className="h-full">
      <body className={inter.className + ' h-full antialiased'}>
        <div className="min-h-full flex flex-col">
          {/* Header */}
          <header className="bg-white border-b border-secondary-200">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
              <div className="flex justify-between items-center py-4">
                <div className="flex items-center space-x-2">
                  <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                    <span className="text-white font-bold text-sm">AI</span>
                  </div>
                  <h1 className="text-xl font-bold text-secondary-900">InterviewAI</h1>
                </div>

                <nav className="flex items-center space-x-6">
                  <a
                    href="/"
                    className="text-secondary-600 hover:text-secondary-900 transition-colors"
                  >
                    首页
                  </a>
                  <a
                    href="/#features"
                    className="text-secondary-600 hover:text-secondary-900 transition-colors"
                  >
                    功能
                  </a>
                  <a
                    href="/#about"
                    className="text-secondary-600 hover:text-secondary-900 transition-colors"
                  >
                    关于
                  </a>
                </nav>

                <div className="flex items-center space-x-4">
                  <button className="btn btn-outline px-4 py-2 text-sm">
                    登录
                  </button>
                </div>
              </div>
            </div>
          </header>

          {/* Main Content */}
          <main className="flex-1">
            {children}
          </main>

          {/* Footer */}
          <footer className="bg-secondary-50 border-t border-secondary-200">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
              <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
                <div className="col-span-1 md:col-span-2">
                  <div className="flex items-center space-x-2 mb-4">
                    <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
                      <span className="text-white font-bold text-sm">AI</span>
                    </div>
                    <h3 className="text-lg font-bold text-secondary-900">InterviewAI</h3>
                  </div>
                  <p className="text-secondary-600 text-sm mb-4">
                    基于多智能体技术的AI面试准备系统，通过模拟真实面试场景，
                    帮助候选人发现简历薄弱点并提升面试表现。
                  </p>
                  <p className="text-secondary-500 text-xs">
                    © 2025 InterviewAI. All rights reserved.
                  </p>
                </div>

                <div>
                  <h4 className="font-semibold text-secondary-900 mb-4">产品功能</h4>
                  <ul className="space-y-2 text-sm text-secondary-600">
                    <li>AI简历分析</li>
                    <li>智能面试对话</li>
                    <li>多维度评分</li>
                    <li>个性化建议</li>
                  </ul>
                </div>

                <div>
                  <h4 className="font-semibold text-secondary-900 mb-4">技术支持</h4>
                  <ul className="space-y-2 text-sm text-secondary-600">
                    <li>MetaGPT框架</li>
                    <li>Claude Sonnet 4</li>
                    <li>Next.js 15</li>
                    <li>FastAPI</li>
                  </ul>
                </div>
              </div>
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}