# =====================================================
# EduInsight — Student Analytics Dashboard (FINAL UI)
# =====================================================

import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------
st.set_page_config(
    page_title="EduInsight Dashboard",
    page_icon="📊",
    layout="wide"
)

# -----------------------------------------------------
# CUSTOM NEON THEME
# -----------------------------------------------------
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
    color:white;
}

[data-testid="stSidebar"]{
    background: linear-gradient(180deg,#020024,#090979,#000000);
}

h1,h2,h3{
    color:#00F5FF;
}

[data-testid="metric-container"]{
    background:rgba(255,255,255,0.05);
    padding:15px;
    border-radius:15px;
    box-shadow:0 0 15px #00F5FF;
}

[data-testid="metric-container"]:hover{
    box-shadow:0 0 25px #ff00ff;
    transform:scale(1.03);
}

.stButton>button{
    background:linear-gradient(90deg,#00F5FF,#ff00ff);
    color:white;
    border-radius:10px;
    border:none;
    font-weight:bold;
}

[data-testid="stDataFrame"]{
    background:rgba(0,0,0,0.4);
    border-radius:10px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------
# LOAD DATA
# -----------------------------------------------------
@st.cache_data
def load_data():
    return pd.read_csv("student_scores.csv", parse_dates=["date"])

df = load_data()

# -----------------------------------------------------
# LOGIN SYSTEM
# -----------------------------------------------------
if "logged" not in st.session_state:
    st.session_state.logged = False

def login():
    st.title("🔐 EduInsight Login")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if user == "admin" and pwd == "123":
            st.session_state.logged = True
            st.rerun()
        else:
            st.error("Invalid credentials")

if not st.session_state.logged:
    login()
    st.stop()

# -----------------------------------------------------
# SIDEBAR
# -----------------------------------------------------
st.sidebar.markdown(
"""
<h2 style='text-align:center;color:#00F5FF'>
🚀 EduInsight AI
</h2>
""",
unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Navigation",
    [
        "Executive Overview",
        "Student Analytics",
        "Teacher Analytics",
        "Attendance & Risk",
        "Digital Learning",
        "AI Insights"
    ]
)

if st.sidebar.button("Logout"):
    st.session_state.logged = False
    st.rerun()

# -----------------------------------------------------
# FILTERS
# -----------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.subheader("Filters")

teacher_filter = st.sidebar.multiselect("Teacher", df.teacher.unique())
section_filter = st.sidebar.multiselect("Section", df.section.unique())
subject_filter = st.sidebar.multiselect("Subject", df.subject.unique())

date_range = st.sidebar.date_input(
    "Date Range",
    [df.date.min(), df.date.max()]
)

filtered = df.copy()

if teacher_filter:
    filtered = filtered[filtered.teacher.isin(teacher_filter)]

if section_filter:
    filtered = filtered[filtered.section.isin(section_filter)]

if subject_filter:
    filtered = filtered[filtered.subject.isin(subject_filter)]

if len(date_range) == 2:
    filtered = filtered[
        (filtered.date >= pd.to_datetime(date_range[0])) &
        (filtered.date <= pd.to_datetime(date_range[1]))
    ]

# -----------------------------------------------------
# KPI FUNCTION
# -----------------------------------------------------
def compute_kpis(data):
    return {
        "students": data.student_id.nunique(),
        "avg_score": round(data.score.mean(),2),
        "attendance": round((data.attendance=="Present").mean()*100,2),
        "study_hours": round(data.study_hours.mean(),2),
        "ai_usage": round((data.ai_tool_usage=="Yes").mean()*100,2),
        "risk": data[data.attrition==1].student_id.nunique()
    }

kpi = compute_kpis(filtered)

# -----------------------------------------------------
# CHART THEME
# -----------------------------------------------------
def neon_chart(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        title_font=dict(color="#00F5FF",size=20)
    )
    return fig

# =====================================================
# EXECUTIVE OVERVIEW
# =====================================================
if page == "Executive Overview":

    st.title("🏫 Executive Overview")

    c1,c2,c3,c4,c5,c6 = st.columns(6)

    c1.metric("👨‍🎓 Students",kpi["students"])
    c2.metric("📊 Avg Score",kpi["avg_score"])
    c3.metric("📅 Attendance %",kpi["attendance"])
    c4.metric("⏱ Study Hours",kpi["study_hours"])
    c5.metric("🤖 AI Usage %",kpi["ai_usage"])
    c6.metric("⚠ Risk Students",kpi["risk"])

    trend = filtered.groupby("date").score.mean().reset_index()

    fig = px.area(trend,x="date",y="score",
                  title="Performance Trend")

    st.plotly_chart(neon_chart(fig),use_container_width=True)

# =====================================================
# STUDENT ANALYTICS
# =====================================================
elif page == "Student Analytics":

    st.title("🎓 Student Analytics")

    fig1 = px.scatter(filtered,
                      x="study_hours",
                      y="score",
                      color="gender",
                      title="Study Hours vs Score")

    st.plotly_chart(neon_chart(fig1),use_container_width=True)

    subject_perf = filtered.groupby("subject").score.mean().reset_index()

    fig2 = px.bar(subject_perf,x="subject",y="score",
                  title="Subject Performance")

    st.plotly_chart(neon_chart(fig2),use_container_width=True)

    fig3 = px.pie(filtered,names="score_category",
                  title="Score Distribution")

    st.plotly_chart(neon_chart(fig3),use_container_width=True)

# =====================================================
# TEACHER ANALYTICS
# =====================================================
elif page == "Teacher Analytics":

    st.title("👩‍🏫 Teacher Performance")

    teacher_perf = filtered.groupby("teacher").score.mean().reset_index()

    fig = px.bar(teacher_perf,x="teacher",y="score",
                 title="Average Score by Teacher")

    st.plotly_chart(neon_chart(fig),use_container_width=True)

    exp_perf = filtered.groupby("teacher").agg({
        "score":"mean",
        "teaching_experience":"mean"
    }).reset_index()

    fig2 = px.scatter(exp_perf,
                      x="teaching_experience",
                      y="score",
                      text="teacher",
                      title="Experience vs Performance")

    st.plotly_chart(neon_chart(fig2),use_container_width=True)

# =====================================================
# ATTENDANCE & RISK
# =====================================================
elif page == "Attendance & Risk":

    st.title("⚠ Attendance & Risk")

    fig = px.histogram(filtered,
                       x="attendance",
                       color="attendance",
                       title="Attendance Distribution")

    st.plotly_chart(neon_chart(fig),use_container_width=True)

    st.subheader("High Risk Students")

    risk_students = filtered[filtered.attrition==1]

    st.dataframe(
        risk_students.sort_values("date",ascending=False),
        use_container_width=True
    )

# =====================================================
# DIGITAL LEARNING
# =====================================================
elif page == "Digital Learning":

    st.title("💻 Digital Learning Analytics")

    fig1 = px.pie(filtered,
                  names="ai_tool_usage",
                  title="AI Tool Usage")

    st.plotly_chart(neon_chart(fig1),use_container_width=True)

    fig2 = px.scatter(filtered,
                      x="lms_login_count",
                      y="score",
                      title="LMS Usage vs Performance")

    st.plotly_chart(neon_chart(fig2),use_container_width=True)

# =====================================================
# AI INSIGHTS
# =====================================================
elif page == "AI Insights":

    st.title("🤖 AI Insights")

    if st.button("Generate Insights"):

        weak_subject = filtered.groupby("subject").score.mean().idxmin()
        best_teacher = filtered.groupby("teacher").score.mean().idxmax()

        st.success(f"""
### 📊 Automated Insights

✅ Average Score: **{kpi['avg_score']}**

📚 Weak Subject: **{weak_subject}**

🏆 Best Teacher: **{best_teacher}**

🤖 AI Adoption: **{kpi['ai_usage']}%**

⚠ Students at Risk: **{kpi['risk']}**

### Recommendations
• Increase support in weak subjects  
• Encourage AI learning adoption  
• Monitor absentee students  
• Replicate top teacher practices
""")

# -----------------------------------------------------
# FOOTER
# -----------------------------------------------------
st.markdown("""
<hr>
<center>
<span style="color:#00F5FF">
EduInsight AI Analytics Platform • Built with Streamlit 🚀
</span>
</center>
""", unsafe_allow_html=True)