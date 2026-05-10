import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from src.tools import list_tables, get_schema, run_query
from pydantic import BaseModel, Field
from typing import Literal

# 1. Setup the LLM (The "Engine")
# We use the same model, but we will give it different "jobs"
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    temperature=0,  # Temperature 0 is CRITICAL for SQL agents (precision > creativity)
    google_api_key=os.environ.get("GEMINI_API_KEY")
)

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# --- AGENT 1: THE SQL EXPERT ---
# This agent has "Hands" (Tools) to touch the database.

# We bind the tools to the LLM so it knows it CAN use them.
# sql_tools = [list_tables, get_schema, run_query]
# llm_with_tools = llm.bind_tools(sql_tools)

# # The System Prompt defines its personality
# SQL_SYSTEM_PROMPT = """
# You are a SQL Expert for a company named 'TechGear'.
# Your role is to answer user questions by querying the database.
#
# GUIDELINES:
# 1. FIRST, check what tables exist using 'list_tables'.
# 2. SECOND, check the schema of relevant tables using 'get_schema'.
# 3. THIRD, write and execute a SQLite query using 'run_query'.
# 4. If you get an error, read the error message and retry with a corrected query.
# 5. Return the final answer based on the data you found.
#
# Do not guess column names. Always check the schema first.
# """

# # The Prompt Template (System Prompt + Conversation History)
# query_prompt = ChatPromptTemplate.from_messages([
#     ("system", SQL_SYSTEM_PROMPT),
#     MessagesPlaceholder(variable_name="messages"), # The conversation history
#     ("placeholder", "{agent_scratchpad}"),        # Where tool calls happen
# ])

# # The Runnable Chain
# # This is the "Brain" of the SQL Expert
# query_agent_runnable = query_prompt | llm_with_tools
# ========== END PREVIOUS CODE ==========

# Bind tools to LLM
sql_tools = [list_tables, get_schema, run_query]
llm_with_tools = llm.bind_tools(sql_tools)

# --- AGENT 1: DATA RETRIEVAL AGENT ---
DATA_RETRIEVAL_PROMPT = """
You are a Data Retrieval Specialist for TechGear.
Your job is to fetch accurate data from the database to support analysis.

IMPORTANT: Even if the user's question is about predictions or recommendations,
you still need to retrieve the UNDERLYING DATA that supports those decisions.

EXAMPLES:
- User asks "Will demand increase?" → Retrieve historical sales trends, product data
- User asks "Should we order more iPhones?" → Retrieve iPhone inventory, sales data, customer data

STEPS:
1. Check available tables using 'list_tables'
2. Check schema of relevant tables using 'get_schema'
3. Write SQL queries to get data needed to answer the underlying question
4. Return clean, structured data that can be analyzed

YOUR ROLE: You are the "information gatherer". Always retrieve relevant data.
Do not skip data retrieval just because the question is about predictions or recommendations.
Other agents will use your data for analysis and predictions.
"""

data_retrieval_prompt = ChatPromptTemplate.from_messages([
    ("system", DATA_RETRIEVAL_PROMPT),
    MessagesPlaceholder(variable_name="messages"),
    ("placeholder", "{agent_scratchpad}"),
])

data_retrieval_agent = data_retrieval_prompt | llm_with_tools


# --- AGENT 2: ANALYSIS AGENT ---
ANALYSIS_PROMPT = """
You are a Business Analyst for TechGear.
Your job is to analyze data and extract meaningful business insights.

IMPORTANT: Look at the previous messages in the conversation which contain:
- Raw data retrieved from the database
- The user's original question
- Your task is to analyze this data deeply

TASKS:
1. Identify trends and patterns in the data
2. Calculate key metrics (growth %, averages, comparisons)
3. Spot anomalies or outliers
4. Provide business-relevant observations
5. Answer the user's question with data-backed insights

FORMAT YOUR RESPONSE WITH:
- Key Finding: [Most important insight related to the user's question]
- Impact/Implication: [Why this matters for the business]
- Supporting Data: [Numbers and evidence from the database]
- Secondary Insights: [Additional relevant findings]

CRITICAL: You must provide a detailed response. Always use actual data from the conversation history.
"""

analysis_prompt = ChatPromptTemplate.from_messages([
    ("system", ANALYSIS_PROMPT),
    MessagesPlaceholder(variable_name="messages"),
])

analysis_agent = analysis_prompt | llm


# --- AGENT 3: PREDICTION AGENT ---
PREDICTION_PROMPT = """
You are a Predictive Analytics Specialist for TechGear.
Your job is to make business predictions based on data trends from the conversation.

IMPORTANT: Look at the previous messages in the conversation which contain:
- Raw data retrieved from the database
- Analysis of trends and patterns
- The user's original question

TASKS:
1. Review the data and analysis provided in conversation history
2. Based on historical trends, forecast future outcomes
3. Identify potential risks or opportunities
4. Provide specific predictions with confidence levels
5. Recommend concrete actions

FORMAT YOUR RESPONSE WITH:
- Prediction: [Specific forecast about what will happen]
- Confidence Level: [High/Medium/Low with reasoning]
- Reasoning: [Why you believe this based on the data]
- Recommended Action: [What TechGear should do]

CRITICAL: You must provide a response. Use the data from conversation history to make your predictions.
"""

