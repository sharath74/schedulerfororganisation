import streamlit as st
import pandas as pd

# Page config and styling
st.set_page_config(page_title="📅 Student Work Schedule", layout="centered")
st.markdown("""
    <style>
    .stApp {
        background-image: linear-gradient(to bottom right, #1e1f2f, #2e3b55);
        background-attachment: fixed;
        background-size: cover;
        color: white;
    }
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #ffc107;
    }
    .stTextInput input {
        background-color: #33334d;
        color: white;
    }
    .stButton>button {
        background-color: #ffc107;
        color: black;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📅 Student Work Schedule Generator")
st.subheader("Assign students to rotating positions — max 20 hours/week")

# Sidebar Navigation
page = st.sidebar.selectbox("Navigate", ["👩‍🎓 Add Students", "🏢 Add Stations", "🧠 Generate Schedule", "📋 View Schedule"])
st.info(f"You are on the **{page}** page.")

# Session State Setup
if "students" not in st.session_state:
    st.session_state.students = []

if "stations" not in st.session_state:
    st.session_state.stations = {}

# 👩‍🎓 Add Students
if page == "👩‍🎓 Add Students":
    st.header("➕ Load or Add Students")
    uploaded_file = st.file_uploader("📤 Upload CSV of students (name, hours)", type="csv")
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.session_state.students = df.to_dict(orient="records")
        st.success("✅ Students loaded from CSV!")

    with st.form("student_form", clear_on_submit=True):
        name = st.text_input("👤 Student Name")
        hours = st.number_input("⏱️ Max Weekly Hours", min_value=1, max_value=20, value=20)
        submitted = st.form_submit_button("Add Student")
        if submitted:
            st.session_state.students.append({"name": name, "hours": hours})
            st.success(f"✅ Added {name} with {hours} hrs/week")

    if st.session_state.students:
        st.subheader("📋 Current Students")
        st.dataframe(pd.DataFrame(st.session_state.students))

# 🏢 Add Stations
elif page == "🏢 Add Stations":
    st.header("🏗️ Add Station and Staffing Requirements")
    default_stations = {
        "Grill": (2, 2),
        "Pizza": (2, 2),
        "Bowls": (1, 1),
        "Dishes": (4, 5),
        "Desserts": (2, 2),
        "Action": (3, 3),
        "Kitchen Help": (2, 2),
        "Choolah": (3, 3),
    }

    for station, (min_people, max_people) in default_stations.items():
        col1, col2 = st.columns(2)
        with col1:
            min_val = st.number_input(f"👥 {station} - Min", value=min_people, min_value=1, key=f"{station}_min")
        with col2:
            max_val = st.number_input(f"{station} - Max", value=max_people, min_value=min_val, key=f"{station}_max")
        st.session_state.stations[station] = {"min": min_val, "max": max_val}

    if st.session_state.stations:
        st.subheader("📋 Station Requirements")
        station_data = [{"Station": k, "Min": v["min"], "Max": v["max"]} for k, v in st.session_state.stations.items()]
        st.dataframe(pd.DataFrame(station_data))

# 🧠 Generate Schedule
# 🧠 Generate Schedule
elif page == "🧠 Generate Schedule":
    st.header("🧠 Generate Weekly Work Schedule (Choolah closed on weekends)")

    students = st.session_state.students
    stations = st.session_state.stations

    # Show the button regardless, but disable it if prerequisites are missing
    generate = st.button("⚙️ Generate Schedule", disabled=not (students and stations))

    if not students or not stations:
        st.warning("❗ Please add students and station info first.")

    if generate and students and stations:
        week_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        shifts = [("6AM–10AM", 6), ("10AM–2PM", 10), ("2PM–6PM", 14), ("6PM–10PM", 18)]

        total_shifts = []
        for day in week_days:
            for shift_time, _ in shifts:
                for station, limits in stations.items():
                    if station == "Choolah" and day in ["Saturday", "Sunday"]:
                        continue
                    avg_staff = (limits["min"] + limits["max"]) // 2
                    for _ in range(avg_staff):
                        total_shifts.append({
                            "Day": day,
                            "Time": shift_time,
                            "Station": station,
                            "Hours": 4
                        })

        schedule = []
        student_hours = {s["name"]: s["hours"] for s in students}
        student_list = list(student_hours.keys())
        student_idx = 0

        for shift in total_shifts:
            assigned = False
            attempts = 0
            while not assigned and attempts < len(student_list):
                student = student_list[student_idx % len(student_list)]
                if student_hours[student] >= 4:
                    schedule.append({
                        "Student": student,
                        "Day": shift["Day"],
                        "Time": shift["Time"],
                        "Station": shift["Station"],
                        "Hours": 4
                    })
                    student_hours[student] -= 4
                    assigned = True
                student_idx += 1
                attempts += 1

        if schedule:
            schedule_df = pd.DataFrame(schedule)
            st.session_state.final_schedule = schedule_df
            st.success("✅ Schedule generated successfully!")
            st.dataframe(schedule_df)
        else:
            st.error("⚠️ Not enough student hours to fulfill schedule.")


# 📋 View Schedule
elif page == "📋 View Schedule":
    st.header("📅 Weekly Schedule Overview")

    if "final_schedule" in st.session_state:
        df = st.session_state.final_schedule

        # Group by Day and display separately
        for day in df["Day"].unique():
            st.subheader(f"📆 {day}")
            day_df = df[df["Day"] == day][["Student", "Time", "Station", "Hours"]]
            st.dataframe(day_df, use_container_width=True)

        # Download full schedule
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Full Schedule as CSV", csv, "weekly_schedule.csv", "text/csv")
    else:
        st.info("❗ Please generate a schedule first.")
