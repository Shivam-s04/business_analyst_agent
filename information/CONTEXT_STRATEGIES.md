# Context Management Strategies in Industry Chatbots

## 1. FULL CONTEXT (What we tried - Problematic)
# ✗ Pros: Complete history awareness
# ✗ Cons: Token bloat, model confusion, slower responses
# Used by: Early chatbot systems
# Example: Keeping all 100+ messages in context
chat_history = [Q1, A1, Q2, A2, Q3, A3, ...]  # Everything grows unbounded


## 2. SLIDING WINDOW (Keep last N messages) - MODERATE IMPROVEMENT
# ✓ Pros: Fixed memory size, recent context
# ✗ Cons: Loses long-term patterns, context swapping
# Used by: Simple implementations (what we tried with last 10 messages)
# Real-world: OpenAI's ChatGPT does something similar

if len(chat_history) > MAX_MESSAGES:
    chat_history = chat_history[-MAX_MESSAGES:]  # Keep last N
# Example: Keep messages 91-100 if limit is 10


## 3. SUMMARY-BASED APPROACH (Hierarchical Memory)
# ✓ Pros: Long-term awareness + bounded tokens
# ✓ Cons: Information loss during summarization
# Used by: Enterprise chatbots, Claude, GPT-4
# Real-world: Microsoft's Copilot, Anthropic's Claude

# Structure:
# - Keep last 3-5 messages in DETAIL (recent context)
# - Summarize everything before that into 1-2 summary messages
# Example:
#   [SUMMARY: "User asked about Q1 and Q2, needs iPhone stock planning"]
#   [Q3 DETAIL: "Should we order more iPhones?"]
#   [A3 DETAIL: "Yes, based on trends..."]


## 4. SEMANTIC/RELEVANCE-BASED FILTERING
# ✓ Pros: Keeps only relevant context, highly intelligent
# ✓ Cons: Requires embeddings/vector DB, more compute
# Used by: Advanced RAG systems, enterprise applications
# Real-world: Google's Bard, AWS lex with semantic similarity

# Process:
# 1. Convert current question to embedding
# 2. Score all previous messages by relevance
# 3. Keep only messages above similarity threshold + recent messages
# Example:
#   Current Q: "Should we order more iPhones?"
#   Relevant from history: Q2 about demand (high similarity)
#   Keep: Summary of Q2/A2 + Current Q3
#   Drop: Q1 about top products (low similarity)


## 5. MULTI-TIER MEMORY (Conversation Segmentation)
# ✓ Pros: Distinguishes recent vs historical, flexible
# ✓ Cons: Complex to implement
# Used by: Slack bots, Discord bots, customer service platforms
# Real-world: Meta's BlenderBot, Salesforce Einstein

# Structure:
# - ACTIVE MEMORY (last 2-3 messages): Full detail
# - SHORT-TERM (last 10-15 messages): Compressed
# - LONG-TERM (older): Summaries or key points
# - EPISODIC (user preferences, facts): Separate storage

class ConversationMemory:
    def __init__(self):
        self.active = []      # Last 2-3 messages, full detail
        self.short_term = []  # Last 10 messages, some compression
        self.long_term = []   # Summaries of old conversations
        self.facts = {}       # User preferences, constants


## 6. QUERY-SPECIFIC CONTEXT CONSTRUCTION
# ✓ Pros: Each query gets optimal context
# ✓ Cons: Requires logic to determine relevance
# Used by: Production systems that need precision
# Real-world: Customer support chatbots, domain-specific assistants

# Process:
# 1. Parse current question for keywords/intent
# 2. Retrieve only related conversation segments
# 3. Add most recent messages
# 4. Construct final context

def get_context_for_query(current_question, chat_history, max_tokens=2000):
    # Identify intent/keywords from current question
    intent = extract_intent(current_question)  # "inventory", "forecast", etc.
    
    # Find related messages from history
    related = [msg for msg in chat_history if is_related(msg, intent)]
    
    # Always add last 2-3 messages for conversational flow
    recent = chat_history[-2:]
    
    # Combine: related + recent (remove duplicates)
    context = deduplicate(related + recent)
    
    # Trim to token limit
    return trim_to_tokens(context, max_tokens)


## 7. VECTOR-BASED RETRIEVAL (RAG Pattern - Most Advanced)
# ✓ Pros: Intelligent retrieval, handles long conversations
# ✓ Cons: Requires infrastructure (vector DB), higher latency
# Used by: Large-scale systems, production RAG implementations
# Real-world: Anthropic's Claude with documents, OpenAI's Retrieval plugin

# Process:
# 1. Store all messages as vectors (embeddings) in vector DB
# 2. For new question, get its embedding
# 3. Retrieve K most similar messages from history
# 4. Add to current context

