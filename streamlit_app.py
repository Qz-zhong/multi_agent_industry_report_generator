"""
Streamlit 可视化交互界面
提供简洁网页界面，支持进度展示、实时渲染、在线预览、复制、下载
"""

import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# 确保加载项目目录下的 .env 文件
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

import streamlit as st
from state import AgentState
from graph import build_report_graph


# 页面配置
st.set_page_config(
    page_title="多智能体行业调研报告生成器",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def validate_env() -> bool:
    """验证环境变量配置"""
    zhipu_key = os.getenv("ZHIPU_API_KEY")
    if not zhipu_key:
        return False
    search_backend = os.getenv("SEARCH_BACKEND", "duckduckgo").lower()
    if search_backend == "tavily":
        tavily_key = os.getenv("TAVILY_API_KEY")
        if not tavily_key or tavily_key == "your_tavily_api_key_here":
            return False
    return True


def main():
    # 标题区域
    st.title("📊 多智能体协作行业调研报告生成器")
    st.markdown(
        "基于 **LangGraph** 构建的多智能体协作系统，集成实时搜索，"
        "全自动生成结构化行业调研报告。"
    )

    st.divider()

    # 环境检查
    if not validate_env():
        st.error("⚠️ 环境变量未正确配置！")
        st.markdown("""
        请检查 `multi_agent_report/.env` 文件中的以下配置：
        - `ZHIPU_API_KEY`：智谱 AI 密钥（必须）
        - `TAVILY_API_KEY`：Tavily 搜索密钥（仅当 SEARCH_BACKEND=tavily 时必须，默认使用 DuckDuckGo 免费搜索）
        """)
        st.stop()

    # 侧边栏 - 配置信息
    with st.sidebar:
        st.header("⚙️ 系统配置")
        st.markdown(f"- **模型**: {os.getenv('MODEL_NAME', 'glm-4')}")
        st.markdown(f"- **温度**: {os.getenv('TEMPERATURE', '0.3')}")
        st.divider()
        st.markdown("### 工作流程")
        st.markdown("""
        1. 🔍 研究员 - 全网搜索
        2. 📈 分析师 - 数据提炼
        3. ✍️ 撰写员 - 报告撰写
        4. ✅ 审阅员 - 纠错优化
        """)

    # 输入区域
    col1, col2 = st.columns([4, 1])
    with col1:
        topic = st.text_input(
            "请输入行业研究主题",
            placeholder="例如：2024年中国新能源汽车行业发展趋势",
            label_visibility="collapsed",
        )
    with col2:
        generate_btn = st.button("🚀 生成报告", type="primary", use_container_width=True)

    if generate_btn and topic.strip():
        # 状态容器
        status_container = st.container()
        progress_bar = st.progress(0, text="准备中...")

        # 初始化状态
        initial_state: AgentState = {
            "topic": topic.strip(),
            "search_results": [],
            "analysis": "",
            "draft": "",
            "final_report": "",
            "errors": [],
            "current_step": "初始化",
        }

        # 为每个步骤手动调用，以便显示进度
        steps = ["researcher", "analyst", "writer", "reviewer"]
        step_labels = {
            "researcher": "🔍 研究员工作中 - 全网搜索相关信息...",
            "analyst": "📈 分析师工作中 - 提炼核心数据与趋势...",
            "writer": "✍️ 撰写员工作中 - 生成结构化报告...",
            "reviewer": "✅ 审阅员工作中 - 校验并优化报告...",
        }

        try:
            graph = build_report_graph()

            # 手动逐步执行以展示进度
            current_state = dict(initial_state)

            from agents import researcher_node, analyst_node, writer_node, reviewer_node
            node_funcs = {
                "researcher": researcher_node,
                "analyst": analyst_node,
                "writer": writer_node,
                "reviewer": reviewer_node,
            }

            for i, step in enumerate(steps):
                progress_bar.progress(
                    (i) / len(steps),
                    text=step_labels[step],
                )
                with status_container:
                    with st.status(step_labels[step], expanded=True) as status:
                        st.write(f"当前步骤: {step}")
                        try:
                            update = node_funcs[step](current_state)
                            current_state.update(update)
                            st.write(f"✓ {step} 完成")
                            status.update(label=f"✓ {step_labels[step]}", state="complete")
                        except Exception as e:
                            st.error(f"步骤 {step} 执行失败: {str(e)}")
                            status.update(label=f"✗ {step_labels[step]}", state="error")

            progress_bar.progress(1.0, text="报告生成完毕！")

            final_report = current_state.get("final_report", "")

            if final_report:
                st.divider()
                st.subheader("📄 生成的行业调研报告")

                # 报告展示区域
                with st.container(border=True):
                    st.markdown(final_report)

                st.divider()

                # 操作按钮
                col_a, col_b = st.columns(2)
                with col_a:
                    st.download_button(
                        label="⬇️ 下载 Markdown 报告",
                        data=final_report,
                        file_name=f"{topic.strip()}_行业调研报告.md",
                        mime="text/markdown",
                        use_container_width=True,
                    )
                with col_b:
                    # 保存文件供下载
                    report_path = os.path.join(os.path.dirname(__file__), "report.md")
                    with open(report_path, "w", encoding="utf-8") as f:
                        f.write(final_report)
                    st.success(f"报告已自动保存至 `{report_path}`")

                # 错误提示
                if current_state.get("errors"):
                    with st.expander("⚠️ 执行警告"):
                        for err in current_state["errors"]:
                            st.warning(err)
            else:
                st.error("报告生成失败，请检查日志信息。")

        except Exception as e:
            st.error(f"工作流执行失败: {str(e)}")

    elif generate_btn and not topic.strip():
        st.warning("请输入行业研究主题")


if __name__ == "__main__":
    main()