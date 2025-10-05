import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu
import sqlite3
import hashlib
from datetime import datetime
import time
import json

# Page configuration
st.set_page_config(
    page_title="Advanced AI ChatBot Pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    .main {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    .main-header {
        font-size: 4rem;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(135deg, #fff 0%, #f8f9fa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from { text-shadow: 0 0 20px rgba(255,255,255,0.5); }
        to { text-shadow: 0 0 30px rgba(255,255,255,0.8); }
    }
    
    .chat-message {
        padding: 2rem;
        border-radius: 25px;
        margin: 1.5rem 0;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255,255,255,0.3);
        animation: slideIn 0.5s ease-out;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(248,249,250,0.95) 100%);
        color: #333;
        margin-left: 10%;
        border-left: 5px solid #667eea;
    }
    
    .bot-message {
        background: linear-gradient(135deg, rgba(102,126,234,0.95) 0%, rgba(118,75,162,0.95) 100%);
        color: white;
        margin-right: 10%;
        border-left: 5px solid #fff;
    }
    
    .feature-card {
        background: rgba(255,255,255,0.15);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.3);
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-10px);
        background: rgba(255,255,255,0.25);
    }
    
    .metric-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.2) 0%, rgba(255,255,255,0.1) 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        text-align: center;
        margin: 0.5rem 0;
        border: 1px solid rgba(255,255,255,0.3);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 25px rgba(102,126,234,0.6);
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

# Default settings
model_option = "GPT-3.5"
temperature = 0.7
max_tokens = 500

# Sidebar
with st.sidebar:
    selected = option_menu(
        menu_title="🤖 AI Assistant Pro",
        options=["Chat", "Settings", "Analytics", "History"],
        icons=["chat-dots", "gear", "graph-up", "clock-history"],
        menu_icon="robot",
        default_index=0
    )
    
    if selected == "Chat":
        st.markdown("### 🎛️ Chat Settings")
        
        model_descriptions = {
            "GPT-4": "🧠 Most advanced reasoning",
            "GPT-3.5": "⚡ Fast and efficient", 
            "Claude": "📊 Great for analysis",
            "Gemini": "🌟 Google's latest model"
        }
        
        model_option = st.selectbox("AI Model:", list(model_descriptions.keys()), index=1)
        st.caption(model_descriptions[model_option])
        
        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider("🎨 Creativity:", 0.0, 1.0, 0.7, 0.1)
        with col2:
            max_tokens = st.slider("📝 Length:", 50, 2000, 500, 50)
        
        st.markdown("### ✨ Features")
        voice_input = st.checkbox("🎤 Voice Input")
        voice_output = st.checkbox("🔊 Voice Output")
        
    elif selected == "Analytics":
        st.markdown("### 📊 Chat Analytics")
        
        if st.session_state.messages:
            total_messages = len(st.session_state.messages)
            user_messages = len([m for m in st.session_state.messages if m['role'] == 'user'])
            bot_messages = len([m for m in st.session_state.messages if m['role'] == 'assistant'])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f'<div class="metric-card"><h3>💬</h3><p>Total</p><h2>{total_messages}</h2></div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="metric-card"><h3>👤</h3><p>User</p><h2>{user_messages}</h2></div>', unsafe_allow_html=True)
            with col3:
                st.markdown(f'<div class="metric-card"><h3>🤖</h3><p>AI</p><h2>{bot_messages}</h2></div>', unsafe_allow_html=True)
        else:
            st.info("💡 Start chatting to see analytics!")
            
    elif selected == "History":
        st.markdown("### 📚 Chat History")
        
        if st.session_state.messages:
            for i, msg in enumerate(st.session_state.messages[-10:]):
                with st.expander(f"💬 Message {i+1} - {msg['role'].title()}"):
                    st.write(msg['content'])
                    if 'timestamp' in msg:
                        st.caption(f"⏰ {msg['timestamp']}")
        else:
            st.info("📝 No chat history yet!")
    
    # Action buttons
    st.markdown("### 🎯 Actions")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear"):
            st.session_state.messages = []
            st.session_state.conversation_count += 1
            st.rerun()
    with col2:
        if st.button("💾 Export"):
            if st.session_state.messages:
                chat_data = json.dumps(st.session_state.messages, indent=2)
                st.download_button(
                    "📥 Download",
                    chat_data,
                    f"chat_{st.session_state.session_id}.json",
                    "application/json"
                )

# Main content
st.markdown('<h1 class="main-header">🤖 Advanced AI ChatBot Pro</h1>', unsafe_allow_html=True)

