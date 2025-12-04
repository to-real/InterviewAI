# InterviewAI 部署指南

## 🚀 Vercel + Railway 部署方案

### 前端部署 (Vercel)

#### 1. 安装 Vercel CLI
```bash
npm i -g vercel
```

#### 2. 配置环境变量
在 Vercel Dashboard 中添加：
- `NEXT_PUBLIC_API_URL`: Railway后端URL (部署后获得)

#### 3. 部署到 Vercel
```bash
cd frontend
vercel --prod
```

#### 4. 自定义域名 (可选)
在 Vercel Dashboard 中配置你的域名

### 后端部署 (Railway)

#### 方案1: Railway (推荐)
1. Fork 这个项目到 GitHub
2. 连接到 [Railway](https://railway.app)
3. 选择 GitHub 仓库
4. 配置环境变量：
   ```
   ANTHROPIC_API_KEY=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
   OPENROUTER_API_KEY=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
   API_HOST=0.0.0.0
   API_PORT=8000
   ```

#### 方案2: Render
1. 创建 [Render](https://render.com) 账号
2. 连接 GitHub 仓库
3. 创建 Web Service
4. 配置环境变量
5. 部署

#### 方案3: Heroku
1. 创建 Heroku 账号
2. 安装 Heroku CLI
3. 创建应用
```bash
heroku create your-app-name
heroku config:set ANTHROPIC_API_KEY=sk-or-v1-...
heroku config:set OPENROUTER_API_KEY=sk-or-v1-...
git push heroku main
```

### 🔧 部署检查清单

#### 前端
- [ ] Next.js 构建成功
- [ ] API URL 环境变量配置
- [ ] 所有路由正常工作
- [ ] CORS 配置正确

#### 后端
- [ ] Python 依赖正确安装
- [ ] 环境变量配置完成
- [ ] OpenRouter API Key 有效
- [ ] 健康检查端点正常
- [ ] 所有 API 端点测试通过

### 🌍 域名配置

#### Vercel 自定义域名
1. 在 Vercel Dashboard 中添加域名
2. 配置 DNS 记录
3. 启用 HTTPS

#### Railway 自定义域名
1. 在 Railway Dashboard 中添加域名
2. 配置 CNAME 记录

### 🔒 安全配置

#### 环境变量
- 使用强密码和 API Keys
- 定期轮换 API Keys
- 不要在代码中硬编码敏感信息

#### CORS 配置
```python
# 在后端配置允许的域名
origins = [
    "https://yourdomain.vercel.app",
    "https://www.yourdomain.com"
]
```

### 📊 监控和日志

#### Vercel Analytics
- 访问量统计
- 性能监控
- 错误追踪

#### Railway Logs
- 应用日志查看
- 错误监控
- 性能指标

### 💰 成本估算

#### Vercel (前端)
- Hobby: $0/月 (个人项目)
- Pro: $20/月 (商业项目)

#### Railway (后端)
- Hobby: $5/月 (基本使用)
- Pro: $20/月 (高使用量)

#### OpenRouter API
- $0.15/百万 tokens (Claude Sonnet-4)
- 每次面试约 $0.01-0.05

### 🚨 故障排除

#### 常见问题
1. **CORS 错误**: 检查后端 CORS 配置
2. **API 超时**: 增加前端 timeout 设置
3. **环境变量未生效**: 重新部署应用
4. **API Key 失效**: 检查 OpenRouter 账户余额

#### 调试工具
- Vercel Logs
- Railway Logs
- 浏览器开发者工具
- Postman API 测试

### 📝 部署后测试

1. **基础功能测试**
   - 健康检查: `GET /health`
   - 简历上传和解析
   - 面试启动和流程

2. **API 端点测试**
   - `POST /api/interview/start`
   - `POST /api/interview/answer`
   - `GET /api/interview/session/{id}/status`
   - `GET /api/interview/session/{id}/report`
   - `POST /api/pdf/parse`

3. **性能测试**
   - 页面加载速度
   - API 响应时间
   - 并发用户处理

部署完成后，访问你的域名开始使用 InterviewAI！🎉