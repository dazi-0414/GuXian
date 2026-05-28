# 股仙 GuXian — AI 股票分析平台

一个基于 Vue 3 + Django 的全栈股票数据分析与 AI 解读平台。

## 功能

- 📈 实时股票行情与 K 线图展示（支持 A 股）
- 📊 技术指标计算（MA / MACD / RSI / 布林带）
- 🤖 AI 智能解读 — 用大语言模型分析股票走势
- 🔍 股票搜索与自选股管理
- 👤 用户注册与个性化设置

## 技术栈

| 层面 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Pinia + ECharts |
| 后端 | Django + Django REST Framework |
| 数据库 | MySQL (开发用 SQLite) |
| AI | OpenAI API / 兼容接口 |
| 数据源 | AKShare / 东方财富免费接口 |

## 快速开始

### 后端

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 即可使用。

## 项目结构

```
GuXian/
├── backend/          # Django 后端
│   ├── guxian/      # 项目配置
│   ├── stocks/      # 股票应用
│   └── manage.py
├── frontend/         # Vue 3 前端
│   └── src/
│       ├── views/       # 页面
│       ├── components/  # 组件
│       └── api/         # API 封装
└── README.md
```
