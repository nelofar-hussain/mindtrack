import streamlit as st
import bcrypt
import uuid
from database import get_connection, create_tables, insert_default_suggestions

create_tables()
insert_default_suggestions()

st.set_page_config(
    page_title="MindTrack",
    page_icon="🧠",
    layout="centered"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
* { font-family: 'Poppins', sans-serif !important; }
.stApp {
    background: linear-gradient(135deg, #f5f0ff 0%, #ede7f6 30%, #e8eaf6 60%, #f3e5f5 100%);
    min-height: 100vh;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.feature-card {
    background: rgba(255,255,255,0.6);
    border-radius: 16px;
    padding: 18px;
    text-align: center;
    border: 1px solid rgba(167,139,250,0.3);
    box-shadow: 0 4px 15px rgba(149,117,205,0.1);
}
.feature-icon { font-size: 2em; margin-bottom: 8px; }
.feature-title { font-weight: 600; color: #5b21b6; font-size: 0.95em; margin-bottom: 4px; }
.feature-desc { color: #8b7bb5; font-size: 0.8em; }
.stat-card {
    border-radius: 20px;
    padding: 25px 20px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.8);
    box-shadow: 0 4px 20px rgba(149,117,205,0.12);
}
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.5) !important;
    border-radius: 14px !important;
    padding: 6px !important;
    border: 1px solid rgba(167,139,250,0.25) !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px !important;
    color: #7c6b9e !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #7c3aed, #a855f7) !important;
    color: white !important;
    font-weight: 600 !important;
}
.stTextInput > div > div > input {
    background: rgba(255,255,255,0.7) !important;
    border: 1.5px solid rgba(167,139,250,0.4) !important;
    border-radius: 12px !important;
    color: #3b1f6e !important;
    padding: 12px 16px !important;
}
.stTextInput > div > div > input::placeholder { color: #b8a9d4 !important; }
.stSelectbox > div > div {
    background: rgba(255,255,255,0.7) !important;
    border: 1.5px solid rgba(167,139,250,0.4) !important;
    border-radius: 12px !important;
    color: #3b1f6e !important;
}
label { color: #5b3fa0 !important; font-weight: 500 !important; font-size: 0.9em !important; }
.stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #a855f7 50%, #c084fc 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 600 !important;
    font-size: 0.95em !important;
    padding: 14px 20px !important;
    box-shadow: 0 4px 15px rgba(124,58,237,0.35) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(124,58,237,0.45) !important;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #f5f0ff, #ede7f6) !important;
    border-right: 1px solid rgba(167,139,250,0.25) !important;
}
[data-testid="stSidebar"] * { color: #4a2d8a !important; }
hr { border-color: rgba(167,139,250,0.2) !important; }
.stSuccess > div {
    background: rgba(167,243,208,0.3) !important;
    border: 1px solid rgba(52,211,153,0.5) !important;
    border-radius: 12px !important;
}
.stError > div {
    background: rgba(254,202,202,0.3) !important;
    border: 1px solid rgba(248,113,113,0.5) !important;
    border-radius: 12px !important;
}
.stInfo > div {
    background: rgba(196,181,253,0.25) !important;
    border: 1px solid rgba(167,139,250,0.4) !important;
    border-radius: 12px !important;
    color: #4c1d95 !important;
}
</style>
""", unsafe_allow_html=True)


def generate_anonymous_id():
    return "ST" + str(uuid.uuid4())[:6].upper()

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def register_user(email, password, role='student'):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        anonymous_id = generate_anonymous_id()
        hashed = hash_password(password)
        cursor.execute('''
            INSERT INTO users (anonymous_id, email, password, role)
            VALUES (?, ?, ?, ?)
        ''', (anonymous_id, email, hashed, role))
        conn.commit()
        conn.close()
        return True, anonymous_id
    except Exception as e:
        conn.close()
        return False, str(e)

def login_user(email, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    if user and check_password(password, user['password']):
        return True, dict(user)
    return False, None


if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = "home"


def show_login():
    st.markdown("""
    <div style='text-align:center; padding:20px 0 10px 0;'>
        <div style='font-size:3.5em; font-weight:800;
                    background:linear-gradient(135deg,#7c3aed,#a855f7,#c084fc);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;'>
            🧠 MindTrack
        </div>
        <div style='color:#7c6b9e; font-size:1.05em; margin-top:8px;'>
            Your safe anonymous space to check in and feel supported
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔒</div>
            <div class="feature-title">100% Private</div>
            <div class="feature-desc">Your identity stays anonymous always</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🤖</div>
            <div class="feature-title">AI Powered</div>
            <div class="feature-desc">Smart sentiment analysis</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Visual Trends</div>
            <div class="feature-desc">Beautiful mood graphs</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["🔑   Login", "📝   Register"])

    with tab1:
        st.markdown("<br>", unsafe_allow_html=True)
        email = st.text_input("📧  Email Address", key="login_email", placeholder="you@university.edu")
        password = st.text_input("🔐  Password", type="password", key="login_password", placeholder="enter your password")
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Login to MindTrack →", key="login_btn"):
            if email and password:
                success, user = login_user(email, password)
                if success:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.session_state.current_page = "home"
                    st.success("✅ Welcome back!")
                    st.rerun()
                else:
                    st.error("❌ Invalid email or password.")
            else:
                st.warning("⚠️ Please fill in all fields.")

    with tab2:
        st.markdown("<br>", unsafe_allow_html=True)
        new_email = st.text_input("📧  Email Address", key="reg_email", placeholder="you@university.edu")
        new_password = st.text_input("🔐  Password", type="password", key="reg_password", placeholder="minimum 6 characters")
        confirm_password = st.text_input("🔐  Confirm Password", type="password", key="confirm_pass", placeholder="repeat your password")
        role = st.selectbox("👤  I am a", ["student", "counselor"])
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Create My Account →", key="reg_btn"):
            if new_email and new_password and confirm_password:
                if new_password != confirm_password:
                    st.error("❌ Passwords do not match!")
                elif len(new_password) < 6:
                    st.error("❌ Password must be at least 6 characters!")
                else:
                    success, result = register_user(new_email, new_password, role)
                    if success:
                        st.success("🎉 Account created!")
                        st.info("🪪 Your Anonymous ID: **" + result + "** — save this!")
                    else:
                        st.error("❌ Email already registered.")
            else:
                st.warning("⚠️ Please fill in all fields.")


def show_student_dashboard(user):
    with st.sidebar:
        st.markdown("""
        <div style='text-align:center; padding:10px 0;'>
            <span style='font-size:2em;'>🧠</span>
            <h2 style='color:#5b21b6; margin:5px 0; font-size:1.3em;'>MindTrack</h2>
        </div>
        """, unsafe_allow_html=True)
        st.divider()
        st.markdown(
            "<div style='background:rgba(255,255,255,0.6); border-radius:14px;"
            "padding:14px; border:1px solid rgba(167,139,250,0.3); margin-bottom:12px;'>"
            "<div style='color:#8b7bb5; font-size:0.75em; font-weight:500;'>ANONYMOUS ID</div>"
            "<div style='color:#5b21b6; font-size:1em; font-weight:700;'>" + user['anonymous_id'] + "</div>"
            "<div style='margin-top:6px;'>"
            "<span style='background:linear-gradient(135deg,#7c3aed,#a855f7);"
            "color:white; border-radius:20px; padding:3px 12px; font-size:0.72em; font-weight:600;'>"
            "STUDENT</span></div></div>",
            unsafe_allow_html=True
        )
        st.markdown("**Navigation**")
        if st.button("🏠  Home", key="nav_home"):
            st.session_state.current_page = "home"
            st.rerun()
        if st.button("📋  Daily Check-In", key="nav_checkin"):
            st.session_state.current_page = "checkin"
            st.rerun()
        if st.button("📊  My Mood Graphs", key="nav_graphs"):
            st.session_state.current_page = "graphs"
            st.rerun()
        if st.button("💬  Community", key="nav_community"):
            st.session_state.current_page = "community"
            st.rerun()
        if st.button("🆘  SOS Support", key="nav_sos"):
            st.session_state.current_page = "sos"
            st.rerun()
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪  Logout", key="logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.current_page = "home"
            st.rerun()

    page = st.session_state.current_page

    if page == "home":
        st.markdown(
            "<div style='background:linear-gradient(135deg,rgba(124,58,237,0.08),rgba(196,132,252,0.08));"
            "border-radius:20px; padding:28px 30px;"
            "border:1px solid rgba(167,139,250,0.25); margin-bottom:25px;'>"
            "<h1 style='color:#5b21b6; margin:0; font-size:1.9em;'>Good day! 👋</h1>"
            "<p style='color:#7c6b9e; margin:8px 0 0 0;'>How are you feeling today, <strong>"
            + user['anonymous_id'] + "</strong>?</p></div>",
            unsafe_allow_html=True
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("""
            <div class="stat-card" style="background:linear-gradient(135deg,#f3e8ff,#ede9fe);">
                <div style="font-size:2.2em;">📋</div>
                <div style="font-weight:700; color:#5b21b6;">Daily Check-In</div>
                <div style="color:#8b7bb5; font-size:0.8em;">Log your mood today</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown("""
            <div class="stat-card" style="background:linear-gradient(135deg,#fce7f3,#fdf2f8);">
                <div style="font-size:2.2em;">📊</div>
                <div style="font-weight:700; color:#9d174d;">Mood Graphs</div>
                <div style="color:#be185d; font-size:0.8em;">View your trends</div>
            </div>""", unsafe_allow_html=True)
        with col3:
            st.markdown("""
            <div class="stat-card" style="background:linear-gradient(135deg,#ecfdf5,#d1fae5);">
                <div style="font-size:2.2em;">🤖</div>
                <div style="font-weight:700; color:#065f46;">AI Suggestions</div>
                <div style="color:#047857; font-size:0.8em;">Personalized tips</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### ⚙️ Privacy Settings")
        consent = st.toggle("Allow counselor to be notified if my mood is critically low")
        if consent:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET consent_flag=1 WHERE user_id=?", (user['user_id'],))
            conn.commit()
            conn.close()
            st.success("✅ Consent enabled.")

    elif page == "checkin":
        from scripts.student import show_checkin_page
        show_checkin_page()

    elif page == "graphs":
        from scripts.student import show_graphs_page
        show_graphs_page()

    elif page == "sos":
        from scripts.student import show_sos_page
        show_sos_page()

    elif page == "community":
        st.markdown(
            "<div style='background:linear-gradient(135deg,rgba(124,58,237,0.08),rgba(196,132,252,0.08));"
            "border-radius:20px; padding:25px 30px;"
            "border:1px solid rgba(167,139,250,0.25); margin-bottom:25px;'>"
            "<h1 style='color:#5b21b6; margin:0; font-size:1.8em;'>💬 Community Board</h1>"
            "<p style='color:#7c6b9e; margin:8px 0 0 0;'>Share anonymously. Support each other.</p>"
            "</div>",
            unsafe_allow_html=True
        )
        conn = get_connection()
        cursor = conn.cursor()
        post_text = st.text_area("Share how you are feeling anonymously...", height=100)
        if st.button("Post Anonymously", key="post_btn"):
            if post_text.strip():
                cursor.execute('''
                    INSERT INTO community_posts (anonymous_id, content)
                    VALUES (?, ?)
                ''', (user['anonymous_id'], post_text))
                conn.commit()
                st.success("✅ Posted anonymously!")
                st.rerun()
        cursor.execute('''
            SELECT anonymous_id, content, timestamp
            FROM community_posts
            WHERE is_flagged=0
            ORDER BY timestamp DESC LIMIT 20
        ''')
        posts = cursor.fetchall()
        conn.close()
        st.markdown("### Recent Posts")
        if posts:
            for post in posts:
                st.markdown(
                    "<div style='background:rgba(255,255,255,0.6); border-radius:14px; padding:15px;"
                    "border:1px solid rgba(167,139,250,0.25); margin-bottom:10px;'>"
                    "<p style='color:#5b21b6; font-weight:600; margin:0 0 5px 0; font-size:0.85em;'>"
                    + post['anonymous_id'] + " • " + str(post['timestamp'])[:16] + "</p>"
                    "<p style='color:#3b1f6e; margin:0;'>" + post['content'] + "</p>"
                    "</div>",
                    unsafe_allow_html=True
                )
        else:
            st.info("No posts yet. Be the first to share!")


def show_counselor_dashboard_page(user):
    with st.sidebar:
        st.markdown("""
        <div style='text-align:center; padding:10px 0;'>
            <span style='font-size:2em;'>🧠</span>
            <h2 style='color:#5b21b6; margin:5px 0; font-size:1.3em;'>MindTrack</h2>
        </div>
        """, unsafe_allow_html=True)
        st.divider()
        st.markdown(
            "<div style='background:rgba(255,255,255,0.6); border-radius:14px;"
            "padding:14px; border:1px solid rgba(167,139,250,0.3); margin-bottom:12px;'>"
            "<div style='color:#8b7bb5; font-size:0.75em; font-weight:500;'>ANONYMOUS ID</div>"
            "<div style='color:#5b21b6; font-size:1em; font-weight:700;'>" + user['anonymous_id'] + "</div>"
            "<div style='margin-top:6px;'>"
            "<span style='background:linear-gradient(135deg,#065f46,#047857);"
            "color:white; border-radius:20px; padding:3px 12px; font-size:0.72em; font-weight:600;'>"
            "COUNSELOR</span></div></div>",
            unsafe_allow_html=True
        )
        if st.button("🏫  Dashboard", key="c_nav_home"):
            st.session_state.current_page = "home"
            st.rerun()
        if st.button("📄  Weekly Report", key="c_nav_report"):
            st.session_state.current_page = "report"
            st.rerun()
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪  Logout", key="c_logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.current_page = "home"
            st.rerun()

    from scripts.counselor import show_counselor_dashboard
    from database import check_and_create_alerts

    page = st.session_state.current_page

    if page == "home":
        check_and_create_alerts()
        show_counselor_dashboard()

    elif page == "report":
        st.markdown(
            "<div style='background:linear-gradient(135deg,rgba(124,58,237,0.08),rgba(196,132,252,0.08));"
            "border-radius:20px; padding:25px 30px;"
            "border:1px solid rgba(167,139,250,0.25); margin-bottom:25px;'>"
            "<h1 style='color:#5b21b6; margin:0; font-size:1.8em;'>📄 Weekly Report</h1>"
            "<p style='color:#7c6b9e; margin:8px 0 0 0;'>Generate and download the weekly PDF report.</p>"
            "</div>",
            unsafe_allow_html=True
        )
        if st.button("Generate PDF Report", key="gen_report"):
            from reports import generate_weekly_report
            filename = generate_weekly_report()
            st.success("✅ Report generated: " + filename)
            with open(filename, "rb") as f:
                st.download_button(
                    label="⬇️ Download PDF Report",
                    data=f,
                    file_name=filename,
                    mime="application/pdf",
                    key="download_report"
                )


def main():
    if not st.session_state.logged_in:
        show_login()
    else:
        user = st.session_state.user
        if user['role'] == 'student':
            show_student_dashboard(user)
        else:
            show_counselor_dashboard_page(user)


if __name__ == "__main__":
    main()