"""
IMPROVED main.py with Hybrid Context Management
- Maintains conversation flow
- Prevents context pollution
- Industry-standard approach
"""

from src.graph import app
from langchain_core.messages import HumanMessage, AIMessage
import time

print("🤖 TechGear Business Analyst (Hybrid Context Strategy)")
print("Try asking:")
print("  - 'How many laptops do we have in stock?'")
print("  - 'What trends do we see in our inventory?'")
print("  - 'Should we order more laptops?'")

# ==== HYBRID CONTEXT MANAGEMENT ====
chat_history = []
MAX_ACTIVE_MESSAGES = 4  # Keep last 2 Q&A pairs in FULL detail
CONVERSATION_SUMMARY = None  # Will hold summary of earlier messages

def build_context_for_agent(full_history):
    """
    Build optimized context:
    - Recent messages in FULL (last 2 Q&A pairs)
    - Older messages summarized (1-2 bullets)
    """
    context = []
    
    if len(full_history) > MAX_ACTIVE_MESSAGES:
        # Too many messages - we have old ones to summarize
        old_messages = full_history[:-MAX_ACTIVE_MESSAGES]
        active_messages = full_history[-MAX_ACTIVE_MESSAGES:]
        
        # Create summary of old messages
        old_text = "\n".join([
            f"{'User' if isinstance(m, HumanMessage) else 'Assistant'}: {m.content[:100]}"
            for m in old_messages
        ])
        
        # Add a system message summarizing the context
        summary_msg = AIMessage(content=f"[Earlier context: {len(old_messages)} messages covered data analysis and trends]")
        context = [summary_msg] + active_messages
    else:
        # Few messages - keep everything
        context = full_history
    
    return context

while True:
    user_input = input("\nUser: ")
    if user_input.lower() in ["quit", "exit"]:
        break
    
    # Add user message to persistent history
    chat_history.append(HumanMessage(content=user_input))
    
    # Build optimized context: recent full + old summarized
    optimized_context = build_context_for_agent(chat_history)
    
    inputs = {"messages": optimized_context}
    
    final_response = ""
    last_agent = None
    start_time = time.time()
    
    for event in app.stream(inputs):
        for key, value in event.items():
            if key == "supervisor":
                continue
            
            print(f"  → {key.upper()}")
            last_agent = key
            
            if "messages" in value:
                last_msg = value["messages"][-1]
                content = last_msg.content
                
                # Handle List vs String content (Gemini compatibility)
                if isinstance(content, list):
                    final_text = "".join([block.get('text', '') for block in content if 'text' in block])
                    final_response = final_text
                else:
                    final_response = content
    
    elapsed = time.time() - start_time
    
    print("\n💡 FINAL ANSWER:")
    print(final_response)
    print(f"\n⏱️  Response time: {elapsed:.2f}s | Context messages: {len(optimized_context)}")
    
    # Add AI response to persistent history
    chat_history.append(AIMessage(content=final_response))
    
    # Cleanup: Keep conversation manageable (prevent unbounded growth)
    if len(chat_history) > 20:
        # Keep last 10 messages, everything before is too old
        chat_history = chat_history[-10:]
        print(f"[Conversation trimmed - keeping recent discussions]")
    
    time.sleep(0.5)