# Example flow:
#   Q3: "Should we order more iPhones?" → Embedding
#   ↓ Search vector DB for similar messages
#   - Found: Q2 "Will demand increase?" (similarity: 0.87)
#   - Found: Q1 "What are top products?" (similarity: 0.45)
#   ↓ Keep high relevance + recent
#   Context: [Q2, A2, Q3] ← Optimal for iPhone question


## 8. STREAMING + INCREMENTAL CONTEXT
# ✓ Pros: Real-time, progressive disclosure
# ✗ Cons: Complex streaming logic
# Used by: Modern web chatbots, live translation
# Real-world: ChatGPT's streaming responses, real-time translation

# Don't wait for full response - start streaming immediately
# Load context progressively
def stream_response(question, chat_history):
    for token in llm.stream(question, context=chat_history):
        yield token  # Send immediately, don't wait for full response


## 9. INTELLIGENT SUMMARIZATION (Let LLM decide)
# ✓ Pros: Best information preservation, semantic awareness
# ✓ Cons: Costs tokens to summarize
# Used by: Advanced systems that prioritize quality
# Real-world: Some enterprise solutions

def smart_summarize_old_messages(messages, keep_recent=3, max_summary_tokens=500):
    """
    Keep recent messages in full detail,
    Ask LLM to summarize older messages intelligently
    """
    recent = messages[-keep_recent:]
    old = messages[:-keep_recent]
    
    if old:
        summary_prompt = f"""
        Summarize this conversation history concisely, preserving key facts, decisions, and context:
        {format_messages(old)}
        """
        summary = llm.invoke(summary_prompt, max_tokens=max_summary_tokens)
        return [{"role": "system", "content": summary}] + recent
    
    return recent


## 10. HYBRID APPROACH (Industry Best Practice)
# ✓ Pros: Best of all worlds
# ✗ Cons: More complex
# Used by: Most production systems
# Real-world: OpenAI's GPT-4, Google's Gemini Advanced, AWS Lex

"""
HYBRID STRATEGY (Most Common in Industry):
1. Keep last 3-5 messages in FULL context (most recent Q&A)
2. Summarize 5-10 messages before that into 1-2 summary bullets
3. For very long conversations (100+ messages):
   - Segment into topics/sessions
   - Keep summaries of each topic
   - Retrieve relevant topic for current question

Flow:
┌─ Recent Messages (Full Detail) ──────────────┐
│  Q3: "Should we order more iPhones?"        │
│  A3: "Yes, based on... [FULL RESPONSE]      │
│  Q2: "Will demand increase?" [FULL]         │
└────────────────────────────────────────────┘
                    ↑
┌─ Middle Messages (Compressed) ───────────────┐
│  [SUMMARY] Q1-Q2 discussion about:          │
│  - Top products: ThinkPad & USB Charger     │
│  - Sales trends: 15% growth                 │
└────────────────────────────────────────────┘
                    ↑
┌─ Old Messages (Only if relevant) ────────────┐
│  [RETRIEVAL] If query mentions earlier      │
│  topics, fetch summaries from vector DB     │
└────────────────────────────────────────────┘
"""

## REAL-WORLD EXAMPLES:

# ChatGPT's Approach (OpenAI):
# - Conversation mode: Keeps all messages in a session (you pay for tokens)
# - Each new session: Fresh start (prevents confusion)
# - API: Developers manage context manually

# Claude's Approach (Anthropic):
# - Supports 100K tokens context window (15x ChatGPT)
# - No explicit summarization needed
# - Handles long documents naturally

# Google Gemini:
# - 1M token context window
# - Can process entire books/codebases
# - Semantic understanding reduces confusion even with full context

# Microsoft Copilot/GitHub Copilot:
# - Uses conversation segments
# - Only passes relevant code/context to LLM
# - Keeps file history separate from chat history

# Customer Service Chatbots (Intercom, Zendesk, Freshdesk):
# - Keep user profile separate (facts, history, preferences)
# - Recent messages for context
# - Historical summaries for background
# - Special handling for sensitive info (PII masking)


## KEY INSIGHTS FOR YOUR AGENT:

print("""
For Your Business Analyst Agent:

ISSUE FOUND:
- Previous questions confuse the agent on new queries
- Example: After analyzing "top products" + "demand trends", 
  the agent struggles with "should we order iPhones?"

RECOMMENDED SOLUTIONS (in order of implementation):

1. QUICK FIX (What you just did):
   ✓ Fresh context per question
   ✗ Loses conversational continuity
   
2. BETTER FIX (Recommended):
   ✓ Keep conversation memory but segment by topic
   ✓ Reset when topic changes (inventory → strategy change)
   
3. ADVANCED (Industry standard):
   ✓ Hybrid: Last 3 messages + intelligent summaries
   ✓ Let supervisor see full context, but give agents focused context
   
4. PRODUCTION (Enterprise):
   ✓ Vector DB + semantic retrieval
   ✓ Separate memory for facts vs conversational context
   ✓ Hierarchical memory (active/short-term/long-term)
""")

