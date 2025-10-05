import streamlit as st
import requests
import json
from datetime import datetime
import time
import openai
import speech_recognition as sr
from gtts import gTTS
import io
import base64
from PIL import Image
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_chat import message
from streamlit_option_menu import option_menu
import sqlite3
import hashlib

# Page configuration
st.set_page_config(
    page_title="Advanced AI ChatBot",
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

# Advanced CSS for ultra-modern UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    .main {
        font-family: 'Poppins', sans-serif;
    }
    
    .main-header {
        font-size: 3.5rem;
        font-weight: 700;
        text-align: center;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
        text-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    .chat-message {
        padding: 1.5rem;
        border-radius: 20px;
        margin: 1rem 0;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
        animation: slideIn 0.3s ease-out;
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 15%;
        position: relative;
    }
    
    .bot-message {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-left: 5px solid #667eea;
        margin-right: 15%;
        color: #333;
    }
    
    .sidebar-content {
        background: linear-gradient(135deg, #f0f2f6 0%, #e9ecef 100%);
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(0,0,0,0.1);
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .feature-card {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 1rem;
        margin: 1rem 0;
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize advanced session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "conversation_count" not in st.session_state:
    st.session_state.conversation_count = 0
if "session_id" not in st.session_state:
    st.session_state.session_id = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8]
if "user_preferences" not in st.session_state:
    st.session_state.user_preferences = {"theme": "dark", "language": "en"}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "voice_enabled" not in st.session_state:
    st.session_state.voice_enabled = False

# Advanced Sidebar with Navigation
with st.sidebar:
    st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
    
    # Navigation Menu
    selected = option_menu(
        menu_title="🤖 AI Assistant",
        options=["Chat", "Settings", "Analytics", "History"],
        icons=["chat-dots", "gear", "graph-up", "clock-history"],
        menu_icon="robot",
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background-color": "transparent"},
            "icon": {"color": "#667eea", "font-size": "18px"},
            "nav-link": {"font-size": "16px", "text-align": "left", "margin": "0px"},
            "nav-link-selected": {"background-color": "#667eea"},
        }
    )
    
    if selected == "Chat":
        st.markdown("### 🎛️ Chat Settings")
        
        # Model selection with descriptions
        model_descriptions = {
            "GPT-4": "Most advanced, best reasoning",
            "GPT-3.5": "Fast and efficient",
            "Claude": "Great for analysis",
            "Gemini": "Google's latest model"
        }
        
        model_option = st.selectbox(
            "AI Model:",
            list(model_descriptions.keys()),
            index=0,
            help="Choose your preferred AI model"
        )
        st.caption(model_descriptions[model_option])
        
        # Advanced settings
        col1, col2 = st.columns(2)
        with col1:
            temperature = st.slider("🎨 Creativity:", 0.0, 1.0, 0.7, 0.1)
        with col2:
            max_tokens = st.slider("📝 Length:", 50, 2000, 500, 50)
        
        # Voice settings
        st.markdown("### 🎤 Voice Features")
        voice_input = st.checkbox("Voice Input", value=st.session_state.voice_enabled)
        voice_output = st.checkbox("Voice Output")
        
        # File upload
        st.markdown("### 📁 File Analysis")
        uploaded_file = st.file_uploader(
            "Upload file for analysis",
            type=['txt', 'pdf', 'docx', 'csv', 'json'],
            help="Upload documents for AI analysis"
        )
        
    elif selected == "Settings":
        st.markdown("### ⚙️ Preferences")
        
        # Theme selection
        theme = st.selectbox("Theme:", ["Dark", "Light", "Auto"])
        
        # Language selection
        language = st.selectbox(
            "Language:",
            ["English", "Urdu", "Hindi", "Arabic"]
        )
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key:",
            type="password",
            help="Enter your OpenAI API key for real AI responses"
        )
        
        if api_key:
            st.success("✅ API Key configured!")
            
    elif selected == "Analytics":
        st.markdown("### 📊 Chat Analytics")
        
        # Create sample analytics
        if st.session_state.messages:
            # Message count over time
            df = pd.DataFrame({
                'Time': [datetime.now().strftime('%H:%M') for _ in range(len(st.session_state.messages))],
                'Messages': range(1, len(st.session_state.messages) + 1)
            })
            
            fig = px.line(df, x='Time', y='Messages', title='Messages Over Time')
            st.plotly_chart(fig, use_container_width=True)
            
            # Stats cards
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown('<div class="metric-card"><h3>📝</h3><p>Total Messages</p><h2>{}</h2></div>'.format(len(st.session_state.messages)), unsafe_allow_html=True)
            with col2:
                st.markdown('<div class="metric-card"><h3>🤖</h3><p>AI Responses</p><h2>{}</h2></div>'.format(len([m for m in st.session_state.messages if m['role'] == 'assistant'])), unsafe_allow_html=True)
            with col3:
                st.markdown('<div class="metric-card"><h3>💬</h3><p>Sessions</p><h2>{}</h2></div>'.format(st.session_state.conversation_count + 1), unsafe_allow_html=True)
        else:
            st.info("Start chatting to see analytics!")
            
    elif selected == "History":
        st.markdown("### 📚 Chat History")
        
        if st.session_state.messages:
            for i, msg in enumerate(st.session_state.messages[-10:]):
                with st.expander(f"Message {i+1} - {msg['role'].title()}"):
                    st.write(msg['content'])
                    if 'timestamp' in msg:
                        st.caption(f"Time: {msg['timestamp']}")
        else:
            st.info("No chat history yet!")
    
    # Action buttons
    st.markdown("### 🎯 Actions")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat"):
            st.session_state.messages = []
            st.session_state.conversation_count += 1
            st.rerun()
    with col2:
        if st.button("💾 Export Chat"):
            if st.session_state.messages:
                chat_data = json.dumps(st.session_state.messages, indent=2)
                st.download_button(
                    "📥 Download",
                    chat_data,
                    f"chat_history_{st.session_state.session_id}.json",
                    "application/json"
                )
    
    st.markdown('</div>', unsafe_allow_html=True)

# Main content
st.markdown('<h1 class="main-header">🤖 Advanced AI ChatBot</h1>', unsafe_allow_html=True)

# Chat interface
chat_container = st.container()

with chat_container:
    # Display chat messages
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f"""
            <div class="chat-message user-message">
                <strong>👤 You:</strong><br>
                {message["content"]}
                <br><small>{message.get("timestamp", "")}</small>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-message bot-message">
                <strong>🤖 AI Assistant:</strong><br>
                {message["content"]}
                <br><small>{message.get("timestamp", "")}</small>
            </div>
            """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("Type your message here...")

def get_real_ai_response(prompt, model, temp, tokens, api_key=None):
    """Get real AI response using OpenAI API"""
    if api_key:
        try:
            openai.api_key = api_key
            
            if model == "GPT-4":
                model_name = "gpt-4"
            elif model == "GPT-3.5":
                model_name = "gpt-3.5-turbo"
            else:
                model_name = "gpt-3.5-turbo"
            
            response = openai.ChatCompletion.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant. Respond in a friendly and informative manner."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temp,
                max_tokens=tokens
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"API Error: {str(e)}. Using fallback response."
    
    # Fallback responses
    responses = [
        f"Main samajh gaya hun aapka sawal. {model} model ke saath main aapko detailed answer de sakta hun.",
        f"Yeh ek interesting topic hai! Temperature {temp} pe main creative response generate kar raha hun.",
        f"Aapka question bahut acha hai. Main {tokens} tokens tak ka comprehensive answer provide kar sakta hun.",
        "Main aapki madad karne ke liye yahan hun. Kya aur koi sawal hai?",
        "Bilkul sahi kaha aapne! Main is topic pe aur detail mein bata sakta hun.",
        "Aapka sawal bahut interesting hai! Main is topic pe detail mein explain kar sakta hun.",
        "Main yahan aapki help ke liye hun. Koi bhi technical ya general question puch sakte hain."
    ]
    
    time.sleep(1)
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

def analyze_file_content(file_content, file_type):
    """Analyze uploaded file content"""
    if file_type == 'csv':
        try:
            df = pd.read_csv(io.StringIO(file_content))
            return f"CSV file analyzed: {len(df)} rows, {len(df.columns)} columns. Columns: {', '.join(df.columns.tolist())}"
        except:
            return "Error analyzing CSV file"
    elif file_type == 'json':
        try:
            data = json.loads(file_content)
            return f"JSON file analyzed: {len(data)} items" if isinstance(data, list) else "JSON object analyzed"
        except:
            return "Error analyzing JSON file"
    else:
        return f"Text file analyzed: {len(file_content)} characters, {len(file_content.split())} words"

# Handle user input
if user_input:
    # Add user message
    timestamp = datetime.now().strftime("%H:%M")
    st.session_state.messages.append({
        "role": "user",
        "content": user_input,
        "timestamp": timestamp
    })
    
    # Show typing indicator
    with st.spinner("🤖 AI is thinking..."):
        # Get AI response
        ai_response = get_ai_response(user_input, model_option, temperature, max_tokens)
    
    # Add AI response
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response,
        "timestamp": timestamp
    })
    
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <p>🚀 High-Level AI ChatBot | Built with Streamlit | Made with ❤️</p>
    <p><small>Tip: Use the sidebar to customize your chat experience!</small></p>
</div>
""", unsafe_allow_html=True)