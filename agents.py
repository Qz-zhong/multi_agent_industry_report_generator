"""
智能体节点模块
定义四大智能体节点：研究员、分析师、撰写员、审阅员
每个节点是一个独立函数，接收状态并返回状态更新
"""

import os
import re
from dotenv import load_dotenv
from zhipuai import ZhipuAI
from state import AgentState
from tools import batch_search

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

_zhipuai_client = None


def _get_client() -> ZhipuAI:
    """获取智谱 AI 客户端单例"""
    global _zhipuai_client
    if _zhipuai_client is None:
        api_key = os.getenv("ZHIPU_API_KEY")
        if not api_key:
            raise ValueError("ZHIPU_API_KEY 未配置，请在 .env 文件中设置")
        _zhipuai_client = ZhipuAI(api_key=api_key)
    return _zhipuai_client


def _invoke_llm(prompt: str, temperature: float = 0.3) -> str:
    """调用智谱 AI 大模型

    Args:
        prompt: 输入提示词
        temperature: 温度参数

    Returns:
        模型生成的文本内容
    """
    client = _get_client()
    model_name = os.getenv("MODEL_NAME", "glm-4-plus")

    response = client.chat.completions.create(
        model=model_name,
        messages=[{"role": "user", "content": prompt}],
        temperature=temperature,
    )

    return response.choices[0].message.content


def researcher_node(state: AgentState) -> dict:
    """研究员节点：生成多角度搜索关键词并执行全网搜索

    工作流程：
    1. 基于用户话题，使用 LLM 生成 3 个不同角度的搜索关键词
    2. 批量调用 Tavily 搜索，URL 去重，最多保留 15 条结果
    """
    topic = state["topic"]

    prompt = f"""你是一名专业行业研究员。请基于以下行业主题，生成3个不同角度的全网搜索关键词，
以获取最全面、最有价值的行业信息。

行业主题：{topic}

要求：
1. 关键词应涵盖市场规模、竞争格局、技术趋势、政策环境等不同维度
2. 每个关键词应具体、可执行
3. 仅返回 3 个搜索关键词，每行一个，不要编号，不要其他内容"""

    try:
        response_text = _invoke_llm(prompt, temperature=0.3)
    except Exception as e:
        return {
            "search_results": [],
            "current_step": "研究员-执行失败",
            "errors": state.get("errors", []) + [f"研究员调用失败: {str(e)}"],
        }

    queries_text = response_text.strip()
    queries = [q.strip() for q in queries_text.split("\n") if q.strip()]
    queries = [re.sub(r'^[\d]+[.、)\s]+', '', q).strip() for q in queries]
    queries = queries[:3]

    if not queries:
        queries = [f"{topic} 行业分析", f"{topic} 市场趋势", f"{topic} 竞争格局"]

    try:
        search_results = batch_search(queries, max_results_per_query=5)
    except Exception as e:
        search_results = []
        errors = state.get("errors", []) + [f"搜索失败: {str(e)}"]

    return {
        "search_results": search_results,
        "current_step": "研究员-搜索完成",
        "errors": state.get("errors", []),
    }


