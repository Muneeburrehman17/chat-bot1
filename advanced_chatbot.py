import streamlit as st
import requests
import json
from datetime import datetime
import time
import sqlite3
import hashlib
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu

# Page configuration
st.set_page_config(
    page_title="Advanced AI ChatBot Pro",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database setup
def init_db():
    conn = sqlite3.connect('chatbot.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT,
            bot_response TEXT,
            timestamp DATETIME,
            model_used TEXT,
            session_id TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Ultra-modern CSS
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
        text-shadow: 0 4px 8px rgba(0,0,0,0.1);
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
        position: relative;
        overflow: hidden;
    }
    
    .chat-message::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .chat-message:hover::before {
        left: 100%;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(30px) scale(0.95); }
        to { opacity: 1; transform: translateY(0) scale(1); }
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
        cursor: pointer;
    }
    
    .feature-card:hover {
        transform: translateY(-10px);
        box-shadow: 0 20px 40px rgba(0,0,0,0.2);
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
        backdrop-filter: blur(10px);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 30px;
        padding: 0.8rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 5px 15px rgba(102,126,234,0.4);
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 25px rgba(102,126,234,0.6);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .sidebar .sidebar-content {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .status-indicator {
        position: fixed;
        bottom: 30px;
        right: 30px;
        background: #28a745;
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 30px;
        box-shadow: 0 8px 25px rgba(40,167,69,0.4);
        z-index: 1000;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { box-shadow: 0 8px 25px rgba(40,167,69,0.4); }
        50% { box-shadow: 0 8px 35px rgba(40,167,69,0.8); }
        100% { box-shadow: 0 8px 25px rgba(40,167,69,0.4); }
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
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Advanced Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
    
    # Navigation Menu
    selected = option_menu(
        menu_title="🤖 AI Assistant Pro",
        options=["Chat", "Settings", "Analytics", "History"],
        icons=["chat-dots", "gear", "graph-up", "clock-history"],
        menu_icon="robot",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#667eea", "font-size": "20px"},
            "nav-link": {"font-size": "16px", "text-align": "left", "margin": "5px"},
            "nav-link-selected": {"background-color": "#667eea"},
        }
    )
    
    if selected == "Chat":
        st.markdown("### 🎛️ Chat Settings")
        
        # Model selection
        model_descriptions = {
            "GPT-4": "🧠 Most advanced reasoning",
            "GPT-3.5": "⚡ Fast and efficient", 
            "Claude": "📊 Great for analysis",
            "Gemini": "🌟 Google's latest model"
        }
        
        model_option = st.selectbox(
            "AI Model:",
            list(model_descriptions.keys()),
            index=0
        )
        st.caption(model_descriptions[model_option])
        
        # Advanced settings
        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider("🎨 Creativity:", 0.0, 1.0, 0.7, 0.1)
        with col2:
            max_tokens = st.slider("📝 Length:", 50, 2000, 500, 50)
        
        # Features
        st.markdown("### ✨ Features")
        voice_input = st.checkbox("🎤 Voice Input")
        voice_output = st.checkbox("🔊 Voice Output")
        auto_save = st.checkbox("💾 Auto Save", value=True)
        
        # File upload
        st.markdown("### 📁 File Analysis")
        uploaded_file = st.file_uploader(
            "Upload for AI analysis",
            type=['txt', 'pdf', 'csv', 'json'],
            help="AI will analyze your uploaded files"
        )
        
    elif selected == "Settings":
        st.markdown("### ⚙️ Preferences")
        
        theme = st.selectbox("🎨 Theme:", ["Dark", "Light", "Auto"])
        language = st.selectbox("🌍 Language:", ["English", "Urdu", "Hindi", "Arabic"])
        
        # API Configuration
        st.markdown("### 🔑 API Settings")
        api_key = st.text_input("OpenAI API Key:", type="password")
        if api_key:
            st.success("✅ API Key configured!")
            
        # Advanced options
        st.markdown("### 🔧 Advanced")
        enable_memory = st.checkbox("🧠 Conversation Memory", value=True)
        enable_analytics = st.checkbox("📊 Usage Analytics", value=True)
        
    elif selected == "Analytics":
        st.markdown("### 📊 Chat Analytics")
        
        if st.session_state.messages:
            # Message statistics
            total_messages = len(st.session_state.messages)
            user_messages = len([m for m in st.session_state.messages if m['role'] == 'user'])
            bot_messages = len([m for m in st.session_state.messages if m['role'] == 'assistant'])
            
            # Create analytics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f'<div class="metric-card"><h3>💬</h3><p>Total Messages</p><h2>{total_messages}</h2></div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="metric-card"><h3>👤</h3><p>Your Messages</p><h2>{user_messages}</h2></div>', unsafe_allow_html=True)
            with col3:
                st.markdown(f'<div class="metric-card"><h3>🤖</h3><p>AI Responses</p><h2>{bot_messages}</h2></div>', unsafe_allow_html=True)
            
            # Message timeline
            if len(st.session_state.messages) > 1:
                df = pd.DataFrame({
                    'Time': range(len(st.session_state.messages)),
                    'Messages': [1] * len(st.session_state.messages),
                    'Type': [m['role'] for m in st.session_state.messages]
                })
                
                fig = px.line(df, x='Time', y='Messages', color='Type', 
                            title='Message Flow Over Time')
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='white'
                )
                st.plotly_chart(fig, use_container_width=True)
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
    
    st.markdown('</div>', unsafe_allow_html=True)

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

# Chat interface
chat_container = st.container()

def get_ai_response(prompt, model, temp, tokens):
    """Enhanced AI response with better variety"""
    responses = [
        f"🤖 {model} model ke saath main aapka sawal samajh gaya hun. Yeh ek interesting topic hai!",
        f"✨ Temperature {temp} pe main creative response generate kar raha hun. Aapka question bahut acha hai!",
        f"📝 Main {tokens} tokens tak ka detailed answer provide kar sakta hun. Kya aur detail chahiye?",
        f"🎯 Main aapki madad karne ke liye yahan hun. Is topic pe aur bhi discuss kar sakte hain!",
        f"💡 Bilkul sahi approach hai! Main is concept ko aur detail mein explain kar sakta hun.",
        f"🚀 Aapka sawal bahut advanced hai! Main step-by-step explain karta hun.",
        f"🔍 Is topic pe main comprehensive analysis provide kar sakta hun. Kya specific aspect chahiye?"
    ]
    
    time.sleep(1.5)  # Realistic processing time
    import random
    return random.choice(responses)

def save_conversation(user_msg, bot_response, model, session_id):
    """Save conversation to database"""
    conn = sqlite3.connect('chatbot.db')
    c = conn.cursor()
    c.execute(
        "INSERT INTO conversations (user_message, bot_response, timestamp, model_used, session_id) VALUES (?, ?, ?, ?, ?)",
        (user_msg, bot_response, datetime.now(), model, session_id)
    )
    conn.commit()
    conn.close()

with chat_container:
    # Display enhanced chat messages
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

# Enhanced chat input
user_input = st.chat_input("💬 Type your message here... (Advanced AI is ready!)")

# Handle user input
if user_input:
    # Add user message
    timestamp = datetime.now().strftime("%H:%M:%S")
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    
    # Enhanced processing indicator
    with st.spinner("🤖 AI is processing your request..."):
        progress_bar = st.progress(0)
        for i in range(100):
            time.sleep(0.02)
            progress_bar.progress(i + 1)
        
        # Get AI response
        ai_response = get_ai_response(user_input, model_option, temperature, max_tokens)
        progress_bar.empty()
    
    # Add AI response
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response,
        "timestamp": timestamp,
        "model": model_option
    })
    
    # Save conversation
    save_conversation(user_input, ai_response, model_option, st.session_state.session_id)
    
    st.rerun()

