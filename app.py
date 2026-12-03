"""
TechStore Customer Support AI Assistant - Streamlit Web Application
"""

import streamlit as st
from src.assistant import CustomerSupportAssistant
from src.config import get_use_mock_llm, get_openai_model
from src.models import ResponseStatus

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="TechStore Support Assistant",
    page_icon="🛍️",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# Initialize Session State
# ---------------------------------------------------------------------------
if "assistant" not in st.session_state:
    st.session_state.assistant = CustomerSupportAssistant()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am your TechStore AI Support Assistant. How can I help you today with shipping, returns, orders, or warranty inquiries?",
            "status": "intro",
            "source": None,
            "reasoning": "Initial greeting."
        }
    ]

# ---------------------------------------------------------------------------
# Sidebar: Controls, Status & FAQ Knowledge Base
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Control Panel")
    
    # Mode Indicator
    is_mock = st.session_state.assistant.use_mock
    if is_mock:
        st.success("🟢 **Mode:** Free Mock Engine (Local)")
        st.caption("Answers are validated against `data/faq.json` locally.")
    else:
        st.info(f"🔵 **Mode:** Live OpenAI ({st.session_state.assistant.model})")
        st.caption("Active API calls with structured outputs.")

    st.divider()

    # Clear Chat Button
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.assistant.clear_history()
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Conversation cleared. How can I help you today?",
                "status": "intro",
                "source": None,
                "reasoning": "History reset."
            }
        ]
        st.rerun()

    st.divider()

    # FAQ Knowledge Base Reference
    st.subheader("📚 Verified FAQ Topics")
    st.caption("Our assistant is grounded in these store policies:")
    with st.expander("🔍 View available FAQ topics"):
        for item in st.session_state.assistant.faq_items:
            st.markdown(f"**[{item['category']}]** {item['question']}")

    st.divider()
    st.caption("💡 *Built with Python, Streamlit, and Structured LLM Outputs.*")

# ---------------------------------------------------------------------------
# Main Chat Area
# ---------------------------------------------------------------------------
st.title("🛍️ TechStore Customer Support")
st.markdown(
    "Ask any questions regarding **shipping**, **return policies**, **warranty**, or **order changes**. "
    "Our AI assistant answers strictly using verified company policies."
)

# Render Chat History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        
        # Display metadata tags for assistant responses
        if msg["role"] == "assistant" and msg.get("status") != "intro":
            status_val = msg.get("status")
            source = msg.get("source")
            reasoning = msg.get("reasoning")
            
            # Badge formatting
            if status_val == ResponseStatus.ANSWERED.value:
                badge = f"✅ **Status:** Answered `[{source or 'General'}]`"
            elif status_val == ResponseStatus.FALLBACK.value:
                badge = "⚠️ **Status:** Fallback (Outside FAQ Scope)"
            else:
                badge = "ℹ️ **Status:** Clarification Needed"
                
            with st.expander(badge, expanded=False):
                st.caption(f"**AI Reasoning:** {reasoning}")
                if source:
                    st.caption(f"**Verified FAQ Source ID:** `{source}`")

# ---------------------------------------------------------------------------
# Chat Input & Response Handling
# ---------------------------------------------------------------------------
user_query = st.chat_input("Type your question here (e.g. 'What is your return policy?')...")

if user_query:
    # 1. Append and display user message
    st.session_state.messages.append({"role": "user", "content": user_query})
    with st.chat_message("user"):
        st.write(user_query)

    # 2. Get structured response from assistant
    with st.chat_message("assistant"):
        with st.spinner("Checking verified store policies..."):
            response = st.session_state.assistant.ask(user_query)
            st.write(response.answer)
            
            # Display metadata drawer
            if response.status == ResponseStatus.ANSWERED:
                badge = f"✅ **Status:** Answered `[{response.source_faq_id or 'General'}]`"
            elif response.status == ResponseStatus.FALLBACK:
                badge = "⚠️ **Status:** Fallback (Outside FAQ Scope)"
            else:
                badge = "ℹ️ **Status:** Clarification Needed"

            with st.expander(badge, expanded=False):
                st.caption(f"**AI Reasoning:** {response.reasoning}")
                if response.source_faq_id:
                    st.caption(f"**Verified FAQ Source ID:** `{response.source_faq_id}`")

    # 3. Save assistant message to session state
    st.session_state.messages.append({
        "role": "assistant",
        "content": response.answer,
        "status": response.status.value,
        "source": response.source_faq_id,
        "reasoning": response.reasoning
    })
