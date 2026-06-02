"""
全局状态管理模块
定义 LangGraph 工作流中的共享状态结构体
"""

from typing import TypedDict, List, Optional


class AgentState(TypedDict):
    """多智能体协作工作流的全局状态结构体

    Attributes:
        topic: 用户输入的行业研究主题
        search_results: 研究员全网搜索的原始结果列表
        analysis: 分析师提炼后的核心数据与分析内容
        draft: 撰写员生成的报告初稿
        final_report: 审阅员优化后的终版报告
        errors: 工作流执行过程中的错误记录
        current_step: 当前执行步骤标识
    """
    topic: str
    search_results: List[dict]
    analysis: str
    draft: str
    final_report: str
    errors: List[str]
    current_step: str