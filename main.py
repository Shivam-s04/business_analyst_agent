from src.graph import app
from langchain_core.messages import HumanMessage, AIMessage
import time

print("🤖 TechGear Business Analyst (Hybrid Context Management)")
print("Try asking:")
print("  - 'How many laptops do we have in stock?'")
print("  - 'What trends do we see in our inventory?'")
print("  - 'Should we order more laptops?'")
print("  - Ask multiple questions and watch how context flows!\n")

# 1. Initialize Hybrid Memory System
chat_history = []
MAX_RECENT_MESSAGES = 4  # Keep last 2 Q&A pairs in full detail
MAX_TOTAL_MESSAGES = 20  # Absolute limit before aggressive cleanup

while True:
    user_input = input("\nUser: ")
    if user_input.lower() in ["quit", "exit"]:
        break
    
    # 2. Add User Message to History
    chat_history.append(HumanMessage(content=user_input))
    
    # 3. Build Optimized Context (Hybrid Strategy)
    # Keep recent messages in full, summarize older ones
    if len(chat_history) > MAX_RECENT_MESSAGES:
        # We have old messages to handle
        old_messages = chat_history[:-MAX_RECENT_MESSAGES]
        recent_messages = chat_history[-MAX_RECENT_MESSAGES:]
        
        # Create a summary message of older context
        summary_text = f"[Earlier context: Previously discussed {len(old_messages)//2} topics including data analysis and business insights]"
        summary_msg = AIMessage(content=summary_text)
        
        # Final context: summary of old + full detail of recent
        context_messages = [summary_msg] + recent_messages
    else:
        # Few messages - keep all of them
        context_messages = chat_history
    
    inputs = {"messages": context_messages}
    
    final_response = ""
    last_agent = None
    
    for event in app.stream(inputs):
        for key, value in event.items():
            # Show supervisor's reasoning
            if key == "supervisor":
                continue
            
            print(f"  → {key.upper()}")
            last_agent = key
            
            if "messages" in value:
                last_msg = value["messages"][-1]
                content = last_msg.content
                
                # Handle List vs String content (Gemini Fix)
                if isinstance(content, list):
                    final_text = "".join([block['text'] for block in content if 'text' in block])
                    final_response = final_text
                else:
                    final_response = content

    print("\n💡 FINAL ANSWER:")
    print(final_response)
    
    # 4. Add AI Response to History
    chat_history.append(AIMessage(content=final_response))
    
    # 5. Memory Cleanup (Hybrid Strategy)
    # Keep conversation manageable without losing context
    if len(chat_history) > MAX_TOTAL_MESSAGES:
        # Aggressive cleanup: keep only last 10 messages
        chat_history = chat_history[-10:]
        print(f"\n[Context trimmed - keeping recent discussions]")
    
    print(f"📊 Memory: {len(chat_history)} messages in history")
    
    time.sleep(1)