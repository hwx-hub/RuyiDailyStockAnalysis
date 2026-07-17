# 如意金股 RuyiDailyStockAnalysis

如意金股是一个面向股票研究与复盘的 AI 量化分析系统。项目集成行情数据、新闻检索、大模型分析、Agent 问答、历史报告、回测、自选股与通知推送能力，可用于 A 股及多市场股票的日常研究、分析记录和策略辅助。

> 本项目仅用于学习、研究和辅助分析，不构成任何投资建议。股票市场有风险，投资决策请自行判断并承担结果。

## 项目截图

![如意金股 Web 首页](docs/assets/github-home-preview.png)

## 核心功能

- **AI 股票分析**：输入股票代码或名称，生成趋势判断、操作建议、买卖点位、风险提示和完整分析报告。
- **多数据源接入**：支持 AkShare、Tushare、Baostock、Yahoo Finance 等数据源，可按实际可用性配置。
- **新闻与事件检索**：结合搜索服务和新闻源，为分析补充市场事件、公告、舆情和催化因素。
- **Agent 追问**：围绕已生成报告继续提问，支持对结论、风险、数据来源和操作逻辑进行追问。
- **历史报告管理**：保存历史分析记录，支持查看、复盘和对比趋势变化。
- **自选股工作区**：管理关注股票，支持批量分析和任务状态查看。
- **大盘复盘**：生成市场综述、主要指数表现、行业热点和风险提示。
- **回测与持仓模块**：提供策略回看、持仓管理和辅助决策入口。
- **本地 Web 服务**：通过浏览器访问可视化工作台，适合课堂展示、生产实习和个人研究。

## 技术栈

| 模块 | 技术 |
| --- | --- |
| 后端 | Python、FastAPI 风格服务入口、数据采集与分析流程 |
| 前端 | React、TypeScript、Vite、Tailwind CSS |
| AI 调用 | OpenAI 兼容接口、硅基流动等可配置大模型服务 |
| 数据源 | AkShare、Tushare、Baostock、Yahoo Finance 等 |
| 自动化 | 脚本化任务、可选 GitHub Actions / Docker 部署 |

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/你的用户名/RuyiDailyStockAnalysis.git
cd RuyiDailyStockAnalysis
```

### 2. 创建并激活虚拟环境

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. 安装 Python 依赖

```powershell
pip install -r requirements.txt
```

### 4. 安装并构建前端

```powershell
cd apps\dsa-web
npm install
npm run build
cd ..\..
```

### 5. 配置环境变量

复制示例配置：

```powershell
Copy-Item .env.example .env
```

然后编辑 `.env`，至少配置一个可用的大模型服务。敏感信息不要提交到 GitHub，项目 `.gitignore` 已默认忽略 `.env`、`key.txt`、日志、数据库和运行产物。

### 6. 启动本地 Web 服务

```powershell
.\.venv\Scripts\python.exe main.py --serve-only --host 127.0.0.1 --port 8000
```

浏览器访问：

```text
http://127.0.0.1:8000
```

健康检查：

```text
http://127.0.0.1:8000/api/health
```

正常响应示例：

```json
{"status":"ok"}
```

## 常用命令

```powershell
# 启动 Web 服务
.\.venv\Scripts\python.exe main.py --serve-only --host 127.0.0.1 --port 8000

# 执行一次分析
.\.venv\Scripts\python.exe main.py --stocks 600519

# 大盘复盘
.\.venv\Scripts\python.exe main.py --market-review

# 调试运行
.\.venv\Scripts\python.exe main.py --debug

# 前端检查与构建
cd apps\dsa-web
npm run lint
npm run build
```

## 目录结构

```text
RuyiDailyStockAnalysis/
├── api/                  # API 与服务相关代码
├── apps/dsa-web/          # Web 前端
├── data_provider/         # 行情与数据源适配
├── docs/                  # 项目文档与截图资源
├── scripts/               # 辅助脚本
├── src/                   # 核心分析逻辑
├── strategies/            # 策略与分析配置
├── tests/                 # 测试
├── main.py                # 主入口
├── requirements.txt       # Python 依赖
└── README.md
```

## 配置提示

- `.env`：本地环境配置，包含 API Key、模型、数据源、通知渠道等，禁止上传。
- `key.txt`：本地临时密钥文件，禁止上传。
- `static/`：前端构建产物，默认不纳入 Git。
- `data/`、`logs/`、`reports/`：运行数据、日志和报告，默认不纳入 Git。
- 如果使用 Tushare、硅基流动或其他服务，请在本地 `.env` 中配置，不要写入 README 或代码。

## GitHub 上传前检查

上传前建议确认以下内容：

```powershell
git status
git check-ignore -v .env key.txt
```

如果 `.env` 和 `key.txt` 能被 `.gitignore` 命中，说明不会被提交。

## 作者

- 中文名：如意金股
- 英文名：RuyiDailyStockAnalysis
- 作者：胡文兴

## License

本项目采用 MIT License。详见 [LICENSE](LICENSE)。
