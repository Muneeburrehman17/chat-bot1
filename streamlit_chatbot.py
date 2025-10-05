import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_option_menu import option_menu
import hashlib
from datetime import datetime
import time
import json

# Page configuration
st.set_page_config(
    page_title="Ultra Advanced AI ChatBot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Clean Professional CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main {
        font-family: 'Inter', sans-serif;
        background: #ffffff;
        color: #1a1a1a;
    }
    
    .main-header {
        font-size: 3.5rem;
        font-weight: 700;
        text-align: center;
        color: #2c3e50;
        margin-bottom: 2rem;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .chat-message {
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        border: 1px solid #e1e8ed;
        animation: fadeIn 0.3s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background: #f8f9fa;
        border-left: 4px solid #007bff;
        margin-left: 10%;
    }
    
    .bot-message {
        background: #ffffff;
        border-left: 4px solid #28a745;
        margin-right: 10%;
        border: 1px solid #dee2e6;
    }
    
    .feature-card {
        background: #ffffff;
        border: 1px solid #e1e8ed;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        text-align: center;
        transition: all 0.3s ease;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    .feature-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    .metric-card {
        background: #ffffff;
        border: 1px solid #e1e8ed;
        padding: 1.5rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    .sidebar-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border: 1px solid #e1e8ed;
    }
    
    .stButton > button {
        background: #007bff;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1.5rem;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: #0056b3;
        transform: translateY(-1px);
    }
    
    .status-badge {
        background: #28a745;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "conversation_count" not in st.session_state:
    st.session_state.conversation_count = 0
if "session_id" not in st.session_state:
    st.session_state.session_id = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]
if "user_stats" not in st.session_state:
    st.session_state.user_stats = {"total_words": 0, "avg_response_time": 0}

# AI Models
AI_MODELS = {
    "GPT-4": {
        "name": "GPT-4",
        "description": "🧠 Most advanced reasoning and analysis",
        "capabilities": ["Complex reasoning", "Code generation", "Creative writing"],
        "max_tokens": 4000
    },
    "GPT-3.5": {
        "name": "GPT-3.5 Turbo",
        "description": "⚡ Fast and efficient for general tasks",
        "capabilities": ["General conversation", "Quick responses"],
        "max_tokens": 2000
    },
    "Claude": {
        "name": "Claude",
        "description": "📊 Excellent for analysis and research",
        "capabilities": ["Research", "Analysis", "Summarization"],
        "max_tokens": 3000
    },
    "Gemini": {
        "name": "Gemini Pro",
        "description": "🌟 Google's multimodal AI",
        "capabilities": ["Multimodal", "Code", "Math"],
        "max_tokens": 2500
    }
}

# Default settings
model_option = "GPT-3.5"
temperature = 0.7
max_tokens = 500

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    
    selected = option_menu(
        menu_title="🤖 Ultra AI Assistant",
        options=["Chat", "Models", "Analytics", "History", "Settings"],
        icons=["chat-dots", "cpu", "graph-up", "clock-history", "gear"],
        menu_icon="robot",
        default_index=0
    )
    
    if selected == "Chat":
        st.markdown("### 🎛️ Chat Configuration")
        
        model_option = st.selectbox(
            "Select AI Model:",
            list(AI_MODELS.keys()),
            index=1
        )
        
        model_info = AI_MODELS[model_option]
        st.info(f"**{model_info['name']}**\n{model_info['description']}")
        
        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider("🎨 Creativity:", 0.0, 1.0, 0.7, 0.1)
        with col2:
            max_tokens = st.slider("📝 Response Length:", 50, model_info['max_tokens'], 500, 50)
        
        st.markdown("### ✨ Features")
        enable_context = st.checkbox("🧠 Context Memory", value=True)
        enable_sentiment = st.checkbox("😊 Sentiment Analysis", value=True)
        
    elif selected == "Models":
        st.markdown("### 🤖 AI Model Comparison")
        
        model_data = []
        for key, model in AI_MODELS.items():
            model_data.append({
                "Model": model["name"],
                "Max Tokens": model["max_tokens"],
                "Best For": ", ".join(model["capabilities"][:2])
            })
        
        df = pd.DataFrame(model_data)
        st.dataframe(df, use_container_width=True)
        
    elif selected == "Analytics":
        st.markdown("### 📊 Advanced Analytics")
        
        if st.session_state.messages:
            total_messages = len(st.session_state.messages)
            user_messages = len([m for m in st.session_state.messages if m['role'] == 'user'])
            bot_messages = len([m for m in st.session_state.messages if m['role'] == 'assistant'])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown('<div class="metric-card"><h3>💬</h3><p>Total Messages</p><h2>{}</h2></div>'.format(total_messages), unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="metric-card"><h3>👤</h3><p>User Messages</p><h2>{}</h2></div>'.format(user_messages), unsafe_allow_html=True)
            with col3:
                st.markdown('<div class="metric-card"><h3>🤖</h3><p>AI Responses</p><h2>{}</h2></div>'.format(bot_messages), unsafe_allow_html=True)
            
            # Message timeline
            timestamps = [i for i in range(len(st.session_state.messages))]
            message_types = [m['role'] for m in st.session_state.messages]
            
            fig = px.scatter(
                x=timestamps,
                y=message_types,
                title="Conversation Timeline"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("💡 Start chatting to see analytics!")
            
    elif selected == "History":
        st.markdown("### 📚 Conversation History")
        
        if st.session_state.messages:
            search_term = st.text_input("🔍 Search conversations:")
            
            filtered_messages = st.session_state.messages
            if search_term:
                filtered_messages = [m for m in st.session_state.messages 
                                   if search_term.lower() in m['content'].lower()]
            
            for i, msg in enumerate(filtered_messages[-10:]):
                with st.expander(f"💬 {msg['role'].title()} - {msg.get('timestamp', 'No timestamp')}"):
                    st.write(msg['content'])
        else:
            st.info("📝 No conversation history yet!")
            
    elif selected == "Settings":
        st.markdown("### ⚙️ Advanced Settings")
        
        default_model = st.selectbox("Default Model:", list(AI_MODELS.keys()))
        auto_save_interval = st.slider("Auto-save interval:", 1, 10, 5)
        
        st.markdown("#### 📤 Data Management")
        if st.button("📤 Export All Data"):
            export_data = {
                "messages": st.session_state.messages,
                "session_id": st.session_state.session_id,
                "stats": st.session_state.user_stats
            }
            st.download_button(
                "💾 Download Export",
                json.dumps(export_data, indent=2),
                f"chatbot_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                "application/json"
            )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Quick actions
    st.markdown("### 🎯 Quick Actions")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear"):
            st.session_state.messages = []
            st.session_state.conversation_count += 1
            st.rerun()
    with col2:
        if st.button("🔄 New Session"):
            st.session_state.session_id = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]
            st.session_state.messages = []
            st.rerun()

# Main content
st.markdown('<h1 class="main-header">🤖 Ultra Advanced AI ChatBot</h1>', unsafe_allow_html=True)

# Feature showcase
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.markdown('<div class="feature-card"><h3>🧠</h3><h4>Smart AI</h4><p>Multiple Models</p></div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="feature-card"><h3>📊</h3><h4>Analytics</h4><p>Deep Insights</p></div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="feature-card"><h3>🔍</h3><h4>Search</h4><p>Find Anything</p></div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="feature-card"><h3>💾</h3><h4>Export</h4><p>Save Data</p></div>', unsafe_allow_html=True)
with col5:
    st.markdown('<div class="feature-card"><h3>🛠️</h3><h4>Tools</h4><p>Advanced</p></div>', unsafe_allow_html=True)

# AI Response function
def get_advanced_ai_response(prompt, model, temp, tokens):
    start_time = time.time()
    
    if model == "GPT-4":
        responses = [
            f"🧠 GPT-4 analysis: {prompt[:50]}... yeh ek complex topic hai. Main detailed reasoning provide kar sakta hun.",
            f"🔍 Advanced processing complete. Temperature {temp} pe main comprehensive answer generate kar raha hun.",
            f"💡 GPT-4 ke saath main multi-step reasoning use kar raha hun. Aapka question requires deep analysis.",
            f"🎯 Main {tokens} tokens tak ka detailed, structured response provide kar sakta hun with examples."
        ]
    elif model == "Claude":
        responses = [
            f"📊 Claude analysis: Main is topic ko research perspective se approach kar raha hun.",
            f"🔬 Analytical processing... Aapka question ethical aur practical dono angles se important hai.",
            f"📝 Main comprehensive research-based answer provide kar sakta hun with citations.",
            f"🎓 Claude ke saath main academic-level analysis kar sakta hun."
        ]
    elif model == "Gemini":
        responses = [
            f"🌟 Gemini multimodal processing: Main text, context, aur patterns analyze kar raha hun.",
            f"🔄 Google's advanced AI se powered response incoming. Mathematical aur logical reasoning included.",
            f"⚡ Gemini Pro capabilities activated. Main creative aur technical dono aspects cover karunga.",
            f"🎨 Multimodal understanding ke saath comprehensive answer generate kar raha hun."
        ]
    else:  # GPT-3.5
        responses = [
            f"⚡ GPT-3.5 Turbo response: Fast aur efficient processing complete!",
            f"🚀 Quick analysis done. Main practical aur actionable advice provide kar sakta hun.",
            f"💬 Conversational AI mode active. Aapka question ka direct answer incoming.",
            f"✨ Optimized response generation. Main concise yet informative answer deta hun."
        ]
    
    processing_times = {"GPT-4": 2.5, "Claude": 2.0, "Gemini": 1.8, "GPT-3.5": 1.2}
    time.sleep(processing_times.get(model, 1.5))
    
    import random
    response = random.choice(responses)
    
    if len(st.session_state.messages) > 5:
        response += f"\n\n🧠 Context: Main previous {len(st.session_state.messages)} messages ka context maintain kar raha hun."
    
    response_time = time.time() - start_time
    return response, response_time

# Chat interface
chat_container = st.container()

with chat_container:
    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            st.markdown(f"""
            <div class="chat-message user-message">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <div style="width: 40px; height: 40px; border-radius: 50%; background: #007bff; display: flex; align-items: center; justify-content: center; margin-right: 1rem; color: white;">
                        👤
                    </div>
                    <div>
                        <strong>You</strong>
                        <br><small style="color: #6c757d;">{message.get("timestamp", "")}</small>
                    </div>
                </div>
                <div style="margin-left: 3rem;">
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message bot-message">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <div style="width: 40px; height: 40px; border-radius: 50%; background: #28a745; display: flex; align-items: center; justify-content: center; margin-right: 1rem; color: white;">
                        🤖
                    </div>
                    <div>
                        <strong>AI Assistant</strong>
                        <br><small style="color: #6c757d;">{message.get("timestamp", "")} • {message.get("model", "AI")} • {message.get("response_time", "0")}s</small>
                    </div>
                </div>
                <div style="margin-left: 3rem;">
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("💬 Ask me anything... (Ultra Advanced AI ready!)")

# Handle user input
if user_input:
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    
    with st.spinner(f"🤖 {model_option} is processing your request..."):
        progress_bar = st.progress(0)
        for i in range(100):
            time.sleep(0.015)
            progress_bar.progress(i + 1)
        
        ai_response, response_time = get_advanced_ai_response(user_input, model_option, temperature, max_tokens)
        progress_bar.empty()
    
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response,
        "timestamp": timestamp,
        "model": model_option,
        "response_time": f"{response_time:.2f}"
    })
    
    st.session_state.user_stats["total_words"] += len(user_input.split())
    st.rerun()

# Footer
st.markdown("---")

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("💬 Messages", len(st.session_state.messages))
with col2:
    st.metric("🔄 Session", st.session_state.session_id)
with col3:
    st.metric("🤖 Model", model_option)
with col4:
    st.metric("📝 Words", st.session_state.user_stats["total_words"])
with col5:
    st.metric("⏱️ Status", "🟢 Online")

st.markdown("""
<div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 8px; margin-top: 2rem; border: 1px solid #e1e8ed;">
    <h3 style="color: #2c3e50; margin-bottom: 1rem;">🚀 Ultra Advanced AI ChatBot</h3>
    <p style="color: #6c757d; margin-bottom: 1rem;"><strong>Enterprise Features:</strong> Multi-Model AI • Advanced Analytics • Data Export • Search & History</p>
    <p style="color: #6c757d;"><strong>Technology:</strong> Streamlit • Plotly • Advanced NLP • Real-time Processing</p>
    <div style="margin-top: 1.5rem;">
        <span class="status-badge">✨ AI-Powered</span>
        <span class="status-badge" style="background: #17a2b8;">🔒 Secure</span>
        <span class="status-badge" style="background: #6f42c1;">📊 Analytics</span>
        <span class="status-badge" style="background: #fd7e14;">⚡ Ultra-Fast</span>
    </div>
</div>
""", unsafe_allow_html=True)

if st.session_state.messages:
    st.markdown("""
    <div style="position: fixed; bottom: 20px; right: 20px; background: #28a745; color: white; padding: 0.8rem 1.2rem; border-radius: 25px; box-shadow: 0 4px 12px rgba(40,167,69,0.3); z-index: 1000; font-weight: 500;">
        🟢 Ultra AI Online
    </div>
    """, unsafe_allow_html=True)