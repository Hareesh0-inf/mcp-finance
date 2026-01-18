# Import libraries
import streamlit as st
from smolagents import ToolCallingAgent, ToolCollection, LiteLLMModel
from mcp import StdioServerParameters
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Finance AI Agent",
    page_icon="💹",
    layout="centered"
)

# Title and description
st.title("💹 Finance AI Agent")
st.markdown("Ask questions about stock prices, company info, and financial statements!")

# Initialize session state for chat history and agent
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'tool_collection' not in st.session_state:
    st.session_state.tool_collection = None

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("What would you like to know? (e.g., What was EBITDA for IBM?)"):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            try:
                # Get API key
                api_key = os.environ.get('GEMINI_API_KEY')
                
                if not api_key:
                    st.error("⚠️ GEMINI_API_KEY not found in environment variables!")
                    st.stop()
                
                # Initialize agent once and reuse it (maintains memory)
                if st.session_state.agent is None:
                    # Initialize model
                    model = LiteLLMModel(
                        model_id="gemini/gemini-3-flash-preview",
                        api_key=api_key
                    )
                    
                    # Setup MCP server parameters
                    server_parameters = StdioServerParameters(
                        command="uv",
                        args=["run", "server.py"],
                        env=None,
                    )
                    
                    # Create persistent tool collection and agent
                    tool_collection_manager = ToolCollection.from_mcp(
                        server_parameters, 
                        trust_remote_code=True
                    )
                    # Enter the context and get the actual tool collection
                    st.session_state.tool_collection = tool_collection_manager.__enter__()
                    
                    st.session_state.agent = ToolCallingAgent(
                        tools=[*st.session_state.tool_collection.tools], 
                        model=model,
                        max_steps=10
                    )
                
                # Build conversation context from chat history for the agent
                conversation_context = ""
                if len(st.session_state.messages) > 1:
                    # Include last few exchanges for context (exclude current prompt)
                    recent_messages = st.session_state.messages[-6:-1]  # Last 3 exchanges
                    for msg in recent_messages:
                        role = "User" if msg["role"] == "user" else "Assistant"
                        conversation_context += f"{role}: {msg['content']}\n"
                    conversation_context += "\n"
                
                # Combine context with current prompt
                full_prompt = conversation_context + prompt if conversation_context else prompt
                
                # Run agent with conversation history
                response = st.session_state.agent.run(full_prompt)
                
                # Display response
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                error_msg = f"❌ Error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Sidebar with info
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This AI agent can help you with:
    - 📈 Stock prices
    - 🏢 Company information
    - 📊 Income statements
    
    **Example questions:**
    - What was EBITDA for IBM?
    - Show me NVDA stock prices
    - Tell me about Tesla
    """)
    
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        # Reset agent to clear its memory
        if st.session_state.agent is not None:
            st.session_state.agent = None
        if st.session_state.tool_collection is not None:
            try:
                st.session_state.tool_collection.__exit__(None, None, None)
            except:
                pass
            st.session_state.tool_collection = None
        st.rerun()
    
    st.divider()
    st.caption("Powered by Gemini & MCP Tools")