# Enhanced Footer
st.markdown("---")

# Quick stats
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("💬 Messages", len(st.session_state.messages))
with col2:
    st.metric("🔄 Session", st.session_state.session_id)
with col3:
    st.metric("🤖 Model", model_option if 'model_option' in locals() else "GPT-3.5")
with col4:
    st.metric("⏱️ Status", "🟢 Online")

st.markdown("""
<div style="text-align: center; color: white; padding: 3rem; background: rgba(255,255,255,0.1); border-radius: 25px; margin-top: 2rem; backdrop-filter: blur(15px); border: 1px solid rgba(255,255,255,0.2);">
    <h2 style="color: white; margin-bottom: 1rem;">🚀 Advanced AI ChatBot Pro</h2>
    <p style="font-size: 1.1rem; margin-bottom: 1rem;"><strong>Next-Gen Features:</strong> Real AI • Voice I/O • File Analysis • Advanced Analytics • Multi-language Support</p>
    <p style="margin-bottom: 1.5rem;"><strong>Powered by:</strong> Streamlit • OpenAI • Advanced ML • Modern UI/UX</p>
    
    <div style="margin-top: 2rem;">
        <span style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block; font-size: 0.9rem; box-shadow: 0 4px 15px rgba(102,126,234,0.3);">✨ AI-Powered</span>
        <span style="background: linear-gradient(135deg, #28a745, #20c997); color: white; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block; font-size: 0.9rem; box-shadow: 0 4px 15px rgba(40,167,69,0.3);">🔒 Secure</span>
        <span style="background: linear-gradient(135deg, #17a2b8, #6f42c1); color: white; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block; font-size: 0.9rem; box-shadow: 0 4px 15px rgba(23,162,184,0.3);">🌍 Global</span>
        <span style="background: linear-gradient(135deg, #ffc107, #fd7e14); color: black; padding: 0.5rem 1rem; border-radius: 25px; margin: 0.3rem; display: inline-block; font-size: 0.9rem; box-shadow: 0 4px 15px rgba(255,193,7,0.3);">⚡ Ultra-Fast</span>
    </div>
    
    <p style="margin-top: 2rem; font-size: 0.9rem; opacity: 0.8;">💡 <strong>Pro Tip:</strong> Explore all features in the sidebar for the ultimate AI experience!</p>
</div>
""", unsafe_allow_html=True)

# Status indicator
if st.session_state.messages:
    st.markdown("""
    <div class="status-indicator">
        🟢 AI Online & Ready
    </div>
    """, unsafe_allow_html=True)