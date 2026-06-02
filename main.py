"""
项目入口模块 - 命令行快速生成报告
加载环境变量，一键执行全流程，保存为 report.md
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

# 确保加载项目目录下的 .env 文件
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

from state import AgentState
from graph import build_report_graph


def validate_env() -> bool:
    """验证必要的环境变量是否已配置"""
    missing = []
    zhipu_key = os.getenv("ZHIPU_API_KEY")
    search_backend = os.getenv("SEARCH_BACKEND", "duckduckgo").lower()

    if not zhipu_key:
        missing.append("ZHIPU_API_KEY")

    if search_backend == "tavily":
        tavily_key = os.getenv("TAVILY_API_KEY")
        if not tavily_key or tavily_key == "your_tavily_api_key_here":
            missing.append("TAVILY_API_KEY（当前搜索后端为 tavily）")

    if missing:
        print(f"[错误] 以下环境变量未配置: {', '.join(missing)}")
        print("请检查 multi_agent_report/.env 文件")
        return False
    return True


def run_report_generation(topic: str) -> dict:
    """执行完整的报告生成流程

    Args:
        topic: 行业研究主题

    Returns:
        包含 final_report 和状态信息的字典
    """
    if not validate_env():
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"  多智能体行业调研报告生成器")
    print(f"  主题: {topic}")
    print(f"  时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # 初始化状态
    initial_state: AgentState = {
        "topic": topic,
        "search_results": [],
        "analysis": "",
        "draft": "",
        "final_report": "",
        "errors": [],
        "current_step": "初始化",
    }

    # 构建并编译工作流图
    graph = build_report_graph()

    # 执行工作流
    print("[开始] 启动多智能体协作工作流...\n")

    try:
        final_state = graph.invoke(initial_state)

        # 保存报告到本地文件
        report_path = os.path.join(os.path.dirname(__file__), "report.md")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(final_state["final_report"])

        print(f"\n{'='*60}")
        print(f"  [完成] 报告已生成并保存至: {report_path}")
        print(f"{'='*60}")

        # 输出执行摘要
        if final_state.get("errors"):
            print(f"\n[警告] 执行过程中出现 {len(final_state['errors'])} 个错误:")
            for err in final_state["errors"]:
                print(f"  - {err}")

        return final_state

    except Exception as e:
        print(f"\n[严重错误] 工作流执行失败: {str(e)}")
        sys.exit(1)


def main():
    """命令行入口"""
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        print("=" * 60)
        print("  多智能体协作行业调研报告生成器")
        print("=" * 60)
        topic = input("\n请输入行业研究主题: ").strip()

    if not topic:
        print("[错误] 主题不能为空")
        sys.exit(1)

    run_report_generation(topic)


if __name__ == "__main__":
    main()