def analyst_node(state: AgentState) -> dict:
    """分析师节点：从搜索结果中提炼核心数据、行业趋势与风险挑战

    输出 Markdown 格式的结构化分析内容
    """
    topic = state["topic"]
    search_results = state.get("search_results", [])

    if not search_results:
        return {
            "analysis": f"## 分析结果\n\n未能获取到关于「{topic}」的有效搜索数据，请检查搜索工具配置。",
            "current_step": "分析师-分析完成（无数据）",
            "errors": state.get("errors", []) + ["搜索数据为空，分析无法正常进行"],
        }

    search_context = ""
    for i, item in enumerate(search_results, 1):
        search_context += f"\n### 搜索结果 {i}\n"
        search_context += f"**标题**: {item.get('title', 'N/A')}\n"
        search_context += f"**来源**: {item.get('url', 'N/A')}\n"
        search_context += f"**内容**: {item.get('content', 'N/A')}\n"

    prompt = f"""你是一名资深行业分析师。请基于以下全网搜索结果，对行业主题「{topic}」进行深入分析。

{search_context}

请输出 Markdown 格式的分析内容，包含以下模块：

## 核心市场数据
- 市场规模、增长率等关键数据
- 主要玩家及市场份额

## 行业发展趋势
- 技术发展方向
- 商业模式创新
- 政策环境变化

## 风险与挑战
- 市场竞争风险
- 技术瓶颈
- 政策不确定性

## 关键洞察
- 综合分析与核心结论

注意：仅基于提供的搜索结果进行分析，不要编造数据，如某项信息缺失请标注"数据待补充"。"""

    try:
        analysis = _invoke_llm(prompt, temperature=0.3)
    except Exception as e:
        return {
            "analysis": "",
            "current_step": "分析师-执行失败",
            "errors": state.get("errors", []) + [f"分析师调用失败: {str(e)}"],
        }

    return {
        "analysis": analysis.strip(),
        "current_step": "分析师-分析完成",
        "errors": state.get("errors", []),
    }


def writer_node(state: AgentState) -> dict:
    """撰写员节点：根据分析内容生成结构化的行业调研报告

    输出完整的标准化报告（Markdown格式）
    """
    from datetime import datetime

    topic = state["topic"]
    analysis = state.get("analysis", "")
    today = datetime.now().strftime("%Y年%m月%d日")

    prompt = f"""你是一名专业行业报告撰写员。请基于以下分析内容，撰写一份完整的行业调研报告。

行业主题：{topic}

分析内容：
{analysis}

请生成 Markdown 格式的标准化行业调研报告，结构如下：

# {topic} - 行业调研报告

> **生成日期**: {today}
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

注意：
- 保持专业、客观的语气
- 数据来源可靠，不编造不存在的引用
- 结构清晰，层次分明
- 总体字数控制在1500-3000字之间"""

    try:
        draft = _invoke_llm(prompt, temperature=0.3)
    except Exception as e:
        return {
            "draft": "",
            "current_step": "撰写员-执行失败",
            "errors": state.get("errors", []) + [f"撰写员调用失败: {str(e)}"],
        }

    return {
        "draft": draft.strip(),
        "current_step": "撰写员-初稿完成",
        "errors": state.get("errors", []),
    }


def reviewer_node(state: AgentState) -> dict:
    """审阅员节点：校验报告逻辑错误、格式问题，输出优化后的终版报告"""
    draft = state.get("draft", "")

    if not draft:
        return {
            "final_report": "",
            "current_step": "审阅员-审阅失败（无初稿）",
            "errors": state.get("errors", []) + ["报告初稿为空，审阅无法进行"],
        }

    prompt = f"""你是一名资深行业报告审阅专家。请对以下行业调研报告初稿进行严格审阅和优化。

报告初稿：
{draft}

请执行以下审阅任务：
1. **逻辑检查**：检查报告各部分逻辑是否连贯，数据是否前后一致
2. **格式规范**：检查 Markdown 格式是否正确、标题层次是否清晰
3. **内容完善**：补充必要的信息过渡，修正表达不准确的语句
4. **数据校验**：确保没有明显的错误数据或矛盾表述

请直接输出优化后的完整报告（保持原有 Markdown 格式结构），不要输出修改说明。"""

    try:
        final_report = _invoke_llm(prompt, temperature=0.2)
    except Exception as e:
        return {
            "final_report": draft,
            "current_step": "审阅员-审阅失败（使用初稿）",
            "errors": state.get("errors", []) + [f"审阅员调用失败: {str(e)}，已使用初稿作为终稿"],
        }

    return {
        "final_report": final_report.strip(),
        "current_step": "审阅员-终版完成",
        "errors": state.get("errors", []),
    }