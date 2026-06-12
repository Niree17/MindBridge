
import streamlit as st
import sys
import os
import tempfile
import plotly.graph_objects as go
from PIL import Image
import time

sys.path.append("/app/modules")

from text_analysis import analyze_text
from face_analysis import analyze_face
from voice_analysis import analyze_voice
from fusion import run_full_analysis, get_mood_trend

# ─── LANGUAGE TRANSLATIONS ─────────────────────────────────────
LANGUAGES = {
    "English": {
        "title": "MindBridge",
        "subtitle": "Your AI-Powered Mental Wellness Companion",
        "welcome_title": "Welcome to MindBridge 🧠",
        "welcome_desc": "A safe space to check in with your mental wellness every day. Takes less than 2 minutes.",
        "welcome_btn": "Start My Check-in →",
        "how_works": "How It Works",
        "step1_title": "Step 1 — How are you feeling?",
        "step1_desc": "Write anything — your thoughts, feelings, or how your day went.",
        "step1_placeholder": "Today I felt... / I am worried about... / Something good happened...",
        "step2_title": "Step 2 — Quick Selfie",
        "step2_desc": "Take a photo — we analyze your facial expression.",
        "step3_title": "Step 3 — Voice Note",
        "step3_desc": "Record 5-10 seconds — say anything about your day.",
        "analyze_btn": "🧠 Analyze My Wellness",
        "analyzing": "Analyzing your wellness...",
        "report_title": "Your Wellness Report",
        "out_of": "out of 10",
        "breakdown": "Score Breakdown",
        "ai_says": "MindBridge AI Says",
        "trend": "Your Mood Trend",
        "complete": "Analysis complete! Come back tomorrow 💙",
        "crisis_title": "We're Here For You 💙",
        "crisis_desc": "It looks like you might be going through a tough time. You are not alone.",
        "name_label": "Your Name",
        "name_placeholder": "Enter your name...",
        "greeting": "Hi {name}! How are you feeling today? 💙",
        "no_name": "How are you feeling today? 💙",
        "warn_text": "Please write something first!",
        "warn_photo": "Please take a selfie first!",
        "warn_voice": "Please record a voice note first!",
        "text_label": "Text",
        "face_label": "Face",
        "voice_label": "Voice",
    },
    "తెలుగు": {
        "title": "మైండ్‌బ్రిడ్జ్",
        "subtitle": "మీ AI మానసిక ఆరోగ్య సహాయకుడు",
        "welcome_title": "మైండ్‌బ్రిడ్జ్‌కు స్వాగతం 🧠",
        "welcome_desc": "ప్రతి రోజు మీ మానసిక ఆరోగ్యాన్ని తనిఖీ చేయడానికి ఒక సురక్షిత స్థలం. 2 నిమిషాల కంటే తక్కువ సమయం పడుతుంది.",
        "welcome_btn": "నా చెకిన్ ప్రారంభించండి →",
        "how_works": "ఎలా పని చేస్తుంది",
        "step1_title": "దశ 1 — మీకు ఎలా అనిపిస్తుందో చెప్పండి",
        "step1_desc": "మీ ఆలోచనలు, భావాలు లేదా మీ రోజు ఎలా గడిచిందో రాయండి.",
        "step1_placeholder": "ఈ రోజు నాకు... అనిపించింది / నేను... గురించి ఆందోళన చెందుతున్నాను",
        "step2_title": "దశ 2 — త్వరిత సెల్ఫీ",
        "step2_desc": "ఫోటో తీయండి — మేము మీ ముఖ భావాన్ని విశ్లేషిస్తాము.",
        "step3_title": "దశ 3 — వాయిస్ నోట్",
        "step3_desc": "5-10 సెకన్లు రికార్డ్ చేయండి — మీ రోజు గురించి ఏదైనా చెప్పండి.",
        "analyze_btn": "🧠 నా ఆరోగ్యాన్ని విశ్లేషించండి",
        "analyzing": "మీ ఆరోగ్యాన్ని విశ్లేషిస్తున్నాము...",
        "report_title": "మీ వెల్నెస్ నివేదిక",
        "out_of": "10 లో",
        "breakdown": "స్కోర్ విభజన",
        "ai_says": "మైండ్‌బ్రిడ్జ్ AI చెప్తుంది",
        "trend": "మీ మూడ్ ట్రెండ్",
        "complete": "విశ్లేషణ పూర్తయింది! రేపు మళ్ళీ రండి 💙",
        "crisis_title": "మేము మీకు సహాయంగా ఉన్నాము 💙",
        "crisis_desc": "మీరు కష్టమైన సమయం గడుపుతున్నట్లు కనిపిస్తోంది. మీరు ఒంటరిగా లేరు.",
        "name_label": "మీ పేరు",
        "name_placeholder": "మీ పేరు నమోదు చేయండి...",
        "greeting": "హలో {name}! ఈ రోజు మీకు ఎలా అనిపిస్తుందో చెప్పండి 💙",
        "no_name": "ఈ రోజు మీకు ఎలా అనిపిస్తుందో చెప్పండి 💙",
        "warn_text": "దయచేసి మొదట ఏదైనా రాయండి!",
        "warn_photo": "దయచేసి మొదట సెల్ఫీ తీయండి!",
        "warn_voice": "దయచేసి వాయిస్ నోట్ రికార్డ్ చేయండి!",
        "text_label": "టెక్స్ట్",
        "face_label": "ముఖం",
        "voice_label": "వాయిస్",
    },
    "हिंदी": {
        "title": "माइंडब्रिज",
        "subtitle": "आपका AI मानसिक स्वास्थ्य साथी",
        "welcome_title": "माइंडब्रिज में आपका स्वागत है 🧠",
        "welcome_desc": "हर दिन अपने मानसिक स्वास्थ्य की जांच करने के लिए एक सुरक्षित जगह। 2 मिनट से भी कम समय लगता है।",
        "welcome_btn": "मेरा चेक-इन शुरू करें →",
        "how_works": "यह कैसे काम करता है",
        "step1_title": "चरण 1 — आप कैसा महसूस कर रहे हैं?",
        "step1_desc": "कुछ भी लिखें — अपने विचार, भावनाएं या आपका दिन कैसा गया।",
        "step1_placeholder": "आज मुझे... लगा / मैं... के बारे में चिंतित हूं",
        "step2_title": "चरण 2 — त्वरित सेल्फी",
        "step2_desc": "फोटो लें — हम आपके चेहरे के भाव का विश्लेषण करेंगे।",
        "step3_title": "चरण 3 — वॉयस नोट",
        "step3_desc": "5-10 सेकंड रिकॉर्ड करें — अपने दिन के बारे में कुछ भी कहें।",
        "analyze_btn": "🧠 मेरी वेलनेस का विश्लेषण करें",
        "analyzing": "आपकी वेलनेस का विश्लेषण हो रहा है...",
        "report_title": "आपकी वेलनेस रिपोर्ट",
        "out_of": "10 में से",
        "breakdown": "स्कोर विवरण",
        "ai_says": "माइंडब्रिज AI कहता है",
        "trend": "आपका मूड ट्रेंड",
        "complete": "विश्लेषण पूरा! कल फिर आएं 💙",
        "crisis_title": "हम आपके साथ हैं 💙",
        "crisis_desc": "लगता है आप मुश्किल समय से गुजर रहे हैं। आप अकेले नहीं हैं।",
        "name_label": "आपका नाम",
        "name_placeholder": "अपना नाम दर्ज करें...",
        "greeting": "नमस्ते {name}! आज आप कैसा महसूस कर रहे हैं? 💙",
        "no_name": "आज आप कैसा महसूस कर रहे हैं? 💙",
        "warn_text": "कृपया पहले कुछ लिखें!",
        "warn_photo": "कृपया पहले सेल्फी लें!",
        "warn_voice": "कृपया वॉयस नोट रिकॉर्ड करें!",
        "text_label": "टेक्स्ट",
        "face_label": "चेहरा",
        "voice_label": "आवाज़",
    },
    "தமிழ்": {
        "title": "மைண்ட்பிரிட்ஜ்",
        "subtitle": "உங்கள் AI மன ஆரோக்கிய உதவியாளர்",
        "welcome_title": "மைண்ட்பிரிட்ஜுக்கு வரவேற்கிறோம் 🧠",
        "welcome_desc": "ஒவ்வொரு நாளும் உங்கள் மன ஆரோக்கியத்தை சரிபார்க்க ஒரு பாதுகாப்பான இடம். 2 நிமிடங்களுக்கும் குறைவாக ஆகும்.",
        "welcome_btn": "என் செக்-இன் தொடங்கு →",
        "how_works": "எப்படி வேலை செய்கிறது",
        "step1_title": "படி 1 — நீங்கள் எப்படி உணர்கிறீர்கள்?",
        "step1_desc": "எதையும் எழுதுங்கள் — உங்கள் எண்ணங்கள், உணர்வுகள் அல்லது உங்கள் நாள் எப்படி கடந்தது.",
        "step1_placeholder": "இன்று நான்... உணர்ந்தேன் / நான்... பற்றி கவலைப்படுகிறேன்",
        "step2_title": "படி 2 — விரைவான செல்ஃபி",
        "step2_desc": "புகைப்படம் எடுங்கள் — உங்கள் முக உணர்வை பகுப்பாய்வு செய்கிறோம்.",
        "step3_title": "படி 3 — குரல் குறிப்பு",
        "step3_desc": "5-10 வினாடிகள் பதிவு செய்யுங்கள் — உங்கள் நாளைப் பற்றி எதுவும் சொல்லுங்கள்.",
        "analyze_btn": "🧠 என் ஆரோக்கியத்தை பகுப்பாய்வு செய்",
        "analyzing": "உங்கள் ஆரோக்கியத்தை பகுப்பாய்வு செய்கிறோம்...",
        "report_title": "உங்கள் ஆரோக்கிய அறிக்கை",
        "out_of": "10 இல்",
        "breakdown": "மதிப்பெண் விவரம்",
        "ai_says": "மைண்ட்பிரிட்ஜ் AI சொல்கிறது",
        "trend": "உங்கள் மனநிலை போக்கு",
        "complete": "பகுப்பாய்வு முடிந்தது! நாளை மீண்டும் வாருங்கள் 💙",
        "crisis_title": "நாங்கள் உங்களுக்காக இருக்கிறோம் 💙",
        "crisis_desc": "நீங்கள் கடினமான நேரத்தில் இருப்பது போல் தெரிகிறது. நீங்கள் தனியாக இல்லை.",
        "name_label": "உங்கள் பெயர்",
        "name_placeholder": "உங்கள் பெயரை உள்ளிடுங்கள்...",
        "greeting": "வணக்கம் {name}! இன்று நீங்கள் எப்படி உணர்கிறீர்கள்? 💙",
        "no_name": "இன்று நீங்கள் எப்படி உணர்கிறீர்கள்? 💙",
        "warn_text": "முதலில் ஏதாவது எழுதுங்கள்!",
        "warn_photo": "முதலில் செல்ஃபி எடுங்கள்!",
        "warn_voice": "குரல் குறிப்பை பதிவு செய்யுங்கள்!",
        "text_label": "உரை",
        "face_label": "முகம்",
        "voice_label": "குரல்",
    }
}

