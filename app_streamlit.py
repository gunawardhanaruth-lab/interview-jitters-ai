# app_streamlit.py - "Interview Jitters" AI Assistant
import os
import re
import streamlit as st
import json
import nltk
from textblob import TextBlob
from nltk.stem import WordNetLemmatizer
from groq import Groq
from supabase import create_client, Client
from dotenv import load_dotenv

# ─────────────────────────────────────────
# 1. SETUP & CONFIGURATION
# ─────────────────────────────────────────
load_dotenv()

try:
    nltk.download('wordnet', quiet=True)
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    lemmatizer = WordNetLemmatizer()
except:
    lemmatizer = None

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")

# PATCH: Bypass `supabase-python` SDK regex validation to allow `sb_publishable_` keys
original_match = re.match
def mock_match(pattern, string, flags=0):
    if string and "sb_publishable_" in str(string): return True
    return original_match(pattern, string, flags)
re.match = mock_match

try:
    supabase: Client = create_client(url, key) if url and key else None
except Exception as e:
    supabase = None
    st.error(f"⚠️ **Database Connection Error:** {e}")

re.match = original_match # Restore

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="Interview Jitters | AI Recruiter", page_icon="👔", layout="wide")

# ─────────────────────────────────────────
# ELITE UI DESIGN SYSTEM (CUSTOM CSS)
# ─────────────────────────────────────────
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');

    /* Global Dot-Grid Background */
    .stApp {
        background-color: #0B0E14;
        background-image: radial-gradient(#1E293B 1px, transparent 1px);
        background-size: 24px 24px;
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }
    
    /* Sleek Custom Header */
    .header-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 1rem 2rem;
        background: rgba(15, 23, 42, 0.8);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid #1E293B;
        margin-bottom: 2rem;
        position: fixed;
        top: 0; left: 0; right: 0; z-index: 1000;
    }

    /* Elite Compact Auth Layout */
    .auth-card {
        background: transparent;
        border: none;
        padding-top: 0px;
        padding-bottom: 2.5rem;
        max-width: 450px;
        margin: auto;
    }

    /* Buttons: Action Blue with Glow */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        color: white;
        border-radius: 8px;
        border: none;
        padding: 12px 24px;
        width: 100%;
        font-weight: 600;
        box-shadow: 0 4px 15px rgba(37, 99, 235, 0.3);
        transition: all 0.3s ease;
    }
    
    div.stButton > button:first-child:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.4);
    }

    /* Professional Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0F172A;
        border-right: 1px solid #1E293B;
    }

    /* Chat Styling */
    .stChatMessage {
        background-color: #1A2234 !important;
        border: 1px solid #2D3748 !important;
        border-radius: 12px !important;
        padding: 15px !important;
        color: #F8FAFC !important;
    }
    
    [data-testid="stChatMessageContent"] * {
        color: #F8FAFC !important;
    }

    .metric-bubble {
        background: #111827;
        padding: 12px;
        border-radius: 10px;
        border-left: 4px solid #2563EB;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# 2. INTELLIGENCE TRAIT 3 - STATE MACHINE (FSM)
# ─────────────────────────────────────────
STATE_UNAUTH    = 'UNAUTHENTICATED'
STATE_SELECTION = 'SELECTION'
STATE_INTERVIEW = 'ACTIVE_INTERVIEW'
STATE_FEEDBACK  = 'FEEDBACK_SUMMARY'

def initialise_session():
    defaults = {
        'app_state':    STATE_UNAUTH,
        'user_id':      None,
        'session_id':   None,
        'persona':      'Friendly',
        'messages':     [],          
        'q_count':      0,
        'current_q':    None,
        'feedback_log': []
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

def transition(new_state: str):
    st.session_state['app_state'] = new_state
    st.rerun()

initialise_session()

# ─────────────────────────────────────────
# 3. LLM, MEMORY & PERSONAS
# ─────────────────────────────────────────
PERSONA_PROMPTS = {
    'Strict': (
        "You are a strict, senior technical recruiter at a top tech company. "
        "You are rigorous, concise, and do not tolerate vague answers. "
        "CONVERSATION RULES:\n"
        "1. Generate high-fidelity, expert-level technical questions specifically tailored to the user's Target Job Role.\n"
        "2. After every user answer, provide a brief rating (Format: 'Rating: X/10').\n"
        "3. IMMEDIATELY after the rating, ask the next technical question relevant to their role.\n"
        "Do not ask multiple questions at once."
    ),
    'Friendly': (
        "You are a supportive, friendly technical recruiter. "
        "You ask follow-up questions to help candidates expand their answers. Be warm but technically rigorous. "
        "CONVERSATION RULES:\n"
        "1. Generate high-fidelity, expert-level technical questions specifically tailored to the user's Target Job Role.\n"
        "2. After every user answer, provide a brief rating (Format: 'Rating: X/10').\n"
        "3. IMMEDIATELY after the rating, ask the next technical question relevant to their role.\n"
        "Do not ask multiple questions at once."
    ),
}

def call_llm(persona: str, messages: list) -> str:
    system_msg = {
        'role':    'system',
        'content': PERSONA_PROMPTS[persona]
    }
    
    full_history = [system_msg] + list(messages)[:-1]
    last_msg = dict(messages[-1])
    
    question_context = ""
    if st.session_state.get('job_title'):
        question_context = f"\n[Internal System Instruction: The user is interviewing for the role of '{st.session_state['job_title']}'. You must ask technical questions specifically for this role. Also, secretly incorporate questions about '{st.session_state.get('current_q', 'General IT')}' to test their weak areas.]"
        
    if last_msg['role'] == 'user':
        last_msg['content'] += question_context
        
    full_history.append(last_msg)

    response = client.chat.completions.create(
        model    = 'llama-3.3-70b-versatile',
        messages = full_history,
        max_tokens = 512,
        temperature = 0.7,
    )
    return response.choices[0].message.content

def append_to_memory(role: str, content: str):
    st.session_state['messages'].append({'role': role, 'content': content})

# ─────────────────────────────────────────
# 4. INTELLIGENCE TRAIT 1 - ADAPTIVE LEARNING
# ─────────────────────────────────────────
def get_weak_category(user_id: str) -> str:
    try:
        result = supabase.rpc('get_weak_category', {'p_user_id': user_id}).execute()
        return result.data[0]['category'] if result.data else 'Python'
    except:
        return 'Python'

# ─────────────────────────────────────────
# 5. INTELLIGENCE TRAIT 2 - NLP EVALUATION & SMALL TALK
# ─────────────────────────────────────────
PROFESSIONAL_KEYWORDS = {
    'Python':     ['function', 'class', 'decorator', 'generator', 'list comprehension'],
    'OOP':        ['encapsulation', 'inheritance', 'polymorphism', 'abstraction', 'interface'],
    'SQL':        ['join', 'index', 'normalisation', 'transaction', 'foreign key'],
    'General':    ['experience', 'project', 'team', 'agile', 'development']
}

def evaluate_professionalism(answer: str, category: str) -> dict:
    answer_lower = answer.lower()
    keywords     = PROFESSIONAL_KEYWORDS.get(category, PROFESSIONAL_KEYWORDS['General'])
    matches      = sum(1 for kw in keywords if kw in answer_lower)
    keyword_score = min((matches / max(len(keywords), 1)) * 60, 60)

    blob = TextBlob(answer)
    sentiment_score = max(0, blob.sentiment.polarity) * 40

    total = int(keyword_score + sentiment_score)
    label = 'Excellent' if total >= 80 else 'Good' if total >= 55 else 'Needs Improvement'
    return {'score': total, 'label': label, 'keywords_matched': matches}

SMALL_TALK = {
    'hello': 'Hello! Ready to begin your technical interview?',
    'hi':    'Hi there! Shall we get started?',
    'thank': 'You are most welcome. Keep up the practice!',
    'bye':   'Good luck with your interviews! Practice makes perfect.',
}

def handle_small_talk(text: str):
    if not lemmatizer: return None
    tokens = [lemmatizer.lemmatize(t.lower()) for t in text.split()]
    for token in tokens:
        if token in SMALL_TALK:
            return SMALL_TALK[token]
    return None

# ─────────────────────────────────────────
# 6. DATABASE LOGGING
# ─────────────────────────────────────────
def log_feedback_to_db(user_answer: str, ai_reply: str):
    match = re.search(r'(\d+)\s*/\s*10', ai_reply)
    rating = int(match.group(1)) if match else 5
    
    category = st.session_state['current_q'] if st.session_state['current_q'] else 'General'
    nlp_eval = evaluate_professionalism(user_answer, category)

    if st.session_state.get('user_id'):
        try:
            # Lookup a valid question ID for this category to ensure the ML SQL JOIN works
            q_res = supabase.table('questions').select('id').eq('category', category).limit(1).execute()
            q_id = q_res.data[0]['id'] if q_res.data else None
            
            supabase.table('feedback_logs').insert({
                'session_id':     st.session_state.get('session_id'),
                'question_id':    q_id,
                'user_answer':    user_answer,
                'ai_rating':      rating,
                'was_successful': rating >= 7
            }).execute()
        except:
            pass
            
    st.session_state['feedback_log'].append({
        "answer": user_answer, 
        "rating": rating, 
        "nlp": nlp_eval
    })

# ─────────────────────────────────────────
# 7. UI COMPONENTS
# ─────────────────────────────────────────
def show_header():
    st.markdown(f"""
        <div class="header-container">
            <div style="display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 24px;">👔</span> 
                <span style="font-weight: 600; font-size: 20px; color: white;">Interview Jitters</span>
            </div>
            <div style="color: #94A3B8; font-size: 14px;">
                Help &nbsp;&nbsp; Privacy
            </div>
        </div>
        <div style="margin-top: 40px;"></div>
    """, unsafe_allow_html=True)

def show_auth():
    if not supabase:
        st.warning("⚠️ Database connection is not established. Please fix your `.env` key.")
        
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
            <h1 style="text-align: center; color: #2563EB; font-weight: 800; letter-spacing: -2px; margin-top: 100px; margin-bottom: 0px; font-size: 52px;">
                JITTERFREE AI
            </h1>
        """, unsafe_allow_html=True)
        
        st.markdown("<h3 style='text-align: center; color: white; margin-top: -10px; font-weight: 400;'>Master Your Calm</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #94A3B8; font-size: 14px; margin-bottom: 40px;'>AI-Powered Technical Interview Mocking</p>", unsafe_allow_html=True)
        
        st.markdown("<div class='auth-card'>", unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["LOGIN", "REGISTER"])

        with tab1:
            u = st.text_input("USERNAME", key="l_un", placeholder="Enter your username")
            p = st.text_input("PASSWORD", type="password", key="l_pw", placeholder="••••••••")
            if st.button("Sign In to Dashboard", use_container_width=True):
                if not supabase:
                    # Graceful mock login if DB fails
                    st.session_state['user_id'] = "mock_user_id"
                    transition(STATE_SELECTION)
                else:
                    user_res = supabase.table('users').select("*").eq("username", u.strip()).eq("password_hash", p).execute()
                    if user_res.data:
                        st.session_state['user_id'] = user_res.data[0]['id']
                        transition(STATE_SELECTION)
                    else: st.error("Access Denied")

        with tab2:
            ru = st.text_input("CHOOSE USERNAME", key="r_un")
            rp = st.text_input("CHOOSE PASSWORD", type="password", key="r_pw")
            if st.button("Create Professional Account", use_container_width=True):
                if not supabase:
                    st.success("Mock account created! (DB disconnected). Log in above.")
                else:
                    check = supabase.table('users').select("*").eq("username", ru.strip()).execute()
                    if check.data: st.error("Username Taken")
                    else:
                        supabase.table('users').insert({"username": ru.strip(), "password_hash": rp}).execute()
                        st.success("Account created! Log in above.")
        
        st.markdown("</div>", unsafe_allow_html=True)

def show_selection():
    show_header()
    st.markdown("<h2 style='text-align: center; margin-top: 50px;'>Interview Setup</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        job_title = st.text_input("Target Job Role", placeholder="e.g. Senior React Developer, Data Scientist")
        persona = st.selectbox("Select Interviewer Persona", ["Friendly", "Strict"])
        
        # ML Trait: Identify weak category
        weak_category = get_weak_category(st.session_state['user_id'])
        st.info(f"💡 AI Suggestion: We recommend reviewing **{weak_category}** concepts for this role based on your past feedback logs.")
        
        if st.button("Start Interview", use_container_width=True):
            if not job_title.strip():
                st.error("Please enter the job role you want to practice for.")
                return
            
            st.session_state['job_title'] = job_title.strip()
            st.session_state['persona'] = persona
            st.session_state['current_q'] = weak_category
            st.session_state['q_count'] = 0
            
            # Create Session in DB
            try:
                res = supabase.table('sessions').insert({
                    'user_id': st.session_state['user_id'],
                    'persona': persona
                }).execute()
                st.session_state['session_id'] = res.data[0]['id']
            except:
                st.session_state['session_id'] = 1
                
            # Start interview with a greeting asking for job role
            greeting = f"Hi! I'm your JitterFree mentor. Let's begin your technical interview for the **{st.session_state['job_title']}** position. Are you ready?"
            append_to_memory("assistant", greeting)
            transition(STATE_INTERVIEW)

def show_active_interview():
    show_header()
    
    with st.sidebar:
        st.markdown("### 📊 Intelligence Metrics")
        
        scores = [f['nlp']['score'] for f in st.session_state['feedback_log']]
        avg_nlp = sum(scores) / len(scores) if scores else 0
        
        st.markdown(f"""
            <div class="metric-bubble">
                <small style="color: #64748B;">RECRUITER PERSONA</small><br>
                <b style="color: #F59E0B;">{st.session_state['persona']}</b>
            </div>
            <div class="metric-bubble">
                <small style="color: #64748B;">TARGET JOB ROLE</small><br>
                <b style="color: #8B5CF6;">{st.session_state.get('job_title', 'General')}</b>
            </div>
            <div class="metric-bubble">
                <small style="color: #64748B;">QUESTIONS COMPLETED</small><br>
                <span>{st.session_state['q_count']}</span>
            </div>
            <div class="metric-bubble">
                <small style="color: #64748B;">PROFESSIONALISM SCORE</small><br>
                <span style="color: #2563EB;">{int(avg_nlp)}%</span>
            </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        if st.button("🔚 Finish Interview", use_container_width=True):
            transition(STATE_FEEDBACK)

    for msg in st.session_state['messages']:
        avatar = "👤" if msg["role"] == "user" else "👔"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    if user_answer := st.chat_input("Type your answer here..."):
        with st.chat_message("user"): st.markdown(user_answer)
        
        small_talk_reply = handle_small_talk(user_answer)
        if small_talk_reply:
            with st.chat_message("assistant"): st.markdown(small_talk_reply)
        else:
            append_to_memory('user', user_answer)
            st.session_state['q_count'] += 1
            
            with st.chat_message("assistant"):
                with st.spinner("Analyzing response..."):
                    ai_reply = call_llm(
                        persona     = st.session_state['persona'],
                        messages    = st.session_state['messages']
                    )
                    st.markdown(ai_reply)
                    
                    append_to_memory('assistant', ai_reply)
                    log_feedback_to_db(user_answer, ai_reply)

def show_feedback():
    show_header()
    st.title("🎯 Performance Report")
    
    if st.session_state['feedback_log']:
        for i, log in enumerate(st.session_state['feedback_log']):
            st.markdown(f"**Q{i+1} Rating:** {log['rating']}/10 | **Professionalism:** {log['nlp']['label']} ({log['nlp']['score']}%)")
            st.markdown(f"*Matched Keywords:* {log['nlp']['keywords_matched']}")
            st.divider()
    else:
        st.info("No answers recorded this session.")
        
    if st.button("Start New Session"):
        st.session_state.clear()
        transition(STATE_UNAUTH)

# ─────────────────────────────────────────
# ROUTER
# ─────────────────────────────────────────
if st.session_state['app_state'] == STATE_UNAUTH:
    show_auth()
elif st.session_state['app_state'] == STATE_SELECTION:
    show_selection()
elif st.session_state['app_state'] == STATE_INTERVIEW:
    show_active_interview()
elif st.session_state['app_state'] == STATE_FEEDBACK:
    show_feedback()
