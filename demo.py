from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# ========== 1. 定义状态（对应你手写 harness 的 history + memory）==========
class AgentState(TypedDict):
    messages: list          # 对话历史
    tool_calls: list        # 工具调用记录
    human_approved: bool    # human-in-the-loop 标记

# ========== 2. 定义节点（对应你手写 harness 的"发请求"和"执行工具"）==========
def agent_node(state: AgentState):
    """Agent 节点：决定下一步做什么"""
    last_msg = state["messages"][-1] if state["messages"] else "开始"
    print(f"\n[Agent] 收到: {last_msg}")
    
    # 模拟 Agent 决定调用工具
    return {
        "messages": state["messages"] + ["Agent: 我决定调用工具"],
        "tool_calls": state["tool_calls"] + ["tool: read_file"]
    }

def tool_node(state: AgentState):
    """工具节点：执行工具"""
    print(f"[Tool] 执行: {state['tool_calls'][-1]}")
    return {
        "messages": state["messages"] + ["Tool: 文件内容已读取"],
        "tool_calls": state["tool_calls"]
    }

def human_check_node(state: AgentState):
    """人工审核节点（对应 Claude SDK 的 permission_mode='ask'）"""
    print("[Human] 工具执行前需要审批...")
    approval = input("批准这次工具调用吗？(y/n): ").strip().lower() == 'y'
    return {"human_approved": approval}

# ========== 3. 条件边（对应你手写 harness 的 if/else 路由）==========
def route_after_human(state: AgentState):
    if state["human_approved"]:
        return "tool"
    return "end"

# ========== 4. 组装图（对应你手写 harness 的 while 循环结构）==========
builder = StateGraph(AgentState)

# 注册节点（对应"工具登记"）
builder.add_node("agent", agent_node)
builder.add_node("tool", tool_node)
builder.add_node("human_check", human_check_node)

# 注册边（对应循环逻辑）
builder.add_edge(START, "agent")
builder.add_edge("agent", "human_check")          # Agent 决定后先过人工
builder.add_conditional_edges("human_check", route_after_human, {
    "tool": "tool",
    "end": END
})
builder.add_edge("tool", "agent")                  # 工具执行完回到 Agent

# 编译
graph = builder.compile()

# ========== 5. 运行（对应你 harness 的 while True）==========
if __name__ == "__main__":
    print("=" * 40)
    print("LangGraph Agent Harness Demo")
    print("=" * 40)
    
    result = graph.invoke({
        "messages": ["用户: 请帮我读取文件"],
        "tool_calls": [],
        "human_approved": False
    })
    
    print("\n" + "=" * 40)
    print("最终结果:", result)
    print("=" * 40)