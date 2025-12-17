# ReAct AI Agent Platform

基於 ReAct（Reasoning and Acting）模式的 AI Agent 平台，整合真實工具執行能力，串接本地 Ollama 模型服務。

![ReAct Agent](https://img.shields.io/badge/ReAct-Agent-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green)
![React](https://img.shields.io/badge/React-18-blue)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-purple)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey)

## 🎯 Demo

![ReAct 思考過程](screenshots/react_thinking_success.png)

*AI 使用 ReAct 模式查詢台積電股價，展示完整的 Thought → Action → Observation 流程*

## ✨ 特色功能

- 🔧 **真實工具執行** - AI 可呼叫股票 API、匯率 API、計算引擎等真實服務
- 🧠 **透明化推理** - 完整展示 Thought → Action → Observation → Answer 流程
- 🔄 **多步驟任務** - 支援複雜任務的多輪工具調用與推理
- ⚡ **即時串流** - SSE 串流輸出思考過程與工具執行結果
- 🔌 **可擴展架構** - 模組化工具設計，易於新增自訂工具
- 🗄️ **對話持久化** - SQLite 資料庫儲存對話歷史與工具執行記錄

## 📋 內建工具

| 工具 | 說明 | 範例 |
|------|------|------|
| 📈 stock | 查詢即時股價 | `stock[2330.TW]` |
| 💱 forex | 查詢匯率 | `forex[TWD,JPY]` |
| 🧮 calc | 數學計算 | `calc[1050*4.52]` |
| 🔍 search | 網路搜尋 | `search[台積電 2024]` |
| 🌤️ weather | 天氣查詢 | `weather[台北]` |
| 📚 wiki | 維基百科 | `wiki[人工智慧]` |
| 🕐 time | 時間查詢 | `time[Asia/Taipei]` |
| 🌐 translate | 翻譯 | `translate[Hello,zh-TW]` |

## 🚀 快速開始

### 前置需求

- Python 3.9+
- Node.js 18+
- Ollama（本地 LLM 伺服器）

### 1. 安裝 Ollama 並下載模型

```bash
# 安裝 Ollama (macOS)
brew install ollama

# 啟動 Ollama 服務
ollama serve

# 下載推薦模型（選擇其一）
ollama pull qwen2.5:7b      # 推薦：中文支援佳
ollama pull llama3.1:8b     # 英文為主
```

### 2. 啟動後端

```bash
cd backend

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt

# 啟動伺服器
python main.py
```

後端將在 http://localhost:8000 啟動

### 3. 啟動前端

```bash
cd frontend

# 安裝依賴
npm install

# 啟動開發伺服器
npm run dev
```

前端將在 http://localhost:5173 啟動

## 📖 使用範例

### 多工具股價查詢

```
使用者: 台達電今天的股價是多少?

💭 Thought: 用戶想查詢台達電的股價，我需要先找到股票代號。
⚡ Action: search[台達電 股票代號]
👁️ Observation: 搜尋結果顯示台達電股票代號為 2308.TW

💭 Thought: 找到了股票代號，現在可以查詢股價。
⚡ Action: stock[2308.TW]
👁️ Observation: {"symbol": "2308.TW", "price": 900, "change": "-1", ...}

✅ Answer: 台達電（2308.TW）今天股價約為 NT$900，較前一交易日下跌 1 元（-0.11%）。
```

## 🗄️ 資料庫架構

使用 SQLite + SQLAlchemy Async 儲存對話記錄：

```sql
-- 對話表
CREATE TABLE conversations (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(255),
    model VARCHAR(100) NOT NULL,
    tools_used JSON,
    created_at DATETIME,
    updated_at DATETIME
);

-- 訊息表
CREATE TABLE messages (
    id VARCHAR(36) PRIMARY KEY,
    conversation_id VARCHAR(36) REFERENCES conversations(id),
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    react_trace JSON,
    created_at DATETIME
);

-- 工具執行記錄表
CREATE TABLE tool_executions (
    id VARCHAR(36) PRIMARY KEY,
    message_id VARCHAR(36) REFERENCES messages(id),
    tool_name VARCHAR(50) NOT NULL,
    params TEXT,
    result JSON,
    success BOOLEAN,
    error TEXT,
    execution_time_ms INTEGER,
    created_at DATETIME
);
```

## 🛠️ API 端點

| 方法 | 端點 | 說明 |
|------|------|------|
| POST | `/api/chat` | 發送訊息（SSE 串流） |
| GET | `/api/tools` | 取得可用工具列表 |
| POST | `/api/tools/{name}/test` | 測試單一工具 |
| GET | `/api/models` | 取得可用模型列表 |
| GET | `/api/conversations` | 取得對話列表 |

## 📁 專案結構

```
react-agent-ollama/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置
│   ├── requirements.txt     # Python 依賴
│   ├── core/
│   │   ├── react_engine.py  # ReAct 引擎
│   │   ├── parser.py        # 輸出解析器
│   │   └── prompts.py       # Prompt 模板
│   ├── tools/
│   │   ├── base.py          # 工具基礎類
│   │   ├── executor.py      # 工具執行器
│   │   ├── stock_tool.py    # 股票工具
│   │   ├── forex_tool.py    # 匯率工具
│   │   ├── calc_tool.py     # 計算工具
│   │   ├── search_tool.py   # 搜尋工具
│   │   ├── weather_tool.py  # 天氣工具
│   │   ├── wiki_tool.py     # 維基百科工具
│   │   ├── time_tool.py     # 時間工具
│   │   └── translate_tool.py # 翻譯工具
│   ├── routes/              # API 路由
│   ├── llm/                 # Ollama 客戶端
│   └── db/                  # 資料庫模型
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # 主應用
│   │   ├── components/
│   │   │   ├── ChatView.jsx     # 聊天視圖
│   │   │   ├── ThinkingCard.jsx # 思考過程卡片
│   │   │   ├── Sidebar.jsx      # 側邊欄
│   │   │   ├── ToolsPanel.jsx   # 工具面板
│   │   │   └── WelcomeScreen.jsx
│   │   ├── index.css        # 樣式
│   │   └── main.jsx
│   └── package.json
├── screenshots/             # 測試截圖
├── TEST_RESULTS.md          # 完整測試報告
└── README.md
```

## ⚙️ 環境變數

建立 `.env` 檔案在 `backend/` 目錄：

```env
# Ollama 設定
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b

# LLM 參數
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048

# 選用 API 金鑰
OPENWEATHER_API_KEY=your_key_here
```

## 🔧 新增自訂工具

1. 在 `backend/tools/` 建立新工具檔案：

```python
from tools.base import BaseTool

class MyTool(BaseTool):
    @property
    def name(self) -> str:
        return "mytool"
    
    @property
    def description(self) -> str:
        return "我的自訂工具"
    
    @property
    def usage(self) -> str:
        return "mytool[參數]"
    
    def run(self, params: str) -> dict:
        # 實作工具邏輯
        return {"result": f"處理: {params}"}
```

2. 在 `backend/tools/executor.py` 註冊工具：

```python
from tools.my_tool import MyTool

# 在 _register_default_tools 中加入
default_tools = [
    # ...
    MyTool(),
]
```

## 🧪 測試環境

本專案已在以下環境測試通過：

| 組件 | 版本/配置 |
|------|----------|
| **OS** | macOS |
| **Python** | 3.9+ |
| **Node.js** | 18+ |
| **Ollama Model** | qwen2.5:7b (7.6B, Q4_K_M) |
| **Database** | SQLite (react_agent.db) |

詳細測試結果請參閱 [TEST_RESULTS.md](TEST_RESULTS.md)

## 📚 參考資源

- [ReAct 論文](https://arxiv.org/abs/2210.03629) - Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models"
- [Ollama 文件](https://ollama.ai/docs)
- [FastAPI 文件](https://fastapi.tiangolo.com)

## 📄 授權

MIT License
