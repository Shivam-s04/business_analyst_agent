import json
from typing import Annotated, Literal
from typing_extensions import TypedDict
import operator

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, trim_messages

# Import our agents
from .agents import (
    data_retrieval_agent, analysis_agent, prediction_agent, 
    report_agent, supervisor_chain, sql_tools
)

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# from .agents import query_agent_runnable, orchestrator_runnable, supervisor_chain, sql_tools
# ========== END PREVIOUS CODE ==========

# 1. STATE
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    next: str

# 2. NODES

def supervisor_node(state: AgentState):
    """
    The Supervisor - Makes intelligent routing decisions based on user intent and conversation history.
    """
    decision = supervisor_chain.invoke({"messages": state["messages"]})
    # Include reasoning in messages for debugging/transparency
    print(f"  🧠 Supervisor Reasoning: {decision.reasoning}")
    return {"next": decision.next}

def data_retrieval_node(state: AgentState):
    """
    The Data Retrieval Agent - Fetches raw data from database.
    """
    result = data_retrieval_agent.invoke({"messages": state["messages"]})
    return {"messages": [result]}

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# def clean_messages_for_analysis(messages):
#     """
#     Use LangChain's trim_messages to intelligently manage context.
#     Keeps important messages while removing redundant tool interactions.
#     """
#     trimmed = trim_messages(
#         messages,
#         max_tokens=4000,  # Increased to keep data + analysis context
#         strategy="last",  # Keep recent messages (most relevant)
#         token_counter="approximate",  # Fast approximate counting
#         include_system=True,  # Keep system prompts if any
#         start_on="human",  # Start conversation with human message
#         allow_partial=False,  # Don't truncate individual messages
#     )
#     return trimmed
# ========== END PREVIOUS CODE ==========

def analysis_node(state: AgentState):
    """
    The Analysis Agent - Analyzes data for insights.
    Receives full message history from LangGraph state.
    """
    result = analysis_agent.invoke({"messages": state["messages"]})
    return {"messages": [result]}

def prediction_node(state: AgentState):
    """
    The Prediction Agent - Makes forecasts.
    Receives full message history from LangGraph state.
    """
    result = prediction_agent.invoke({"messages": state["messages"]})
    return {"messages": [result]}

def report_node(state: AgentState):
    """
    The Report Agent - Creates executive summaries.
    Receives full message history from LangGraph state.
    """
    result = report_agent.invoke({"messages": state["messages"]})
    return {"messages": [result]}

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# def data_retrieval_node(state: AgentState):
#     """
#     The Data Retrieval Agent - Fetches raw data from database.
#     """
#     result = data_retrieval_agent.invoke({"messages": state["messages"]})
#     return {"messages": [result]}
#
# def analysis_node(state: AgentState):
#     """
#     The Analysis Agent - Analyzes data for insights and trends.
#     """
#     result = analysis_agent.invoke({"messages": state["messages"]})
#     return {"messages": [result]}
#
# def prediction_node(state: AgentState):
#     """
#     The Prediction Agent - Makes forecasts and identifies risks.
#     """
#     result = prediction_agent.invoke({"messages": state["messages"]})
#     return {"messages": [result]}
#
# def report_node(state: AgentState):
#     """
#     The Report Agent - Creates executive summaries for business stakeholders.
#     """
#     result = report_agent.invoke({"messages": state["messages"]})
#     return {"messages": [result]}
# ========== END PREVIOUS CODE ==========

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# def query_expert_node(state: AgentState):
#     """
#     The Data Analyst Worker.
#     """
#     result = query_agent_runnable.invoke({"messages": state["messages"]})
#     return {"messages": [result]}
#
# def orchestrator_node(state: AgentState):
#     """
#     The General Chat Worker (formerly the main orchestrator).
#     """
#     result = orchestrator_runnable.invoke({"messages": state["messages"]})
#     return {"messages": [result]}
# ========== END PREVIOUS CODE ==========

# Tool Node (Same as before)
tool_node = ToolNode(sql_tools)


# 3. EDGES & LOGIC