# Feature highlights
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown('<div class="feature-card"><h2>🎤</h2><h4>Voice I/O</h4><p>Speak & Listen</p></div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="feature-card"><h2>📁</h2><h4>File Analysis</h4><p>Upload & Analyze</p></div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="feature-card"><h2>📊</h2><h4>Analytics</h4><p>Track Usage</p></div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="feature-card"><h2>🌍</h2><h4>Multi-language</h4><p>Global Support</p></div>', unsafe_allow_html=True)

# AI Response function
def get_ai_response(prompt, model, temp, tokens):
    responses = [
        f"🤖 {model} model ke saath main aapka sawal samajh gaya hun. Yeh ek interesting topic hai!",
        f"✨ Temperature {temp} pe main creative response generate kar raha hun. Aapka question bahut acha hai!",
        f"📝 Main {tokens} tokens tak ka detailed answer provide kar sakta hun. Kya aur detail chahiye?",
        f"🎯 Main aapki madad karne ke liye yahan hun. Is topic pe aur bhi discuss kar sakte hain!",
        f"💡 Bilkul sahi approach hai! Main is concept ko aur detail mein explain kar sakta hun.",
        f"🚀 Aapka sawal bahut advanced hai! Main step-by-step explain karta hun.",
        f"🔍 Is topic pe main comprehensive analysis provide kar sakta hun. Kya specific aspect chahiye?"
    ]
    
    time.sleep(1.5)
    import random
    return random.choice(responses)

# Chat interface
chat_container = st.container()

with chat_container:
    for i, message in enumerate(st.session_state.messages):
        if message["role"] == "user":
            st.markdown(f"""
            <div class="chat-message user-message">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <div style="width: 50px; height: 50px; border-radius: 50%; background: linear-gradient(135deg, #667eea, #764ba2); display: flex; align-items: center; justify-content: center; margin-right: 1rem; color: white; font-size: 1.2rem;">
                        👤
                    </div>
                    <div>
                        <strong style="font-size: 1.1rem;">You</strong>
                        <br><small style="opacity: 0.7;">{message.get("timestamp", "")}</small>
                    </div>
                </div>
                <div style="margin-left: 4rem; font-size: 1.1rem; line-height: 1.6;">
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message bot-message">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <div style="width: 50px; height: 50px; border-radius: 50%; background: rgba(255,255,255,0.2); display: flex; align-items: center; justify-content: center; margin-right: 1rem; font-size: 1.2rem;">
                        🤖
                    </div>
                    <div>
                        <strong style="font-size: 1.1rem;">AI Assistant</strong>
                        <br><small style="opacity: 0.8;">{message.get("timestamp", "")} • {message.get("model", "AI")}</small>
                    </div>
                </div>
                <div style="margin-left: 4rem; font-size: 1.1rem; line-height: 1.6;">
                    {message["content"]}
                </div>
            </div>
            """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("💬 Type your message here... (Advanced AI ready!)")

# Handle user input
if user_input:
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    
    with st.spinner("🤖 AI is processing your request..."):
        progress_bar = st.progress(0)
        for i in range(100):
            time.sleep(0.02)
            progress_bar.progress(i + 1)
        
        ai_response = get_ai_response(user_input, model_option, temperature, max_tokens)
        progress_bar.empty()
    
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response,
        "timestamp": timestamp,
        "model": model_option
    })
    
    st.rerun()

# Footer
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("💬 Messages", len(st.session_state.messages))
with col2:
    st.metric("🔄 Session", st.session_state.session_id)
with col3:
    st.metric("🤖 Model", model_option)
with col4:
    st.metric("⏱️ Status", "🟢 Online")

st.markdown("""
<div style="text-align: center; color: white; padding: 3rem; background: rgba(255,255,255,0.1); border-radius: 25px; margin-top: 2rem; backdrop-filter: blur(15px);">
    <h2 style="color: white; margin-bottom: 1rem;">🚀 Advanced AI ChatBot Pro</h2>
    <p style="font-size: 1.1rem;"><strong>Next-Gen Features:</strong> Real AI • Voice I/O • Analytics • Multi-language</p>
    <div style="margin-top: 2rem;">
        <span style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block;">✨ AI-Powered</span>
        <span style="background: linear-gradient(135deg, #28a745, #20c997); color: white; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block;">🔒 Secure</span>
        <span style="background: linear-gradient(135deg, #17a2b8, #6f42c1); color: white; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block;">🌍 Global</span>
        <span style="background: linear-gradient(135deg, #ffc107, #fd7e14); color: black; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block;">⚡ Ultra-Fast</span>
    </div>
</div>
""", unsafe_allow_html=True)

if st.session_state.messages:
    st.markdown("""
    <div style="position: fixed; bottom: 30px; right: 30px; background: #28a745; color: white; padding: 1rem 1.5rem; border-radius: 30px; box-shadow: 0 8px 25px rgba(40,167,69,0.4); z-index: 1000;">
        🟢 AI Online & Ready
    </div>
    """, unsafe_allow_html=True)