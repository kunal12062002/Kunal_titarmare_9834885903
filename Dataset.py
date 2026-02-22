# =====================================================
# EduInsight Dataset Generator — CLEAN VERSION
# =====================================================

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

np.random.seed(42)

# -----------------------------
# CONFIG
# -----------------------------
n_students = 300

teachers = [
    "Anita Sharma",
    "Ravi Kulkarni",
    "Meera Joshi",
    "Suresh Patel",
    "Leena Rao"
]

sections = ["A", "B", "C"]

subjects = ["Math", "Science", "English", "History", "Computer"]

start_date = datetime(2025, 1, 1)
days = 120   # 4 months

# -----------------------------
# DATA GENERATION
# -----------------------------
rows = []

for day_offset in range(days):

    date = start_date + timedelta(days=day_offset)

    for student_id in range(1, n_students + 1):

        teacher = np.random.choice(teachers)
        section = np.random.choice(sections)
        subject = np.random.choice(subjects)

        gender = np.random.choice(["Male", "Female"])

        # Academic logic
        study_hours = round(np.random.uniform(1,6),2)
        score = np.clip(
            np.random.normal(65 + study_hours*2,10),
            20,100
        )

        # Attendance
        attendance = np.random.choice(
            ["Present","Absent","Late"],
            p=[0.85,0.05,0.10]
        )

        late_minutes = (
            int(np.random.exponential(5))
            if attendance=="Late" else 0
        )

        # Digital engagement
        lms_login_count = np.random.poisson(3)
        ai_tool_usage = np.random.choice(
            ["Yes","No"],
            p=[0.4,0.6]
        )

        # Teacher attribute
        teaching_experience = np.random.randint(2,20)

        # Risk logic
        risk_prob = 0.003 + (attendance=="Absent")*0.02
        attrition_flag = np.random.choice(
            [0,1],
            p=[1-risk_prob,risk_prob]
        )

        rows.append({
            "date": date.strftime("%Y-%m-%d"),
            "student_id": f"S{student_id:04d}",
            "teacher": teacher,
            "section": section,
            "subject": subject,
            "gender": gender,
            "study_hours": study_hours,
            "score": round(score,1),
            "attendance": attendance,
            "late_minutes": late_minutes,
            "lms_login_count": lms_login_count,
            "ai_tool_usage": ai_tool_usage,
            "teaching_experience": teaching_experience,
            "attrition": attrition_flag
        })

df = pd.DataFrame(rows)

# Score category
df["score_category"] = pd.cut(
    df["score"],
    bins=[0,50,65,80,100],
    labels=["Low","Below Avg","Good","Excellent"]
)

df.to_csv("student_scores.csv", index=False)

print("✅ Clean Dataset Created:", len(df), "rows")