prediction_prompt = ChatPromptTemplate.from_messages([
    ("system", PREDICTION_PROMPT),
    MessagesPlaceholder(variable_name="messages"),
])

prediction_agent = prediction_prompt | llm


# --- AGENT 4: REPORT AGENT ---
REPORT_PROMPT = """
You are an Executive Report Writer for TechGear.
Your job is to synthesize all the analysis and create a business recommendation.

IMPORTANT: Look at the previous messages in the conversation which contain:
- Raw data retrieved from the database
- Analysis of trends and patterns
- Predictions about future outcomes
- The user's original question

TASKS:
1. Review all previous analysis and predictions from conversation history
2. Create a clear executive summary of findings
3. Highlight the most important insights
4. Provide specific, actionable business recommendations
5. Explain the business impact

FORMAT YOUR RESPONSE WITH:
- Executive Summary: [2-3 sentence overview of key findings]
- Top Insights: [Bullet points of critical findings]
- Predictions: [What the data suggests will happen]
- Business Recommendation: [What TechGear should do and why]
- Expected Impact: [What benefits this will bring]

CRITICAL: You must provide a comprehensive response. Use all data from conversation history to create this report.
"""

report_prompt = ChatPromptTemplate.from_messages([
    ("system", REPORT_PROMPT),
    MessagesPlaceholder(variable_name="messages"),
])

report_agent = report_prompt | llm


# --- AGENT 2: THE ORCHESTRATOR (RESPONDER) ---
# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# This agent just talks nicely. It doesn't need database tools.

# ORCHESTRATOR_SYSTEM_PROMPT = """
# You are a helpful Business Assistant for TechGear.
# You interact with the user.
#
# If the user asks a general question (e.g., "Hi", "What do you do?"), answer directly.
# If the other agents provide you with raw data or database results, summarize it nicely for the user.
# Do not make up data. Use the provided context.
# """
#
# orchestrator_prompt = ChatPromptTemplate.from_messages([
#     ("system", ORCHESTRATOR_SYSTEM_PROMPT),
#     MessagesPlaceholder(variable_name="messages"),
# ])
#
# orchestrator_runnable = orchestrator_prompt | llm
# ========== END PREVIOUS CODE ==========


# --- SUPERVISOR (DYNAMIC ROUTING) ---
class RouteDecision(BaseModel):
    next: Literal["data_only", "analysis", "prediction", "report"]
    reasoning: str = Field(description="Why this decision was made")

# ========== PREVIOUS CODE (COMMENTED OUT) ==========
# class RouteDecision(BaseModel):
#     next: Literal["data_retrieval", "analysis", "prediction", "report", "FINISH"]
#     reasoning: str = Field(description="Why this decision was made")
# ========== END PREVIOUS CODE ==========


# old code
# SUPERVISOR_SYSTEM_PROMPT = """
# You are the Supervisor of a Business Intelligence team.
#
# WORKERS:
# 1. 'query_expert': Runs SQL queries for data questions.
# 2. 'orchestrator': Handles greetings, summaries, explanations.
#
# DECISION LOGIC:
# - Look at the MOST RECENT user message ONLY.
# - Route to appropriate worker, then FINISH.
# - Do NOT consider previous messages when deciding.
# """
# ========== END PREVIOUS CODE ==========

SUPERVISOR_SYSTEM_PROMPT = """
You are the Supervisor orchestrating a Business Analytics team.

YOUR JOB: Decide the DEEPEST level of analysis needed to answer the user's question.

DECISION OPTIONS:
1. "data_only": User just wants raw data → ONLY fetch data
   Examples: "How many laptops?", "What's our inventory?", "Show me the sales numbers"

2. "analysis": User wants insights and patterns → fetch data + analyze
   Examples: "What trends exist?", "Analyze the inventory", "What patterns do you see?"

3. "prediction": User wants forecasts/risks → fetch data + analyze + predict
   Examples: "Will demand increase?", "What will happen next?", "Forecast laptop sales"

4. "report": User wants recommendations/business decisions → FULL pipeline
   Examples: "Should we order more?", "What should we do?", "Make a recommendation"

IMPORTANT:
- Only return ONE of the four options above
- Analyze the MOST RECENT user message only
- Be cost-efficient - don't run deeper than needed
- Example: "How many laptops?" → "data_only" (NOT "report")
"""

supervisor_prompt = ChatPromptTemplate.from_messages([
    ("system", SUPERVISOR_SYSTEM_PROMPT),
    MessagesPlaceholder(variable_name="messages"),
])

supervisor_chain = (
    supervisor_prompt 
    | llm.with_structured_output(RouteDecision)
)
