# =====================================================
# EduInsight — Industry Level Student Analytics Dashboard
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
# NEON DARK THEME
# -----------------------------------------------------
st.markdown("""
<style>
.stApp{
background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);
color:white;
}
[data-testid="stSidebar"]{
background:linear-gradient(180deg,#020024,#090979,#000000);
}
h1,h2,h3{color:#00F5FF;}

[data-testid="metric-container"]{
background:rgba(255,255,255,0.05);
border-radius:15px;
padding:15px;
box-shadow:0 0 15px #00F5FF;
}

.stButton>button{
background:linear-gradient(90deg,#00F5FF,#ff00ff);
color:white;
border:none;
border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------
# LOAD DATA
# -----------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("student_scores.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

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
            st.error("Invalid Credentials")

if not st.session_state.logged:
    login()
    st.stop()

# -----------------------------------------------------
# SIDEBAR
# -----------------------------------------------------
st.sidebar.title("🚀 EduInsight AI")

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
    st.session_state.logged=False
    st.rerun()

# -----------------------------------------------------
# FILTERS
# -----------------------------------------------------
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

if len(date_range)==2:
    filtered = filtered[
        (filtered.date>=pd.to_datetime(date_range[0])) &
        (filtered.date<=pd.to_datetime(date_range[1]))
    ]

# -----------------------------------------------------
# KPI CALCULATION
# -----------------------------------------------------
def compute_kpis(data):
    return {
        "students":data.student_id.nunique(),
        "avg_score":round(data.score.mean(),2),
        "attendance":round((data.attendance=="Present").mean()*100,2),
        "study_hours":round(data.study_hours.mean(),2),
        "ai_usage":round((data.ai_tool_usage=="Yes").mean()*100,2),
        "risk":data[data.attrition==1].student_id.nunique()
    }

kpi = compute_kpis(filtered)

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
if page=="Executive Overview":

    st.title("🏫 Executive Overview")

    c1,c2,c3,c4,c5,c6 = st.columns(6)

    c1.metric("👨‍🎓Students",kpi["students"])
    c2.metric("📊 Avg Score",kpi["avg_score"])
    c3.metric("📅 Attendance %",kpi["attendance"])
    c4.metric("⏱ Study Hours",kpi["study_hours"])
    c5.metric("🤖 AI Usage %",kpi["ai_usage"])
    c6.metric("⚠ Risk Students",kpi["risk"])

    trend = (
        filtered.set_index("date")
        .resample("W")
        .score.mean()
        .reset_index()
    )

    trend["score"]=trend.score.rolling(3).mean()

    fig=px.line(trend,x="date",y="score",
                title="Performance Trend")

    st.plotly_chart(neon_chart(fig),use_container_width=True)

# =====================================================
# STUDENT ANALYTICS (UPDATED)
# =====================================================
elif page=="Student Analytics":

    st.title("🎓 Student Analytics")

    # Score Distribution
    fig1 = px.box(
        filtered,
        x="subject",
        y="score",
        color="gender",
        title="Score Distribution by Subject"
    )
    st.plotly_chart(neon_chart(fig1),use_container_width=True)

    # Subject Performance
    subject_perf = (
        filtered.groupby("subject")
        .score.mean()
        .reset_index()
        .sort_values("score")
    )

    fig2 = px.scatter(
    subject_perf,
    x="score",
    y="subject",
    title="Subject Performance Dot Plot"
)

    st.plotly_chart(neon_chart(fig2), use_container_width=True)

    # Heatmap
    heat = filtered.pivot_table(
        values="score",
        index="section",
        columns="subject",
        aggfunc="mean"
    )

    fig3 = px.imshow(
        heat,
        text_auto=True,
        title="Section vs Subject Performance"
    )

    st.plotly_chart(neon_chart(fig3),use_container_width=True)

    # Top Students
    st.subheader("🏆 Top Performing Students")

    top_students = (
        filtered.sort_values("score",ascending=False)
        .head(10)[["student_id","subject","score","study_hours"]]
    )

    st.dataframe(top_students,use_container_width=True)

# =====================================================
# TEACHER ANALYTICS
# =====================================================
elif page == "Teacher Analytics":

    st.title("👩‍🏫 Teacher Performance")

    teacher_perf = filtered.groupby("teacher").score.mean().reset_index()

    fig = px.scatter(
        teacher_perf,
        x="score",
        y="teacher",
        size="score",
        title="Average Score by Teacher (Lollipop)"
    )

    for i, row in teacher_perf.iterrows():
        fig.add_shape(
            type="line",
            x0=0, x1=row["score"],
            y0=i, y1=i,
            line=dict(width=2)
        )

    st.plotly_chart(neon_chart(fig), use_container_width=True)

    # Aggregate Experience vs Performance
    exp_perf = (
        filtered.groupby(["teacher", "teaching_experience"])
        .score.mean()
        .reset_index()
    )

    fig2 = px.line(
        exp_perf,
        x="teaching_experience",
        y="score",
        color="teacher",
        markers=True,
        title="Experience vs Performance Trend"
    )

    st.plotly_chart(neon_chart(fig2), use_container_width=True)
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

    # LMS Usage vs Performance (Aggregated)
    lms_perf = (
        filtered.groupby("lms_login_count")
        .score.mean()
        .reset_index()
    )

    fig2 = px.line(
        lms_perf,
        x="lms_login_count",
        y="score",
        markers=True,
        title="Average Score vs LMS Usage"
    )

    st.plotly_chart(neon_chart(fig2), use_container_width=True)

# =====================================================
# AI INSIGHTS
# =====================================================
elif page=="AI Insights":

    st.title("🤖 AI Insights")

    if st.button("Generate Insights"):

        weak_subject=filtered.groupby("subject").score.mean().idxmin()
        best_teacher=filtered.groupby("teacher").score.mean().idxmax()

        st.success(f"""
Average Score: {kpi['avg_score']}
Weak Subject: {weak_subject}
Best Teacher: {best_teacher}
AI Adoption: {kpi['ai_usage']}%
Students at Risk: {kpi['risk']}
""")

# -----------------------------------------------------
# FOOTER
# -----------------------------------------------------
st.markdown("""
<hr>
<center style="color:#00F5FF">
EduInsight AI Analytics Platform • Industry Dashboard 🚀
</center>
""",unsafe_allow_html=True)