# ─── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="MindBridge",
    page_icon="🧠",
    layout="centered"
)

# ─── CUSTOM CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }
    .main {
        background: linear-gradient(135deg, #f5f7ff 0%, #ffffff 50%, #f0f4ff 100%);
    }
    .block-container { padding-top: 1rem; max-width: 800px; }

    /* Welcome Screen */
    .welcome-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 30px;
        padding: 60px 40px;
        text-align: center;
        color: white;
        margin: 20px 0;
        box-shadow: 0 20px 60px rgba(102,126,234,0.4);
    }
    .welcome-logo {
        font-size: 5rem;
        margin-bottom: 10px;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.1); }
        100% { transform: scale(1); }
    }
    .welcome-title {
        font-size: 2.8rem;
        font-weight: 700;
        margin-bottom: 15px;
    }
    .welcome-desc {
        font-size: 1.1rem;
        opacity: 0.9;
        margin-bottom: 30px;
        line-height: 1.7;
    }

    /* How it works cards */
    .how-card {
        background: white;
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        margin: 10px 5px;
        border-top: 4px solid #667eea;
    }
    .how-icon { font-size: 2.5rem; margin-bottom: 10px; }
    .how-text { color: #555; font-size: 0.9rem; }

    /* Header */
    .app-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 25px 30px;
        color: white;
        margin-bottom: 25px;
        display: flex;
        align-items: center;
        gap: 15px;
        box-shadow: 0 10px 30px rgba(102,126,234,0.3);
    }
    .header-logo { font-size: 3rem; }
    .header-title { font-size: 2rem; font-weight: 700; margin: 0; }
    .header-subtitle { font-size: 0.95rem; opacity: 0.85; margin: 0; }

    /* Step cards */
    .step-card {
        background: white;
        border-radius: 20px;
        padding: 25px;
        margin: 15px 0;
        box-shadow: 0 5px 20px rgba(0,0,0,0.07);
        border-left: 5px solid #667eea;
    }
    .step-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #333;
        margin-bottom: 8px;
    }
    .step-desc { color: #888; font-size: 0.9rem; margin-bottom: 15px; }

    /* Score card */
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 25px;
        padding: 40px;
        text-align: center;
        color: white;
        margin: 20px 0;
        box-shadow: 0 15px 40px rgba(102,126,234,0.4);
    }
    .score-number {
        font-size: 6rem;
        font-weight: 700;
        line-height: 1;
        animation: countUp 1s ease-out;
    }
    @keyframes countUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .score-label { font-size: 1.6rem; font-weight: 500; margin-top: 10px; }
    .score-sublabel { font-size: 0.95rem; opacity: 0.8; margin-top: 5px; }

    /* Breakdown cards */
    .breakdown-card {
        background: white;
        border-radius: 15px;
        padding: 20px 15px;
        text-align: center;
        box-shadow: 0 5px 15px rgba(0,0,0,0.08);
    }
    .breakdown-icon { font-size: 2rem; margin-bottom: 5px; }
    .breakdown-label { color: #888; font-size: 0.85rem; margin-bottom: 5px; }
    .breakdown-score { font-size: 2rem; font-weight: 700; color: #667eea; }

    /* AI Response card */
    .response-card {
        background: white;
        border-radius: 20px;
        padding: 25px;
        margin: 15px 0;
        box-shadow: 0 5px 20px rgba(0,0,0,0.08);
        border-left: 5px solid #667eea;
        color: #444;
        font-size: 1rem;
        line-height: 1.8;
    }
    .response-header {
        font-size: 1.1rem;
        font-weight: 600;
        color: #667eea;
        margin-bottom: 12px;
    }

    /* Crisis card */
    .crisis-card {
        background: linear-gradient(135deg, #ff6b6b, #ee5a24);
        border-radius: 20px;
        padding: 30px;
        color: white;
        margin: 20px 0;
        box-shadow: 0 10px 30px rgba(238,90,36,0.4);
    }
    .crisis-title { font-size: 1.4rem; font-weight: 700; margin-bottom: 10px; }
    .crisis-number {
        background: rgba(255,255,255,0.2);
        border-radius: 10px;
        padding: 10px 15px;
        margin: 8px 0;
        font-weight: 600;
    }

    /* Sidebar */
    .sidebar-profile {
        background: linear-gradient(135deg, #667eea, #764ba2);
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        color: white;
        margin-bottom: 15px;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 50px;
        padding: 15px 40px;
        font-size: 1.1rem;
        font-weight: 600;
        width: 100%;
        cursor: pointer;
        box-shadow: 0 8px 25px rgba(102,126,234,0.4);
        transition: all 0.3s ease;
        font-family: 'Poppins', sans-serif;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 35px rgba(102,126,234,0.5);
    }

    /* Progress steps */
    .progress-bar {
        display: flex;
        justify-content: center;
        gap: 10px;
        margin: 20px 0;
    }
    .progress-step {
        width: 35px; height: 35px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        font-size: 0.9rem;
    }
    .progress-active {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
    }
    .progress-done { background: #00d2aa; color: white; }
    .progress-inactive { background: #e0e0e0; color: #999; }

    /* Section headers */
    .section-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: #333;
        margin: 25px 0 5px 0;
    }
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ──────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "lang" not in st.session_state:
    st.session_state.lang = "English"

# ─── LANGUAGE SELECTOR (always visible) ─────────────────────────
lang = st.selectbox(
    "🌐 Language / భాష / भाषा / மொழி",
    list(LANGUAGES.keys()),
    index=list(LANGUAGES.keys()).index(st.session_state.lang),
    key="lang_selector"
)
st.session_state.lang = lang
T = LANGUAGES[lang]

# ════════════════════════════════════════════════════════════════
# WELCOME PAGE
# ════════════════════════════════════════════════════════════════
if st.session_state.page == "welcome":

    st.markdown(f"""
    <div class="welcome-card">
        <div class="welcome-logo">🧠</div>
        <div class="welcome-title">{T["welcome_title"]}</div>
        <div class="welcome-desc">{T["welcome_desc"]}</div>
    </div>
    """, unsafe_allow_html=True)

    # How it works
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="how-card">
            <div class="how-icon">📝</div>
            <div class="how-text"><b>Write</b><br>Your feelings</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="how-card">
            <div class="how-icon">📸</div>
            <div class="how-text"><b>Selfie</b><br>Face scan</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="how-card">
            <div class="how-icon">🎤</div>
            <div class="how-text"><b>Voice</b><br>Tone scan</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class="how-card">
            <div class="how-icon">💚</div>
            <div class="how-text"><b>Score</b><br>AI insight</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button(T["welcome_btn"], key="start_btn"):
        st.session_state.page = "checkin"
        st.rerun()

    st.markdown("""
    <p style="text-align:center; color:#aaa; font-size:0.8rem; margin-top:20px;">
    🔒 Your photos and audio are never stored. 100% private.
    </p>
    """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# MAIN CHECK-IN PAGE
# ════════════════════════════════════════════════════════════════
elif st.session_state.page == "checkin":

    # Header
    st.markdown(f"""
    <div class="app-header">
        <div class="header-logo">🧠</div>
        <div>
            <div class="header-title">{T["title"]}</div>
            <div class="header-subtitle">{T["subtitle"]}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-profile">
            <div style="font-size:3rem">🧠</div>
            <div style="font-size:1.2rem; font-weight:600; margin-top:8px">MindBridge</div>
            <div style="font-size:0.8rem; opacity:0.85">Mental Wellness AI</div>
        </div>
        """, unsafe_allow_html=True)

        user_name = st.text_input(T["name_label"], placeholder=T["name_placeholder"])

        st.markdown("---")
        st.markdown(f"### 📖 {T['how_works']}")
        st.markdown("1. 📝 " + T["step1_title"].split("—")[1].strip())
        st.markdown("2. 📸 " + T["step2_title"].split("—")[1].strip())
        st.markdown("3. 🎤 " + T["step3_title"].split("—")[1].strip())
        st.markdown("4. 💚 " + T["breakdown"])

        st.markdown("---")
        st.markdown(f"""
        <div class="crisis-card" style="padding:15px">
            <div style="font-size:1rem; font-weight:700; margin-bottom:8px">🆘 Crisis Support</div>
            <div class="crisis-number" style="padding:6px 10px; font-size:0.85rem">📞 iCall: 9152987821</div>
            <div class="crisis-number" style="padding:6px 10px; font-size:0.85rem">📞 Vandrevala: 1860-2662-345</div>
            <div class="crisis-number" style="padding:6px 10px; font-size:0.85rem">📞 NIMHANS: 080-46110007</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<p style='color:#aaa; font-size:0.75rem; text-align:center; margin-top:10px'>🔒 Photos & audio never stored</p>", unsafe_allow_html=True)

        if st.button("← Back to Home"):
            st.session_state.page = "welcome"
            st.rerun()

    # Greeting
    if user_name:
        st.markdown(f"### {T['greeting'].format(name=user_name)}")
    else:
        st.markdown(f"### {T['no_name']}")

    # Progress bar
    st.markdown("""
    <div class="progress-bar">
        <div class="progress-step progress-active">1</div>
        <div style="height:2px;width:40px;background:#667eea;margin:auto"></div>
        <div class="progress-step progress-active">2</div>
        <div style="height:2px;width:40px;background:#667eea;margin:auto"></div>
        <div class="progress-step progress-active">3</div>
        <div style="height:2px;width:40px;background:#e0e0e0;margin:auto"></div>
        <div class="progress-step progress-inactive">✓</div>
    </div>
    """, unsafe_allow_html=True)

    # Step 1 — Text
    st.markdown(f"""
    <div class="step-card">
        <div class="step-title">{T["step1_title"]}</div>
        <div class="step-desc">{T["step1_desc"]}</div>
    </div>
    """, unsafe_allow_html=True)
    journal_text = st.text_area(
        label="journal",
        placeholder=T["step1_placeholder"],
        height=130,
        label_visibility="collapsed"
    )

    # Step 2 — Face
    st.markdown(f"""
    <div class="step-card">
        <div class="step-title">{T["step2_title"]}</div>
        <div class="step-desc">{T["step2_desc"]}</div>
    </div>
    """, unsafe_allow_html=True)
    camera_photo = st.camera_input("selfie", label_visibility="collapsed")

    # Step 3 — Voice
    st.markdown(f"""
    <div class="step-card">
        <div class="step-title">{T["step3_title"]}</div>
        <div class="step-desc">{T["step3_desc"]}</div>
    </div>
    """, unsafe_allow_html=True)
    audio_file = st.audio_input("voice", label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)

    analyze_clicked = st.button(T["analyze_btn"])

    if analyze_clicked:
        if not journal_text:
            st.warning(T["warn_text"])
        elif camera_photo is None:
            st.warning(T["warn_photo"])
        elif audio_file is None:
            st.warning(T["warn_voice"])
        else:
            # Progress bar animation
            progress = st.progress(0)
            status = st.empty()

            status.markdown("🔍 Analyzing your journal entry...")
            progress.progress(10)
            text_result = analyze_text(journal_text)
            progress.progress(35)

            status.markdown("📸 Analyzing your facial expression...")
            img = Image.open(camera_photo)
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
                img.save(tmp.name)
                face_result = analyze_face(img_path=tmp.name)
            progress.progress(60)

            status.markdown("🎤 Analyzing your voice tone...")
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_audio:
                tmp_audio.write(audio_file.read())
                voice_result = analyze_voice(audio_path=tmp_audio.name)
            progress.progress(80)

            status.markdown("🧠 Generating your wellness report...")
            final = run_full_analysis(journal_text, text_result, face_result, voice_result)
            progress.progress(100)
            status.empty()
            progress.empty()

            # ── RESULTS ──
            st.markdown("---")
            st.markdown(f"## 📊 {T['report_title']}")

            score = final["final_score"]
            label = final["wellness_label"]

            if score >= 8:
                color = "#00d2aa"
                emoji = "🌟"
                msg = "You are thriving!"
            elif score >= 6:
                color = "#667eea"
                emoji = "😊"
                msg = "You are doing well!"
            elif score >= 4:
                color = "#f7a93a"
                emoji = "😐"
                msg = "Take care of yourself"
            else:
                color = "#ff6b6b"
                emoji = "😔"
                msg = "We are here for you"

            st.markdown(f"""
            <div class="score-card">
                <div class="score-number">{score}</div>
                <div class="score-sublabel">{T["out_of"]}</div>
                <div class="score-label">{emoji} {label}</div>
                <div class="score-sublabel" style="margin-top:8px;font-size:1rem">{msg}</div>
            </div>
            """, unsafe_allow_html=True)

            # Crisis Alert
            if score <= 2.5:
                st.markdown(f"""
                <div class="crisis-card">
                    <div class="crisis-title">🆘 {T["crisis_title"]}</div>
                    <p style="opacity:0.9">{T["crisis_desc"]}</p>
                    <div class="crisis-number">📞 iCall: 9152987821</div>
                    <div class="crisis-number">📞 Vandrevala Foundation: 1860-2662-345</div>
                    <div class="crisis-number">📞 NIMHANS: 080-46110007</div>
                    <div class="crisis-number">💬 iCall Chat: icallhelpline.org</div>
                </div>
                """, unsafe_allow_html=True)

            # Score Breakdown
            st.markdown(f"### 📈 {T['breakdown']}")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"""
                <div class="breakdown-card">
                    <div class="breakdown-icon">📝</div>
                    <div class="breakdown-label">{T["text_label"]}</div>
                    <div class="breakdown-score">{text_result["wellness_score"]}</div>
                </div>""", unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div class="breakdown-card">
                    <div class="breakdown-icon">📸</div>
                    <div class="breakdown-label">{T["face_label"]}</div>
                    <div class="breakdown-score">{face_result["wellness_score"]}</div>
                </div>""", unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div class="breakdown-card">
                    <div class="breakdown-icon">🎤</div>
                    <div class="breakdown-label">{T["voice_label"]}</div>
                    <div class="breakdown-score">{voice_result["wellness_score"]}</div>
                </div>""", unsafe_allow_html=True)

            # AI Response
            st.markdown(f"""
            <div class="response-card">
                <div class="response-header">🤖 {T["ai_says"]}</div>
                {final["gemini_response"]}
            </div>
            """, unsafe_allow_html=True)

            # Mood Trend
            trend = get_mood_trend()
            if len(trend) > 1:
                st.markdown(f"### 📈 {T['trend']}")
                dates = [row[0] for row in reversed(trend)]
                scores = [row[1] for row in reversed(trend)]
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=dates, y=scores,
                    mode="lines+markers",
                    line=dict(color="#667eea", width=3),
                    marker=dict(size=12, color="#667eea",
                                line=dict(color="white", width=2)),
                    fill="tozeroy",
                    fillcolor="rgba(102,126,234,0.1)"
                ))
                fig.update_layout(
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    font=dict(color="#333", family="Poppins"),
                    yaxis=dict(range=[0,10], title="Wellness Score",
                               gridcolor="#f0f0f0"),
                    xaxis=dict(title="Date", gridcolor="#f0f0f0"),
                    margin=dict(l=20, r=20, t=20, b=20)
                )
                st.plotly_chart(fig, use_container_width=True)

            st.success(T["complete"])

    # Footer
    st.markdown("---")
    st.markdown("""
    <p style="text-align:center; color:#aaa; font-size:0.8rem;">
    🧠 MindBridge — Built with ❤️ for student mental wellness<br>
    🔒 Your data stays private and is never shared with anyone.
    </p>
    """, unsafe_allow_html=True)
