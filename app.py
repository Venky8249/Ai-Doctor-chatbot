import streamlit as st
import google.generativeai as genai
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import time
import re

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Medical Assistant Chat",
    page_icon="💬",
    layout="centered"
)

# --- CSS for Modern Chat UI ---
def load_css():
    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&display=swap');
        body { font-family: 'Poppins', sans-serif; background-color: #121212; color: #FFFFFF; }
        [data-testid="stAppViewContainer"] { background-color: #121212; }
        .stChatMessage { background-color: #1E1E1E; border-radius: 15px; margin-bottom: 10px; border: 1px solid #333; }
        h1 { color: #10B981; text-align: center; }
        .stChatInputContainer { padding-bottom: 2rem; }
        /* Sidebar Styling */
        [data-testid="stSidebar"] { background-color: #1E1E1E; }
    </style>
    """, unsafe_allow_html=True)

# --- API Configuration ---
try:
    # Attempting to get key from secrets or a local file
    #api_key = st.secrets.get("api_key") 
    api_key="AIzaSyDhE80MbrmXUWxjXMs8VY91AGTNVUWjQQo" # IGNORE --- For local testing, replace with your actual API key or use Streamlit secrets
    genai.configure(api_key=api_key)
except Exception:
    st.error("API Key not found. Please configure it in Streamlit secrets.")
    st.stop()

# --- Model Setup ---
system_instruction = (
    "You are a highly skilled AI Medical Assistant. Your goal is to provide helpful, "
    "accurate, and empathetic medical information and precautions based on user symptoms. "
    "Always include the disclaimer: 'Consult with a professional doctor before making medical decisions.' "
    "Keep responses structured with bullet points for readability."
)

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash", # Updated to current stable version
    system_instruction=system_instruction
)

# --- Session State Management ---
if "chat_session" not in st.session_state:
    st.session_state.chat_session = model.start_chat(history=[])

if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Helper Functions ---
def speak_text(text, lang, tld):
    try:
        # Clean text for translation/TTS (remove markdown symbols)
        clean_text = re.sub(r'[*#]', '', text)
        translated = GoogleTranslator(source='auto', target=lang).translate(clean_text)
        
        os.makedirs("temp", exist_ok=True)
        file_path = f"temp/speech_{int(time.time())}.mp3"
        tts = gTTS(translated, lang=lang, tld=tld, slow=False)
        tts.save(file_path)
        return file_path
    except Exception as e:
        return None

# --- UI Layout ---
load_css()

with st.sidebar:
    st.header("Settings")
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.chat_session = model.start_chat(history=[])
        st.rerun()
    
    languages = {"English": "en", "Hindi": "hi", "Bengali": "bn", "Spanish": "es"}
    accents = {"Default": "com", "India": "co.in", "UK": "co.uk"}
    
    out_lang = st.selectbox("Response Language", list(languages.keys()))
    accent_choice = st.selectbox("Voice Accent", list(accents.keys()))
    
    st.markdown("---")
    st.info("This AI provides information, not a formal diagnosis.")

st.title("🩺 AI Medical Chatbot")

# --- Display Chat History ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "audio" in message:
            st.audio(message["audio"], format="audio/mp3")

# --- Chat Input Logic ---
if prompt := st.chat_input("Describe your symptoms (e.g., 'I have a persistent cough and fever')"):
    
    # 1. Display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generate AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.chat_session.send_message(prompt)
            full_response = response.text
            
            # Generate Audio
            audio_path = speak_text(full_response, languages[out_lang], accents[accent_choice])
            
            st.markdown(full_response)
            if audio_path:
                st.audio(audio_path, format="audio/mp3")
            
            # Store in history
            st.session_state.messages.append({
                "role": "assistant", 
                "content": full_response,
                "audio": audio_path
            })