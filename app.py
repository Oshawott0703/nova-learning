import streamlit as st
from supabase import create_client
import random
from datetime import date, timedelta

st.set_page_config(page_title="NOVA | Learn without limits", page_icon="nova-icon.svg", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{
  --nova-bg:#0b0d12;--nova-surface:#11151c;--nova-raised:#171c25;
  --nova-line:#262d39;--nova-text:#f2f4f8;--nova-muted:#9aa4b2;
  --nova-violet:#9a86ff;--nova-cyan:#75dce5;
}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--nova-text)}
.stApp{background:var(--nova-bg)}
[data-testid="stHeader"]{background:rgba(11,13,18,.92)}
[data-testid="stSidebar"]{background:#0e1117;border-right:1px solid var(--nova-line)}
[data-testid="stSidebar"]>div:first-child{padding-top:1.35rem}
h1,h2,h3,h4,.brand{font-family:'Manrope',sans-serif;letter-spacing:-.035em}
h1{font-size:2.45rem;font-weight:700;line-height:1.12;margin:.25rem 0 .65rem}
h2{font-size:1.55rem;font-weight:700}
h3{font-size:1.12rem;font-weight:700}
p{line-height:1.65}
.muted,.small-note{color:var(--nova-muted)}
.small-note{font-size:.8rem}
.eyebrow{color:var(--nova-cyan);font-size:.68rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.brand{font-size:1.35rem;font-weight:800;letter-spacing:.12em;color:#fff}
.brand span{color:var(--nova-violet)}
.hero{padding:2.1rem 2.25rem;border:1px solid #303746;border-radius:14px;background:linear-gradient(110deg,#171b29 0%,#11151c 72%);margin:.4rem 0 2rem}
.panel{background:var(--nova-surface);border:1px solid var(--nova-line);border-radius:12px;padding:1.35rem;height:100%}
.metric{font-family:'Manrope',sans-serif;font-size:1.85rem;font-weight:800;letter-spacing:-.04em}
div.stButton>button{border-radius:8px;border:1px solid #7565c9;background:#7565c9;color:#fff;font-weight:600;min-height:2.7rem;transition:background .15s ease,border-color .15s ease}
div.stButton>button:hover{border-color:var(--nova-violet);background:#8876e8;color:#fff}
div.stButton>button:focus{box-shadow:0 0 0 2px rgba(154,134,255,.25)}
.stSelectbox>div>div,.stTextInput>div>div,.stTextArea textarea{background:var(--nova-surface)!important;border-color:var(--nova-line)!important;color:var(--nova-text)!important;border-radius:8px!important}
[data-testid="stMetric"]{background:transparent;border:0;padding:.4rem 0}
[data-testid="stMetricValue"]{font-family:'Manrope',sans-serif;font-weight:800;letter-spacing:-.04em}
[data-testid="stMetricLabel"]{color:var(--nova-muted)}
[data-testid="stExpander"]{border:1px solid var(--nova-line);border-radius:10px;background:var(--nova-surface)}
[data-testid="stChatMessage"]{background:var(--nova-surface);border:1px solid var(--nova-line);border-radius:12px}
hr{border-color:var(--nova-line);margin:1.6rem 0}
section[data-testid="stSidebar"] .stRadio label{padding:.42rem .55rem;border-radius:7px;font-size:.91rem}
section[data-testid="stSidebar"] .stRadio label:hover{background:#1a202b}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{line-height:1.45}
.stProgress>div>div>div>div{background:var(--nova-violet)}
</style>
""", unsafe_allow_html=True)

ASSESSMENTS = ["JMSS", "NAPLAN", "Selective school exams", "Academic scholarships", "ICAS", "VHAP", "University entrance preparation", "Other school entrance examinations"]
QUESTIONS = {
    "JMSS": [
        {"topic":"Mathematical reasoning","q":"A bacteria culture contains 1,000 bacteria and doubles every hour. How many bacteria will there be after 3 hours?","choices":["3,000","4,000","8,000","9,000"],"answer":"8,000","why":"The amount doubles three times: 1,000 → 2,000 → 4,000 → 8,000."},
        {"topic":"Scientific reasoning","q":"A student changes the amount of light reaching a plant and measures its growth. What is the independent variable?","choices":["Plant growth","Amount of light","Type of ruler","Number of leaves"],"answer":"Amount of light","why":"The independent variable is the factor deliberately changed: the amount of light."},
        {"topic":"Logical reasoning","q":"All glips are round. Some round objects are blue. Which statement must be true?","choices":["All glips are blue","Some glips are blue","All glips are round","No glips are blue"],"answer":"All glips are round","why":"This is directly stated in the first premise. The information does not tell us whether any glips are blue."}
    ],
    "NAPLAN": [
        {"topic":"Numeracy","q":"A book costs $12. A student buys 3 books. What is the total cost?","choices":["$24","$30","$36","$42"],"answer":"$36","why":"12 × 3 = 36, so the total is $36."},
        {"topic":"Numeracy","q":"Which fraction is equivalent to 0.5?","choices":["1/4","1/2","1/3","3/4"],"answer":"1/2","why":"One half is equal to 0.5 or 50%."}
    ],
    "Selective school exams": [
        {"topic":"Numerical reasoning","q":"A sequence is 4, 7, 10, 13, __. What is the next number?","choices":["14","15","16","17"],"answer":"16","why":"Each term increases by 3, so 13 + 3 = 16."}
    ],
    "Academic scholarships": [
        {"topic":"Problem solving","q":"A club has 24 members. One quarter are absent. How many attend?","choices":["6","12","18","20"],"answer":"18","why":"One quarter of 24 is 6 absent, leaving 24 − 6 = 18."}
    ],
    "ICAS": [
        {"topic":"Mathematics","q":"What is 15% of 200?","choices":["15","20","30","45"],"answer":"30","why":"10% of 200 is 20 and 5% is 10; together they make 30."}
    ],
    "VHAP": [
        {"topic":"Critical thinking","q":"A claim is supported by several carefully collected observations. What is the strongest next step?","choices":["Ignore conflicting evidence","Check whether the method was reliable","Assume the claim is always true","Stop collecting information"],"answer":"Check whether the method was reliable","why":"Reliable methods and evidence quality help determine how strongly observations support a claim."}
    ],
    "University entrance preparation": [
        {"topic":"Quantitative reasoning","q":"If 5x = 35, what is x?","choices":["5","6","7","8"],"answer":"7","why":"Divide both sides by 5: x = 35 ÷ 5 = 7."}
    ],
    "Other school entrance examinations": [
        {"topic":"Reasoning","q":"Which word does not belong: triangle, square, circle, cube?","choices":["Triangle","Square","Circle","Cube"],"answer":"Cube","why":"A cube is a three-dimensional solid; the others are two-dimensional shapes."}
    ]
}


LESSONS = {
    "Fractions: the essentials": {
        "subject": "Mathematics",
        "level": "Foundations",
        "goals": ["Understand numerator and denominator", "Recognise equivalent fractions", "Find a fraction of a quantity"],
        "sections": [
            ("1. What is a fraction?", "A fraction represents equal parts of a whole. The denominator (bottom number) tells you how many equal parts make the whole. The numerator (top number) tells you how many of those parts are being considered."),
            ("2. Equivalent fractions", "Fractions can look different but represent the same value. For example, 1/2 and 2/4 are equivalent because both represent half. Multiply or divide the numerator and denominator by the same non-zero number to create an equivalent fraction."),
            ("3. Finding a fraction of an amount", "To find 1/4 of 20, divide 20 by 4 to get 5. For 3/4 of 20, find one quarter (5) and multiply by 3: the answer is 15.")
        ],
        "example": "A pizza is cut into 8 equal slices. If you eat 3 slices, you have eaten 3/8 of the pizza.",
        "quiz": [
            {"q":"In the fraction 5/9, what does the 9 represent?","choices":["The number of parts selected","The total number of equal parts","The number of whole pizzas","The answer to a multiplication"],"answer":"The total number of equal parts","why":"The denominator is the bottom number. It tells you the total number of equal parts."},
            {"q":"Which fraction is equivalent to 1/2?","choices":["2/3","2/4","3/5","1/4"],"answer":"2/4","why":"Multiply the numerator and denominator of 1/2 by 2 to get 2/4."},
            {"q":"What is 1/5 of 30?","choices":["5","6","10","15"],"answer":"6","why":"Divide 30 by 5. The result is 6."}
        ]
    },
    "Photosynthesis: how plants make food": {
        "subject": "Science",
        "level": "Foundations",
        "goals": ["Describe photosynthesis", "Identify the materials plants use", "Explain why light matters"],
        "sections": [
            ("1. What is photosynthesis?", "Photosynthesis is the process plants use to make glucose, a type of sugar that stores chemical energy. It mainly takes place in the leaves, inside structures called chloroplasts."),
            ("2. What do plants need?", "Plants use light energy, water and carbon dioxide. Water is absorbed by the roots and travels through the plant. Carbon dioxide enters the leaves from the air."),
            ("3. What is produced?", "Photosynthesis produces glucose and oxygen. Plants use glucose for energy and growth, while oxygen is released into the air.")
        ],
        "example": "A useful word equation is: carbon dioxide + water —(light energy)→ glucose + oxygen.",
        "quiz": [
            {"q":"Which gas do plants take in for photosynthesis?","choices":["Oxygen","Carbon dioxide","Nitrogen","Hydrogen"],"answer":"Carbon dioxide","why":"Plants take in carbon dioxide from the air and use it with water and light energy."},
            {"q":"Where does photosynthesis mainly take place?","choices":["Chloroplasts","Roots","Flowers only","Soil"],"answer":"Chloroplasts","why":"Chloroplasts contain chlorophyll and are the main structures where photosynthesis occurs."},
            {"q":"Which substance is released during photosynthesis?","choices":["Carbon dioxide","Oxygen","Salt","Nitrogen"],"answer":"Oxygen","why":"Oxygen is produced during photosynthesis and released by the plant."}
        ]
    },
    "English: building strong paragraphs": {
        "subject": "English",
        "level": "Foundations",
        "goals": ["Write a clear topic sentence", "Support ideas with evidence", "Explain how evidence supports a point"],
        "sections": [
            ("1. Start with a clear point", "A strong paragraph usually begins with a topic sentence. This sentence tells the reader the main idea that the paragraph will develop."),
            ("2. Add supporting evidence", "Support your point with a relevant example, fact, quotation or detail. Choose evidence that directly relates to your topic sentence."),
            ("3. Explain the evidence", "Do not leave evidence unexplained. Add sentences showing what the evidence means and how it supports your main point. Finish with a linking sentence when it helps the flow.")
        ],
        "example": "Topic sentence: School gardens can support learning. Evidence: Students can observe how plants grow. Explanation: This gives students a practical way to connect science ideas with real examples.",
        "quiz": [
            {"q":"What is the main job of a topic sentence?","choices":["Introduce the paragraph's main idea","List every source","Finish the whole essay","Add an unrelated detail"],"answer":"Introduce the paragraph's main idea","why":"The topic sentence tells the reader what the paragraph will mainly discuss."},
            {"q":"After including evidence, what should a writer usually do?","choices":["Change the topic","Explain how it supports the point","Repeat it without comment","Remove the topic sentence"],"answer":"Explain how it supports the point","why":"Explanation connects the evidence to the paragraph's main idea."},
            {"q":"Which evidence is strongest for a paragraph about plant growth?","choices":["A fact about plant growth","A story about a football match","A random opinion about music","A description of a car"],"answer":"A fact about plant growth","why":"Relevant evidence directly supports the paragraph's topic."}
        ]
    }
}

if "page" not in st.session_state: st.session_state.page = "Dashboard"
if "exam_index" not in st.session_state: st.session_state.exam_index = 0
if "exam_score" not in st.session_state: st.session_state.exam_score = 0
if "exam_answers" not in st.session_state: st.session_state.exam_answers = []
if "exam_active" not in st.session_state: st.session_state.exam_active = False
if "tutor_messages" not in st.session_state: st.session_state.tutor_messages = []
if "completed_lessons" not in st.session_state: st.session_state.completed_lessons = []
if "lesson_quiz_results" not in st.session_state: st.session_state.lesson_quiz_results = {}
if "quiz_history" not in st.session_state: st.session_state.quiz_history = []
if "exam_history" not in st.session_state: st.session_state.exam_history = []
if "xp" not in st.session_state: st.session_state.xp = 0
if "activity_dates" not in st.session_state: st.session_state.activity_dates = []
if "profile_name" not in st.session_state: st.session_state.profile_name = "Learner"
if "exam_recorded" not in st.session_state: st.session_state.exam_recorded = False
if "auth_screen" not in st.session_state: st.session_state.auth_screen = False

def record_activity():
    today = date.today().isoformat()
    if today not in st.session_state.activity_dates:
        st.session_state.activity_dates.append(today)

def current_streak():
    days = set(st.session_state.activity_dates)
    today = date.today()
    check = today if today.isoformat() in days else today - timedelta(days=1)
    streak = 0
    while check.isoformat() in days:
        streak += 1
        check -= timedelta(days=1)
    return streak

def learner_level(xp):
    return (xp // 100) + 1


# --- Supabase account and permanent progress connection ---
SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
supabase = None
supabase_error = None

try:
    if SUPABASE_URL and SUPABASE_KEY:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as exc:
    supabase_error = str(exc)

if "auth_access_token" not in st.session_state: st.session_state.auth_access_token = None
if "auth_refresh_token" not in st.session_state: st.session_state.auth_refresh_token = None
if "auth_user_id" not in st.session_state: st.session_state.auth_user_id = None
if "auth_email" not in st.session_state: st.session_state.auth_email = None
if "progress_loaded_user" not in st.session_state: st.session_state.progress_loaded_user = None

def set_auth_session(auth_response):
    session = getattr(auth_response, "session", None)
    user = getattr(auth_response, "user", None)
    if session and user:
        st.session_state.auth_access_token = session.access_token
        st.session_state.auth_refresh_token = session.refresh_token
        st.session_state.auth_user_id = user.id
        st.session_state.auth_email = user.email
        st.session_state.auth_screen = False
        return True
    return False

# Restore the signed-in Supabase session for this Streamlit browser session.
if supabase and st.session_state.auth_access_token and st.session_state.auth_refresh_token:
    try:
        restored = supabase.auth.set_session(
            st.session_state.auth_access_token,
            st.session_state.auth_refresh_token
        )
        restored_session = getattr(restored, "session", None)
        restored_user = getattr(restored, "user", None)
        if restored_session:
            st.session_state.auth_access_token = restored_session.access_token
            st.session_state.auth_refresh_token = restored_session.refresh_token
        if restored_user:
            st.session_state.auth_user_id = restored_user.id
            st.session_state.auth_email = restored_user.email
    except Exception:
        st.session_state.auth_access_token = None
        st.session_state.auth_refresh_token = None
        st.session_state.auth_user_id = None
        st.session_state.auth_email = None
        st.session_state.progress_loaded_user = None
def save_learner_progress():
    if not supabase or not st.session_state.get("auth_user_id"):
        return
    progress = {
        "completed_lessons": st.session_state.get("completed_lessons", []),
        "lesson_quiz_results": st.session_state.get("lesson_quiz_results", {}),
        "quiz_history": st.session_state.get("quiz_history", []),
        "exam_history": st.session_state.get("exam_history", []),
        "xp": st.session_state.get("xp", 0),
        "activity_dates": st.session_state.get("activity_dates", []),
    }
    try:
        supabase.table("learner_progress").upsert({
            "user_id": st.session_state.auth_user_id,
            "profile_name": st.session_state.get("profile_name", "Learner"),
            "progress": progress,
            "updated_at": date.today().isoformat()
        }, on_conflict="user_id").execute()
    except Exception as exc:
        st.warning(f"Progress could not be saved right now. Your current session is still available. Details: {exc}")

def load_learner_progress():
    user_id = st.session_state.get("auth_user_id")
    if not supabase or not user_id or st.session_state.progress_loaded_user == user_id:
        return
    try:
        result = supabase.table("learner_progress").select(
            "profile_name,progress"
        ).eq("user_id", user_id).maybe_single().execute()
        row = result.data
        if row:
            saved = row.get("progress") or {}
            st.session_state.profile_name = row.get("profile_name") or st.session_state.profile_name
            st.session_state.completed_lessons = saved.get("completed_lessons", [])
            st.session_state.lesson_quiz_results = saved.get("lesson_quiz_results", {})
            st.session_state.quiz_history = saved.get("quiz_history", [])
            st.session_state.exam_history = saved.get("exam_history", [])
            st.session_state.xp = saved.get("xp", 0)
            st.session_state.activity_dates = saved.get("activity_dates", [])
        st.session_state.progress_loaded_user = user_id
    except Exception as exc:
        st.error(f"Could not load saved progress: {exc}")

if supabase and st.session_state.auth_user_id:
    load_learner_progress()
    # Save the latest state on each rerun, including changes made just before a rerun.
    save_learner_progress()

def show_auth_screen():
    st.markdown('<div style="max-width:260px;margin-bottom:8px"><img src="https://raw.githubusercontent.com/Oshawott0703/nova-learning/main/nova-logo.svg" style="width:100%;height:auto" alt="NOVA — Learn without limits"></div>', unsafe_allow_html=True)
    st.title("Welcome to NOVA")
    st.write("Create an account or sign in to save your learning progress across visits and devices.")
    if not supabase:
        st.error("NOVA cannot connect to the account service right now.")
        if supabase_error:
            st.caption(supabase_error)
        st.info("You can still use NOVA as a guest. Sign-in is only needed for selected features.")
    action = st.radio("Account", ["Log in", "Create account"], horizontal=True)
    with st.form("nova_auth_form"):
        email = st.text_input("Email address")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Continue", use_container_width=True)
    if submitted:
        if not supabase:
            st.error("Sign-in is temporarily unavailable. You can continue using NOVA as a guest.")
        elif not email.strip() or not password:
            st.error("Enter your email address and password.")
        elif len(password) < 8:
            st.error("Please use a password with at least 8 characters.")
        else:
            try:
                if action == "Create account":
                    response = supabase.auth.sign_up({"email": email.strip(), "password": password})
                    if set_auth_session(response):
                        st.session_state.progress_loaded_user = None
                        st.success("Account created. You're signed in!")
                        st.rerun()
                    else:
                        st.success("Account created. Check your email for a confirmation link, then return here and log in.")
                else:
                    response = supabase.auth.sign_in_with_password({"email": email.strip(), "password": password})
                    if set_auth_session(response):
                        st.session_state.progress_loaded_user = None
                        st.rerun()
                    else:
                        st.error("Login could not be completed. Please try again.")
            except Exception as exc:
                st.error(f"Account request failed: {exc}")
    st.caption("Your password is handled by Supabase Authentication and is never stored in NOVA's progress table.")
    if st.button("Continue as guest", use_container_width=True):
        st.session_state.auth_screen = False
        st.session_state.page = "Dashboard"
        st.rerun()

if st.session_state.auth_screen:
    show_auth_screen()
    st.stop()

with st.sidebar:
    st.markdown('<div style="max-width:210px;margin-bottom:10px"><img src="https://raw.githubusercontent.com/Oshawott0703/nova-learning/main/nova-logo.svg" style="width:100%;height:auto" alt="NOVA — Learn without limits"></div>', unsafe_allow_html=True)
    st.markdown("---")
    st.session_state.profile_name = st.text_input("LEARNER PROFILE", value=st.session_state.profile_name, max_chars=30)
    if st.session_state.get("auth_user_id"):
        st.caption(st.session_state.get("auth_email", "Signed in"))
        if st.button("Log out", use_container_width=True):
            try:
                if supabase:
                    supabase.auth.sign_out()
            except Exception:
                pass
            for key in ["auth_access_token", "auth_refresh_token", "auth_user_id", "auth_email", "progress_loaded_user"]:
                st.session_state[key] = None
            st.rerun()
    else:
        st.caption("Guest mode · progress stays in this session")
        if st.button("Sign in / Create account", use_container_width=True):
            st.session_state.auth_screen = True
            st.rerun()
    st.caption(f"⭐ {st.session_state.xp} XP · Level {learner_level(st.session_state.xp)}")
    st.markdown("---")
    pages = ["Dashboard","Discover","Lessons & Quizzes","My Learning","AI Tutor","Exam Centre","Achievements","Tournaments","My Progress"]
    selected = st.radio("WORKSPACE", pages, index=pages.index(st.session_state.page), label_visibility="visible")
    st.session_state.page = selected
    st.markdown("---")
    st.markdown('<div class="small-note">NOVA EDUCATION PLATFORM<br>Australia first · Open to everyone</div>', unsafe_allow_html=True)

def heading(kicker, title, subtitle):
    st.markdown(f'<div class="eyebrow">{kicker}</div><h1>{title}</h1><p class="muted">{subtitle}</p>', unsafe_allow_html=True)

def local_tutor_reply(prompt):
    p = prompt.lower()
    if any(x in p for x in ["hello","hi","hey"]): return "Hi! What are you learning today? I can explain concepts, create a short revision plan, or help you work through a practice question."
    if "fraction" in p: return "A fraction represents part of a whole. The top number (numerator) tells you how many parts you have; the bottom number (denominator) tells you how many equal parts make the whole. For example, 3/4 means 3 out of 4 equal parts."
    if any(x in p for x in ["photosynthesis","plant"]): return "Photosynthesis is the process plants use to make glucose. They use light energy, water and carbon dioxide, and release oxygen. A simple summary is: carbon dioxide + water + light energy → glucose + oxygen."
    if any(x in p for x in ["algebra","equation"]): return "In algebra, a variable is a symbol representing an unknown number. To solve an equation, use inverse operations on both sides. For example, if x + 4 = 9, subtract 4 from both sides to get x = 5."
    if any(x in p for x in ["study","revise","revision"]): return "Try a focused study cycle: choose one small goal, review the key idea, answer a few questions without notes, then check and correct your work. Finish by writing down one thing to revisit."
    return "I can help with a range of school topics. Try asking me to explain a concept, solve a maths example step by step, or make a short revision plan. This starter tutor uses built-in responses and does not yet connect to a live AI service."

page = st.session_state.page
protected_pages = ["AI Tutor", "Exam Centre", "Achievements", "Tournaments"]
if page in protected_pages and not st.session_state.get("auth_user_id"):
    st.markdown('<div class="hero"><div class="eyebrow">NOVA ACCOUNT</div><h1>Sign in to continue</h1><p class="muted">You can explore NOVA without an account. Sign in is only required for AI Tutor, Exam Centre, Achievements and Tournaments.</p></div>', unsafe_allow_html=True)
    if page == "Tournaments":
        st.info("Tournaments are currently in progress. Sign in to be ready when they launch.")
    else:
        st.write(f"**{page}** is available to signed-in learners.")
    left, right = st.columns(2)
    with left:
        if st.button("Sign in / Create account", use_container_width=True):
            st.session_state.auth_screen = True
            st.rerun()
    with right:
        if st.button("Back to Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
            st.rerun()
    st.stop()

if page == "Dashboard":
    st.markdown(
        f'<div class="eyebrow">YOUR LEARNING SPACE</div>'
        f'<h1>Good to have you here, {st.session_state.profile_name}.</h1>'
        '<p class="muted">A focused place to build knowledge, practise skills and keep moving forward.</p>',
        unsafe_allow_html=True
    )
    st.markdown("---")
    m1, m2, m3 = st.columns(3)
    for col, number, label in [
        (m1, str(st.session_state.xp), "TOTAL XP"),
        (m2, str(len(st.session_state.completed_lessons)), "LESSONS COMPLETED"),
        (m3, str(current_streak()), "DAY STREAK"),
    ]:
        with col:
            st.markdown(
                f'<div style="padding:0 0 1rem;border-bottom:1px solid var(--nova-line)">'
                f'<div class="eyebrow">{label}</div><div class="metric">{number}</div></div>',
                unsafe_allow_html=True
            )
    st.write("")
    st.markdown('<div class="eyebrow">YOUR NEXT STEP</div>', unsafe_allow_html=True)
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        st.markdown(
            '<div class="panel">'
            '<div class="eyebrow">LEARNING PATHWAYS</div>'
            '<h2>Make progress, one lesson at a time.</h2>'
            '<p class="muted">Explore clear explanations, practical examples and short quizzes across core subjects.</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Browse lessons", key="dashboard_lessons"):
            st.session_state.page = "Lessons & Quizzes"
            st.rerun()
    with right:
        st.markdown(
            '<div class="panel">'
            '<div class="eyebrow">EXAM PREPARATION</div>'
            '<h2>Prepare with purpose.</h2>'
            '<p class="muted">Build confidence with original practice questions and learn from each answer.</p>'
            '<p class="small-note">NOVA Exam Centre · Australia first</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Explore Exam Centre", key="dashboard_exam"):
            st.session_state.page = "Exam Centre"
            st.rerun()
    st.markdown("---")
    st.markdown('<div class="eyebrow">EXPLORE NOVA</div><h2>Choose where to go next</h2>', unsafe_allow_html=True)
    quick = st.columns(3)
    for col, name, description, target in [
        (quick[0], "Discover", "Explore subjects and skills", "Discover"),
        (quick[1], "My Learning", "Return to your learning activity", "My Learning"),
        (quick[2], "My Progress", "Review your learning journey", "My Progress"),
    ]:
        with col:
            st.markdown(
                f'<div style="padding:1rem 0;border-top:1px solid var(--nova-line)">'
                f'<h3>{name}</h3><p class="muted">{description}</p></div>',
                unsafe_allow_html=True
            )
            if st.button(f"Open {name}", key=f"dashboard_{target}"):
                st.session_state.page = target
                st.rerun()
elif page == "Discover":
    heading("EXPLORE","Discover","Choose a subject, explore what is available and build your next skill.")
    subject_catalog = [
        ("01", "Mathematics", "Number, fractions, algebra, geometry and problem solving", "Build confidence with mathematical ideas and clear worked examples."),
        ("02", "Science", "Biology, chemistry, physics and scientific thinking", "Understand how the world works through core scientific concepts."),
        ("03", "English", "Reading, writing, vocabulary and comprehension", "Strengthen communication, paragraph structure and reading skills."),
        ("04", "Reasoning", "Critical, verbal, numerical and abstract reasoning", "Develop the thinking skills used in complex problems and assessments."),
    ]
    available_subjects = {lesson["subject"] for lesson in LESSONS.values()}
    st.markdown(
        '<div style="display:flex;gap:24px;flex-wrap:wrap;padding:1rem 0 1.4rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">SUBJECTS</div><div class="metric">04</div></div>'
        '<div><div class="eyebrow">LESSONS AVAILABLE</div><div class="metric">' + str(len(LESSONS)) + '</div></div>'
        '<div style="align-self:center;max-width:360px"><p class="muted" style="margin:0">Start with a subject that interests you. New lessons and pathways will be added over time.</p></div>'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="eyebrow">SUBJECT LIBRARY</div><h2>Explore a field of learning</h2>', unsafe_allow_html=True)
    subject_columns = st.columns(2, gap="large")
    for index, (number, title, description, detail) in enumerate(subject_catalog):
        with subject_columns[index % 2]:
            is_available = title in available_subjects
            status = "LESSONS AVAILABLE" if is_available else "IN DEVELOPMENT"
            status_color = "var(--nova-cyan)" if is_available else "var(--nova-muted)"
            st.markdown(
                f'<div class="panel" style="margin-bottom:1rem;min-height:190px">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px">'
                f'<span class="eyebrow">{number} / 04</span>'
                f'<span style="font-size:.65rem;font-weight:700;letter-spacing:.1em;color:{status_color}">{status}</span>'
                f'</div>'
                f'<h2 style="margin-top:1.15rem">{title}</h2>'
                f'<p class="muted">{description}</p>'
                f'<p class="small-note">{detail}</p>'
                f'</div>',
                unsafe_allow_html=True
            )
            if is_available:
                if st.button("Explore " + title, key="discover_" + title, use_container_width=True):
                    st.session_state.page = "Lessons & Quizzes"
                    st.rerun()
            else:
                st.button("Content in development", key="discover_pending_" + title, disabled=True, use_container_width=True)
    st.markdown("---")
    st.markdown('<div class="eyebrow">KEEP LEARNING</div><h2>Continue from here</h2><p class="muted">Open the lesson library to choose a topic and work through it at your own pace.</p>', unsafe_allow_html=True)
    if st.button("Open all lessons", key="discover_all_lessons"):
        st.session_state.page = "Lessons & Quizzes"
        st.rerun()
elif page == "Lessons & Quizzes":
    heading("THE LEARNING LIBRARY", "Lessons & Quizzes", "Clear explanations, useful examples and short checks for understanding.")
    st.markdown(
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding:0 0 1.1rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">YOUR LEARNING SPACE</div><div style="font-size:.92rem;color:var(--nova-muted)">Choose a topic and work through it at your own pace.</div></div>'
        '<div class="small-note">Guest progress is saved for this session · Sign in to sync across visits</div></div>',
        unsafe_allow_html=True
    )

    lesson_names = list(LESSONS.keys())
    lesson_name = st.selectbox("SELECT A LESSON", lesson_names, label_visibility="visible")
    lesson = LESSONS[lesson_name]
    lesson_index = lesson_names.index(lesson_name)
    completed = lesson_name in st.session_state.completed_lessons

    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown(
            f'<div class="panel" style="padding:1.65rem 1.7rem;margin-bottom:1.1rem">'
            f'<div class="eyebrow">{lesson["subject"].upper()} <span style="color:var(--nova-muted)">/</span> {lesson["level"].upper()}</div>'
            f'<h2 style="font-size:1.8rem;margin:.65rem 0 .45rem">{lesson_name}</h2>'
            f'<p class="muted" style="margin:0">A focused lesson designed to help you understand the essentials and apply what you learn.</p>'
            f'<div style="display:flex;gap:22px;flex-wrap:wrap;margin-top:1.25rem;padding-top:1rem;border-top:1px solid var(--nova-line)">'
            f'<div><div class="eyebrow">LESSON</div><b>{lesson_index + 1:02d} <span class="muted">/ {len(lesson_names):02d}</span></b></div>'
            f'<div><div class="eyebrow">LEARNING SECTIONS</div><b>{len(lesson["sections"])}</b></div>'
            f'<div><div class="eyebrow">KNOWLEDGE CHECK</div><b>{len(lesson["quiz"])} questions</b></div>'
            f'</div></div>',
            unsafe_allow_html=True
        )
        st.markdown('<div class="eyebrow">WHAT YOU WILL LEARN</div>', unsafe_allow_html=True)
        for goal in lesson["goals"]:
            st.markdown(
                f'<div style="display:flex;gap:12px;align-items:flex-start;padding:.55rem 0;border-bottom:1px solid var(--nova-line)">'
                f'<span style="color:var(--nova-cyan);font-weight:700">—</span><span>{goal}</span></div>',
                unsafe_allow_html=True
            )

    with right:
        status_label = "COMPLETED" if completed else "IN PROGRESS"
        status_tint = "var(--nova-cyan)" if completed else "var(--nova-violet)"
        st.markdown(
            f'<div class="panel" style="padding:1.4rem;height:auto">'
            f'<div class="eyebrow">YOUR STATUS</div>'
            f'<div style="font-size:1.2rem;font-weight:700;margin:.45rem 0;color:{status_tint}">{status_label}</div>'
            f'<p class="small-note" style="margin:.25rem 0 1rem">Finish the lesson and knowledge check to build your learning record.</p>'
            f'<div style="height:1px;background:var(--nova-line);margin:1rem 0"></div>'
            f'<div class="eyebrow">REWARD</div><div style="font-size:1.55rem;font-weight:800">+50 XP</div>'
            f'<div class="small-note">For marking this lesson complete</div></div>',
            unsafe_allow_html=True
        )
        st.write("")
        if completed:
            st.success("You have completed this lesson.")
        else:
            st.caption("Take your time. You can revisit any section whenever you need.")

    st.markdown("---")
    st.markdown('<div class="eyebrow">THE LESSON</div><h2>Build your understanding</h2><p class="muted">Work through each section in order. Open a section to read the explanation.</p>', unsafe_allow_html=True)
    for section_number, (section_title, section_text) in enumerate(lesson["sections"], 1):
        with st.expander(f"{section_number:02d}   {section_title}", expanded=(section_number == 1)):
            st.markdown(f'<div style="max-width:780px;line-height:1.85">{section_text}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="panel" style="margin-top:1rem;padding:1.4rem 1.6rem">'
        '<div class="eyebrow">PUT IT INTO PRACTICE</div><h3 style="margin:.45rem 0 .6rem">Worked example</h3>'
        f'<p style="margin:0;line-height:1.8">{lesson["example"]}</p></div>',
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown('<div class="eyebrow">CHECK YOUR UNDERSTANDING</div><h2>Quick knowledge check</h2><p class="muted">Answer each question, then submit to see your score and explanations.</p>', unsafe_allow_html=True)
    quiz_key = lesson_name
    with st.form(f"lesson_quiz_{lesson_index}"):
        selected_answers = []
        for qi, question in enumerate(lesson["quiz"]):
            st.markdown(
                f'<div style="padding:.8rem 0 .25rem;border-top:1px solid var(--nova-line)">'
                f'<div class="eyebrow">QUESTION {qi + 1:02d} / {len(lesson["quiz"]):02d}</div>'
                f'<div style="font-size:1.02rem;font-weight:600;margin:.35rem 0 .65rem">{question["q"]}</div></div>',
                unsafe_allow_html=True
            )
            selected_answers.append(st.radio(
                f"Answer to question {qi + 1}",
                question["choices"],
                index=None,
                key=f"lesson_{lesson_index}_q{qi}",
                label_visibility="collapsed"
            ))
        submitted = st.form_submit_button("Submit answers", use_container_width=True)

    if submitted:
        if any(answer is None for answer in selected_answers):
            st.warning("Please answer every question before submitting.")
        else:
            correct_count = sum(answer == question["answer"] for answer, question in zip(selected_answers, lesson["quiz"]))
            st.session_state.lesson_quiz_results[quiz_key] = {"score": correct_count, "answers": selected_answers}
            st.session_state.quiz_history.append({"lesson": quiz_key, "score": correct_count, "total": len(lesson["quiz"]), "date": date.today().isoformat()})
            st.session_state.xp += 10 + correct_count * 5
            record_activity()

    result = st.session_state.lesson_quiz_results.get(quiz_key)
    if result:
        st.markdown("### Your results")
        score_percent = round(result["score"] / len(lesson["quiz"]) * 100)
        st.markdown(
            f'<div class="panel" style="padding:1.25rem 1.5rem;margin-bottom:1rem">'
            f'<div class="eyebrow">QUIZ SCORE</div>'
            f'<div style="font-family:Manrope,sans-serif;font-size:2rem;font-weight:800">{result["score"]} <span class="muted" style="font-size:1.1rem">/ {len(lesson["quiz"])}</span></div>'
            f'<div class="small-note">{score_percent}% correct</div></div>',
            unsafe_allow_html=True
        )
        for qi, (answer, question) in enumerate(zip(result["answers"], lesson["quiz"]), 1):
            if answer == question["answer"]:
                st.success(f"Question {qi}: Correct")
            else:
                st.error(f"Question {qi}: Review this one — the correct answer is {question['answer']}.")
            st.write(question["why"])
        if result["score"] == len(lesson["quiz"]):
            st.success("Excellent work — every answer is correct.")

    st.markdown("---")
    if completed:
        st.success("Lesson completed — you can revisit it at any time.")
    elif st.button("Mark lesson as complete · Earn 50 XP", use_container_width=True):
        st.session_state.completed_lessons.append(lesson_name)
        st.session_state.xp += 50
        record_activity()
        st.rerun()
elif page == "My Learning":
    completed_count = len(st.session_state.completed_lessons)
    total_lessons = len(LESSONS)
    completion_rate = round((completed_count / total_lessons) * 100) if total_lessons else 0
    remaining_lessons = [name for name in LESSONS if name not in st.session_state.completed_lessons]
    recent_quizzes = list(reversed(st.session_state.quiz_history[-4:]))
    next_lesson = remaining_lessons[0] if remaining_lessons else None

    heading("YOUR WORKSPACE", "My Learning", "A clear view of what you have learned, what you are working on and where to go next.")

    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;padding:0 0 1.15rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.5rem">'
        '<div><div class="eyebrow">LEARNING OVERVIEW</div><div style="font-size:.92rem;color:var(--nova-muted)">Your progress, organised in one place.</div></div>'
        f'<div class="small-note">{"ACCOUNT SYNC ON" if st.session_state.get("auth_user_id") else "GUEST SESSION"}</div></div>',
        unsafe_allow_html=True
    )

    metric_cols = st.columns(3)
    metric_data = [
        (str(completed_count), "LESSONS COMPLETED"),
        (f"{completion_rate}%", "LIBRARY PROGRESS"),
        (str(len(st.session_state.quiz_history)), "QUIZZES SUBMITTED")
    ]
    for col, (value, label) in zip(metric_cols, metric_data):
        with col:
            st.markdown(
                f'<div style="padding:.35rem 0 1rem;border-bottom:1px solid var(--nova-line)">'
                f'<div class="eyebrow">{label}</div><div class="metric">{value}</div></div>',
                unsafe_allow_html=True
            )

    st.write("")
    main_col, side_col = st.columns([1.45, 1], gap="large")
    with main_col:
        st.markdown('<div class="eyebrow">PICK UP WHERE YOU LEFT OFF</div><h2>Your next lesson</h2>', unsafe_allow_html=True)
        if next_lesson:
            next_data = LESSONS[next_lesson]
            st.markdown(
                f'<div class="panel" style="padding:1.55rem;min-height:210px">'
                f'<div class="eyebrow">{next_data["subject"].upper()} · {next_data["level"].upper()}</div>'
                f'<h2 style="margin:.7rem 0 .45rem">{next_lesson}</h2>'
                f'<p class="muted">Continue building your understanding with a focused lesson, worked example and knowledge check.</p>'
                f'<div class="small-note">{len(next_data["sections"])} learning sections · {len(next_data["quiz"])} quiz questions</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            if st.button("Open lesson library", key="my_learning_continue", use_container_width=True):
                st.session_state.page = "Lessons & Quizzes"
                st.rerun()
        else:
            st.markdown(
                '<div class="panel" style="padding:1.55rem;min-height:210px">'
                '<div class="eyebrow">LIBRARY COMPLETE</div><h2>You have reached every lesson.</h2>'
                '<p class="muted">Great work. Revisit a topic to strengthen your understanding or explore new content as it is added.</p></div>',
                unsafe_allow_html=True
            )
            if st.button("Revisit lessons", key="my_learning_revisit", use_container_width=True):
                st.session_state.page = "Lessons & Quizzes"
                st.rerun()

    with side_col:
        st.markdown('<div class="eyebrow">YOUR LEARNING PATH</div><h2>Library progress</h2>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="panel" style="padding:1.45rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px">'
            f'<span class="muted">Overall completion</span><b style="font-size:1.35rem">{completion_rate}%</b></div>'
            f'<div style="height:8px;background:#252c38;border-radius:20px;overflow:hidden;margin:1rem 0 .65rem">'
            f'<div style="height:100%;width:{completion_rate}%;background:linear-gradient(90deg,#8d7af0,#75dce5);border-radius:20px"></div></div>'
            f'<div class="small-note">{completed_count} of {total_lessons} lessons completed</div>'
            f'<div style="border-top:1px solid var(--nova-line);margin:1.1rem 0 .9rem"></div>'
            f'<div style="display:flex;justify-content:space-between"><span class="muted">Remaining</span><b>{max(total_lessons-completed_count,0)}</b></div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")
    left, right = st.columns([1.2, 1], gap="large")
    with left:
        st.markdown('<div class="eyebrow">COMPLETED WORK</div><h2>Your lessons</h2>', unsafe_allow_html=True)
        if st.session_state.completed_lessons:
            for index, lesson_title in enumerate(st.session_state.completed_lessons):
                subject = LESSONS.get(lesson_title, {}).get("subject", "Learning")
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:.85rem .15rem;border-bottom:1px solid var(--nova-line)">'
                    f'<div><div style="font-weight:600">{lesson_title}</div><div class="small-note">{subject}</div></div>'
                    f'<div style="color:var(--nova-cyan);font-size:.76rem;font-weight:700;letter-spacing:.08em">COMPLETED</div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="panel" style="padding:1.25rem"><div class="eyebrow">READY WHEN YOU ARE</div>'
                '<h3>Start with one lesson.</h3><p class="muted">Your completed lessons will appear here, making it easy to track what you have covered.</p></div>',
                unsafe_allow_html=True
            )
            if st.button("Explore available lessons", key="my_learning_empty_cta"):
                st.session_state.page = "Lessons & Quizzes"
                st.rerun()

    with right:
        st.markdown('<div class="eyebrow">RECENT ACTIVITY</div><h2>Quiz history</h2>', unsafe_allow_html=True)
        if recent_quizzes:
            for item in recent_quizzes:
                percent = round((item["score"] / item["total"]) * 100) if item["total"] else 0
                st.markdown(
                    f'<div style="padding:.8rem 0;border-bottom:1px solid var(--nova-line)">'
                    f'<div style="font-weight:600">{item["lesson"]}</div>'
                    f'<div style="display:flex;justify-content:space-between;gap:10px;margin-top:.25rem">'
                    f'<span class="small-note">{item["date"]}</span><span style="font-weight:700;color:var(--nova-cyan)">{item["score"]}/{item["total"]} · {percent}%</span>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="panel" style="padding:1.25rem"><div class="eyebrow">NO QUIZZES YET</div>'
                '<p class="muted" style="margin:.5rem 0 0">Complete a lesson knowledge check and your results will show up here.</p></div>',
                unsafe_allow_html=True
            )

    st.markdown("---")
    if st.session_state.get("auth_user_id"):
        st.caption("Your learning progress is connected to your NOVA account and syncs through your account.")
    else:
        st.caption("Guest progress is kept for this app session. Sign in to keep your learning record across visits and devices.")
elif page == "AI Tutor":
    heading("LEARNING SUPPORT","AI Tutor","Ask a question and get a clear starting explanation.")
    st.caption("Starter version: uses built-in educational responses. It is not connected to a live AI model.")
    for msg in st.session_state.tutor_messages:
        with st.chat_message(msg["role"]): st.write(msg["content"])
    prompt = st.chat_input("Ask about a topic, concept or question...")
    if prompt:
        st.session_state.tutor_messages.append({"role":"user","content":prompt})
        reply = local_tutor_reply(prompt)
        st.session_state.tutor_messages.append({"role":"assistant","content":reply})
        st.rerun()
    if st.button("Clear conversation"):
        st.session_state.tutor_messages=[]; st.rerun()
elif page == "Exam Centre":
    heading("NOVA EXAM CENTRE","Practise with purpose","Choose an assessment and work through original practice questions.")
    st.warning("NOVA questions are unofficial practice material. They are not official exam papers and are not endorsed by any assessment provider.")
    if not st.session_state.exam_active:
        assessment = st.selectbox("Assessment",ASSESSMENTS,index=0)
        fmt = st.selectbox("Practice format",["Individual practice","Full mock exam (coming soon)"])
        difficulty = st.selectbox("Difficulty",["Beginner","Intermediate","Advanced"],index=1)
        st.selectbox("Region",["Australia","International"])
        st.markdown('<div class="small-note">Australia is the first region supported. More assessment-specific content will be added over time.</div>',unsafe_allow_html=True)
        if st.button("Start practice session",use_container_width=True):
            if fmt.startswith("Full mock"):
                st.info("Full timed mock exams are planned but are not available in this starter version. Choose Individual practice to begin.")
            else:
                st.session_state.assessment=assessment
                st.session_state.difficulty=difficulty
                st.session_state.exam_questions=QUESTIONS.get(assessment,QUESTIONS["JMSS"])
                st.session_state.exam_index=0
                st.session_state.exam_score=0
                st.session_state.exam_answers=[]
                st.session_state.exam_recorded=False
                st.session_state.exam_active=True
                st.rerun()
    else:
        questions=st.session_state.exam_questions
        idx=st.session_state.exam_index
        if idx < len(questions):
            q=questions[idx]
            st.progress(idx/len(questions),text=f"Question {idx+1} of {len(questions)} · {st.session_state.assessment}")
            st.markdown(f'<div class="eyebrow">{q["topic"]} · {st.session_state.difficulty}</div>',unsafe_allow_html=True)
            st.subheader(q["q"])
            answer=st.radio("Choose your answer",q["choices"],key=f"answer_{idx}",index=None)
            if st.button("Check answer",disabled=answer is None):
                correct=answer==q["answer"]
                if correct: st.session_state.exam_score+=1
                st.session_state.exam_answers.append({"correct":correct,"chosen":answer,"expected":q["answer"],"why":q["why"]})
                st.session_state.exam_index+=1
                st.rerun()
            if idx>0:
                previous=st.session_state.exam_answers[idx-1]
                st.markdown("---")
                st.success("Correct!" if previous["correct"] else f'Not quite. Correct answer: {previous["expected"]}')
                st.write(previous["why"])
        else:
            st.markdown('<div class="hero"><div class="eyebrow">SESSION COMPLETE</div><h2>Nice work. Every question is progress.</h2></div>',unsafe_allow_html=True)
            st.metric("Your score",f'{st.session_state.exam_score} / {len(questions)}')
            if not st.session_state.exam_recorded:
                st.session_state.exam_history.append({"assessment": st.session_state.assessment, "score": st.session_state.exam_score, "total": len(questions), "date": date.today().isoformat()})
                st.session_state.xp += st.session_state.exam_score * 10
                record_activity()
                st.session_state.exam_recorded = True
            for i,item in enumerate(st.session_state.exam_answers,1):
                st.markdown(f'**Question {i}:** {"Correct" if item["correct"] else "Review"}')
                if not item["correct"]: st.write(f'Correct answer: {item["expected"]}. {item["why"]}')
            if st.button("Finish and return to setup"):
                st.session_state.exam_active=False; st.rerun()
        if st.button("End session"):
            st.session_state.exam_active=False; st.rerun()
elif page == "Achievements":
    heading("MILESTONES","Achievements","Celebrate the learning milestones you reach.")
    achievements = [
        ("First lesson", len(st.session_state.completed_lessons) >= 1, "Complete one lesson"),
        ("Knowledge seeker", len(st.session_state.quiz_history) >= 3, "Submit three quizzes"),
        ("Practice makes progress", len(st.session_state.exam_history) >= 1, "Finish an exam practice session"),
        ("Century club", st.session_state.xp >= 100, "Earn 100 XP")
    ]
    for title, unlocked, description in achievements:
        if unlocked:
            st.success(f"🏆 **{title}** — {description}")
        else:
            st.markdown(f'<div class="panel" style="margin-bottom:10px"><b>🔒 {title}</b><div class="small-note">{description}</div></div>', unsafe_allow_html=True)
elif page == "Tournaments":
    heading("COMING SOON","Tournaments","Friendly learning competitions are being developed.")
    st.info("NOVA Tournaments are in progress. This area will open when the tournament experience is ready.")
elif page == "My Progress":
    xp_total = int(st.session_state.xp)
    level_number = learner_level(xp_total)
    xp_into_level = xp_total % 100
    xp_to_next = 100 - xp_into_level
    streak_days = current_streak()
    completed_count = len(st.session_state.completed_lessons)
    quiz_records = st.session_state.quiz_history
    exam_records = st.session_state.exam_history
    all_assessments = quiz_records + exam_records
    scored_records = [item for item in all_assessments if item.get("total", 0)]
    total_correct = sum(item.get("score", 0) for item in scored_records)
    total_questions = sum(item.get("total", 0) for item in scored_records)
    overall_accuracy = round((total_correct / total_questions) * 100) if total_questions else 0

    heading("YOUR DEVELOPMENT", "My Progress", "Understand your momentum, celebrate your milestones and see what to focus on next.")

    st.markdown(
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding-bottom:1rem;border-bottom:1px solid var(--nova-line);margin-bottom:1.35rem">'
        '<div><div class="eyebrow">LEARNER OVERVIEW</div><div class="muted">Your progress at a glance</div></div>'
        f'<div class="small-note">{"ACCOUNT SYNC ON" if st.session_state.get("auth_user_id") else "GUEST SESSION"}</div></div>',
        unsafe_allow_html=True
    )

    top = st.columns(4)
    for col, value, label in [
        (top[0], f"{xp_total:,}", "TOTAL XP"),
        (top[1], str(level_number), "CURRENT LEVEL"),
        (top[2], str(streak_days), "DAY STREAK"),
        (top[3], f"{overall_accuracy}%" if total_questions else "—", "QUIZ ACCURACY")
    ]:
        with col:
            st.markdown(
                f'<div style="padding:.65rem 0 1rem;border-bottom:1px solid var(--nova-line)">'
                f'<div class="eyebrow">{label}</div><div class="metric">{value}</div></div>',
                unsafe_allow_html=True
            )

    st.write("")
    progress_col, activity_col = st.columns([1.05, 1.35], gap="large")
    with progress_col:
        st.markdown('<div class="eyebrow">LEVEL PROGRESSION</div><h2>Your next milestone</h2>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="panel" style="padding:1.45rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px">'
            f'<div><div class="small-note">CURRENT LEVEL</div><div style="font-size:2rem;font-weight:750">Level {level_number}</div></div>'
            f'<div style="font-size:1.8rem;color:var(--nova-violet)">✦</div></div>'
            f'<div style="height:9px;background:#252c38;border-radius:20px;overflow:hidden;margin:1.1rem 0 .65rem">'
            f'<div style="height:100%;width:{xp_into_level}%;background:linear-gradient(90deg,#8d7af0,#75dce5);border-radius:20px"></div></div>'
            f'<div style="display:flex;justify-content:space-between;gap:10px"><span class="small-note">{xp_into_level} / 100 XP</span><span class="small-note">{xp_to_next} XP to Level {level_number+1}</span></div>'
            f'</div>',
            unsafe_allow_html=True
        )
        st.caption("Every 100 XP advances your NOVA level.")

    with activity_col:
        st.markdown('<div class="eyebrow">CONSISTENCY</div><h2>Last 7 days</h2>', unsafe_allow_html=True)
        active_days = set(st.session_state.activity_dates)
        today = date.today()
        week_days = [today - timedelta(days=offset) for offset in range(6, -1, -1)]
        day_labels = ["M", "T", "W", "T", "F", "S", "S"]
        bars = []
        for day in week_days:
            active = day.isoformat() in active_days
            height = "42px" if active else "12px"
            fill = "linear-gradient(180deg,#9a86ff,#75dce5)" if active else "#303744"
            bars.append(
                f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:.55rem;flex:1;min-width:0">'
                f'<div style="height:52px;display:flex;align-items:flex-end"><div style="height:{height};width:20px;max-width:100%;border-radius:6px;background:{fill}"></div></div>'
                f'<span class="small-note">{day_labels[day.weekday()]}</span></div>'
            )
        active_count = sum(1 for day in week_days if day.isoformat() in active_days)
        st.markdown(
            f'<div class="panel" style="padding:1.35rem">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin-bottom:1rem">'
            f'<span class="muted">Days active this week</span><b style="font-size:1.35rem">{active_count}/7</b></div>'
            f'<div style="display:flex;align-items:flex-end;justify-content:space-around;gap:8px">{ "".join(bars) }</div>'
            f'</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown('<div class="eyebrow">LEARNING ACHIEVEMENTS</div><h2>What you have accomplished</h2>', unsafe_allow_html=True)
    achievement_cols = st.columns(3)
    milestones = [
        ("First steps", "Complete your first lesson", completed_count >= 1),
        ("Knowledge builder", "Complete 5 lessons", completed_count >= 5),
        ("Quiz explorer", "Submit 3 quizzes", len(quiz_records) >= 3)
    ]
    for col, (title, description, achieved) in zip(achievement_cols, milestones):
        with col:
            label = "UNLOCKED" if achieved else "IN PROGRESS"
            color = "var(--nova-cyan)" if achieved else "var(--nova-muted)"
            st.markdown(
                f'<div class="panel" style="padding:1.1rem;min-height:132px">'
                f'<div style="font-size:.68rem;letter-spacing:.12em;font-weight:700;color:{color}">{label}</div>'
                f'<div style="font-weight:700;margin:.55rem 0 .25rem">{title}</div>'
                f'<div class="small-note">{description}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown("---")
    history_col, focus_col = st.columns([1.25, 1], gap="large")
    with history_col:
        st.markdown('<div class="eyebrow">ASSESSMENT RECORD</div><h2>Recent results</h2>', unsafe_allow_html=True)
        recent_records = []
        for item in quiz_records[-4:]:
            recent_records.append(("QUIZ", item))
        for item in exam_records[-4:]:
            recent_records.append(("EXAM", item))
        recent_records = list(reversed(recent_records))[:6]
        if recent_records:
            for kind, item in recent_records:
                total = item.get("total", 0)
                score = item.get("score", 0)
                percent = round((score / total) * 100) if total else 0
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:.8rem .1rem;border-bottom:1px solid var(--nova-line)">'
                    f'<div><div class="small-note">{kind} · {item.get("date", "")}</div><div style="font-weight:600">{item.get("lesson", item.get("assessment", "Practice session"))}</div></div>'
                    f'<div style="text-align:right;white-space:nowrap"><b>{score}/{total}</b><div class="small-note">{percent}%</div></div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown('<div class="panel" style="padding:1.2rem"><p class="muted">Your quiz and exam results will appear here when you complete a practice session.</p></div>', unsafe_allow_html=True)

    with focus_col:
        st.markdown('<div class="eyebrow">KEEP MOVING FORWARD</div><h2>Your learning focus</h2>', unsafe_allow_html=True)
        if completed_count < len(LESSONS):
            focus_text = "Keep building your foundation by completing another lesson."
            focus_action = "Go to lessons"
            focus_page = "Lessons & Quizzes"
        elif not quiz_records:
            focus_text = "Try a knowledge check to put your learning into practice."
            focus_action = "Explore lessons"
            focus_page = "Lessons & Quizzes"
        else:
            focus_text = "Revisit a topic, practise a new skill or try an assessment."
            focus_action = "Explore NOVA"
            focus_page = "Discover"
        st.markdown(
            f'<div class="panel" style="padding:1.25rem"><div class="eyebrow">SUGGESTED NEXT STEP</div>'
            f'<p class="muted" style="margin:.6rem 0 1rem">{focus_text}</p></div>',
            unsafe_allow_html=True
        )
        if st.button(focus_action, key="progress_next_step", use_container_width=True):
            st.session_state.page = focus_page
            st.rerun()

    if st.session_state.get("auth_user_id"):
        st.caption("Your progress is linked to your NOVA account and syncs through your account.")
    else:
        st.caption("Guest progress lasts for this app session. Sign in to save your learning record across visits and devices.")

st.markdown("---")
save_learner_progress()
st.markdown('<div class="small-note">NOVA · Learn without limits · Built for curious minds</div>',unsafe_allow_html=True)