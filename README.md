# Multi-Agent Reporter

基于 **LangGraph** 的多智能体协作行业调研报告生成器。

输入行业主题，自动完成全网信息检索、数据分析、报告撰写与审阅，输出一份结构化的 Markdown 行业调研报告。

---

## 核心特性

- **多智能体协作**：研究员 → 分析师 → 撰写员 → 审阅员，流水线作业
- **LangGraph 工作流**：线性可追溯、高可控，支持单节点调试
- **全网实时搜索**：集成必应/DuckDuckGo/Tavily 搜索，数据时效有保障
- **双模式交互**：命令行快速生成 + Streamlit 可视化界面
- **国产大模型支持**：基于智谱 AI（GLM），兼容 OpenAI 接口规范
- **Markdown 导出**：生成的报告自动保存为 `.md` 文件

---

## 项目结构

```
multi_agent_report/
├── agents.py           # 四大智能体节点逻辑
├── graph.py            # LangGraph 状态图与工作流
├── tools.py            # 搜索工具封装
├── state.py            # 全局状态结构体定义
├── main.py             # 命令行入口
├── streamlit_app.py    # Streamlit 可视化界面
├── .env                # 环境变量配置（API Key 等）
└── requirements.txt    # Python 依赖列表
```

---

## 环境准备

### 1. 安装依赖

```bash
cd multi_agent_report
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env` 文件并填入你的 API Key：

```bash
cp .env .env.local
```

编辑 `.env`：

```env
# 智谱 AI 大模型密钥（必须）
ZHIPU_API_KEY=your_zhipu_api_key_here

# 智谱 API 地址（默认）
ZHIPU_API_BASE=https://open.bigmodel.cn/api/paas/v4/

# 模型名称（glm-4-plus / glm-4 等）
MODEL_NAME=glm-4-plus

# 温度参数
TEMPERATURE=0.3

# 搜索后端：bing（默认）/ duckduckgo / tavily
SEARCH_BACKEND=bing

# Tavily API Key（仅在使用 tavily 搜索后端时需要）
TAVILY_API_KEY=your_tavily_api_key_here
```

> **关于 API Key 获取**
> - 智谱 AI Key：[bigmodel.cn](https://bigmodel.cn/usercenter/proj-mgmt/apikeys) 注册后创建
> - Tavily Key：[app.tavily.com](https://app.tavily.com) 注册后获取（付费）

---

## 快速开始

### 命令行模式

```bash
python main.py "2024年中国新能源汽车行业发展趋势"
```

或在交互模式中输入主题：

```bash
python main.py
```

### Streamlit 可视化界面

```bash
streamlit run streamlit_app.py
```

浏览器自动打开 `http://localhost:8501`，输入主题即可生成报告。

---

## 工作流程

```
用户输入主题
    │
    ▼
┌─────────┐  生成搜索关键词  ┌─────────┐  提炼数据趋势  ┌─────────┐  生成报告初稿  ┌─────────┐  校验优化  ┌─────────┐
│ 研究员  │ ──────────────→ │ 分析师  │ ───────────→  │ 撰写员  │ ───────────→  │ 审阅员  │ ───────→  │  结束   │
└─────────┘                 └─────────┘                └─────────┘               └─────────┘
     │                           │                          │                       │
  全网搜索                    核心数据/趋势              标准化结构报告          终版报告+纠错
                           /风险/挑战
```

| 智能体 | 职责 |
|--------|------|
| **研究员** | 生成多角度搜索关键词，调用搜索工具获取全网信息 |
| **分析师** | 从搜索结果中提炼核心数据、市场趋势、风险挑战 |
| **撰写员** | 基于分析生成标准化 Markdown 报告 |
| **审阅员** | 校验逻辑漏洞、格式错误，输出终版报告 |

---

## 搜索后端说明

| 后端 | 配置要求 | 国内可用 | 费用 |
|------|----------|----------|------|
| **bing**（默认） | 无需 Key | ✅ | 免费 |
| duckduckgo | 无需 Key | ⚠️ 可能超时 | 免费 |
| tavily | 需要 API Key | ✅ | 付费（有一定免费额度） |

---

## 输出示例

生成的 `report.md` 结构如下：

```markdown
# 2024年中国新能源汽车行业发展趋势 - 行业调研报告

> **生成日期**: 2026年05月26日
> **报告类型**: AI 智能体自动生成

---

## 一、报告摘要
（200字以内，概述报告核心发现）

## 二、核心数据
（市场关键数据、规模、增长率等）

## 三、主要趋势
（行业发展的核心趋势，至少3条）

## 四、风险挑战
（行业面临的风险与挑战）

## 五、总结与展望
（总结 + 未来展望）

---
*本报告由多智能体协作系统自动生成，数据来源为全网实时搜索。*
```

---

## 上传至 GitHub

```bash
# 1. 进入项目目录
cd multi_agent_report

# 2. 初始化 Git 仓库
git init

# 3. 创建 .gitignore（不提交 .env 和 report.md）
echo ".env" >> .gitignore
echo "report.md" >> .gitignore

# 4. 添加所有文件
git add .

# 5. 提交
git commit -m "Initial commit: Multi-Agent Reporter v1.0"

# 6. 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/your-username/multi-agent-reporter.git

# 7. 推送
git branch -M main
git push -u origin main
```

> ⚠️ **安全提醒**：`.env` 文件包含你的 API Key，请勿提交至 GitHub！项目已配置 `.gitignore`。

---

## 技术栈

- **工作流框架**：LangGraph
- **大模型**：智谱 AI（GLM）
- **搜索工具**：Bing / DuckDuckGo / Tavily
- **Web 界面**：Streamlit
- **开发语言**：Python 3.9+

---

## License

MIT License
