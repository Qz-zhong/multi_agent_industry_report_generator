"""
LangGraph 工作流调度模块
构建线性可追溯、高可控的多智能体协作工作流

流程：研究员 → 分析师 → 撰写员 → 审阅员 → 结束
"""

from langgraph.graph import StateGraph, END
from state import AgentState
from agents import researcher_node, analyst_node, writer_node, reviewer_node


def build_report_graph() -> StateGraph:
    """构建行业调研报告生成的 LangGraph 工作流

    固定线性流程：
    researcher → analyst → writer → reviewer → END

    预留条件分支扩展接口（可根据 errors 字段实现条件路由）
    """
    # 创建状态图
    workflow = StateGraph(AgentState)

    # 添加节点
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)

    # 设置入口节点
    workflow.set_entry_point("researcher")

    # 定义线性边：researcher → analyst → writer → reviewer → END
    workflow.add_edge("researcher", "analyst")
    workflow.add_edge("analyst", "writer")
    workflow.add_edge("writer", "reviewer")
    workflow.add_edge("reviewer", END)

    # 编译图
    return workflow.compile()


# 预留：条件分支函数示例（后续可扩展）
# def should_continue(state: AgentState) -> str:
#     """根据 errors 字段判断是否需要重新执行某步骤"""
#     if len(state.get("errors", [])) > 3:
#         return END
#     return "analyst"