def should_continue_tools(state: AgentState) -> Literal["tools", "analysis"]:
    """
    After Data Retrieval: Does it need to use a tool? OR is it done and ready for analysis?
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    return "analysis"

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# def should_continue_tools(state: AgentState) -> Literal["tools", "supervisor"]:
#     """
#     Inside the Query Expert's loop: 
#     Does it need to use a tool? OR is it done and reporting back to Supervisor?
#     """
#     messages = state["messages"]
#     last_message = messages[-1]
#     
#     if last_message.tool_calls:
#         return "tools"
#     # If no tool call, the expert has an answer. Go back to Supervisor to decide next step.
#     return "supervisor"
# ========== END PREVIOUS CODE ==========

# 4. BUILD THE GRAPH

workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("data_retrieval", data_retrieval_node)
workflow.add_node("analysis", analysis_node)
workflow.add_node("prediction", prediction_node)
workflow.add_node("report", report_node)
workflow.add_node("tools", tool_node)

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# workflow.add_node("query_expert", query_expert_node)
# workflow.add_node("orchestrator", orchestrator_node)
# ========== END PREVIOUS CODE ==========

# 3. Helper function to determine next agent based on depth needed
def get_next_after_agent(state: AgentState, current_agent: str) -> Literal["analysis", "prediction", "report", "END"]:
    """
    Determines which agent should run next based on:
    - current_agent: which agent just finished
    - state["next"]: the depth level supervisor decided
    """
    depth_needed = state["next"]  # "data_only", "analysis", "prediction", or "report"
    
    if current_agent == "data_retrieval":
        if depth_needed == "data_only":
            return "END"
        else:
            return "analysis"
    
    elif current_agent == "analysis":
        if depth_needed in ["data_only", "analysis"]:
            return "END"
        else:
            return "prediction"
    
    elif current_agent == "prediction":
        if depth_needed in ["data_only", "analysis", "prediction"]:
            return "END"
        else:
            return "report"
    
    else:  # current_agent == "report"
        return "END"

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# # 3. Data Retrieval can use tools
# workflow.add_conditional_edges(
#     "data_retrieval",
#     should_continue_tools,
#     {"tools": "tools", "analysis": "analysis"}
# )
#
# # 4. Tools always go back to Data Retrieval (to interpret the data)
# workflow.add_edge("tools", "data_retrieval")
#
# # 5. Pipeline flow (non-branching)
# workflow.add_edge("analysis", "prediction")
# workflow.add_edge("prediction", "report")
# workflow.add_edge("report", END)
# ========== END PREVIOUS CODE ==========

# --- THE FLOW ---

# 1. Start with the Supervisor
workflow.set_entry_point("supervisor")

# 2. Supervisor sends traffic to data_retrieval (all paths start with data)
workflow.add_conditional_edges(
    "supervisor",
    lambda state: "data_retrieval",  # Always start with data retrieval
    {"data_retrieval": "data_retrieval"}
)

# 3. Data Retrieval can use tools or continue based on depth needed
def data_retrieval_next(state: AgentState) -> Literal["tools", "analysis", "END"]:
    messages = state["messages"]
    last_message = messages[-1]
    
    if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
        return "tools"
    else:
        return get_next_after_agent(state, "data_retrieval")

workflow.add_conditional_edges(
    "data_retrieval",
    data_retrieval_next,
    {"tools": "tools", "analysis": "analysis", "END": END}
)

# 4. Tools always go back to Data Retrieval (to interpret the data)
workflow.add_edge("tools", "data_retrieval")

# 5. Conditional edges for Analysis, Prediction, Report based on depth
workflow.add_conditional_edges(
    "analysis",
    lambda state: get_next_after_agent(state, "analysis"),
    {"prediction": "prediction", "END": END}
)

workflow.add_conditional_edges(
    "prediction",
    lambda state: get_next_after_agent(state, "prediction"),
    {"report": "report", "END": END}
)

workflow.add_edge("report", END)

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# # 3. Workers report back!
# # The General Chat worker is DONE - no need to loop back
# workflow.add_edge("orchestrator", END)
#
# # The Query Expert is special: It might loop with Tools first.
# workflow.add_conditional_edges(
#     "query_expert",
#     should_continue_tools,
#     {
#         "tools": "tools",
#         "supervisor": "supervisor" # Once done with tools, report to boss
#     }
# )
#
# # 4. Tools always go back to the Query Expert (to interpret the data)
# workflow.add_edge("tools", "query_expert")
# ========== END PREVIOUS CODE ==========

app = workflow.compile()