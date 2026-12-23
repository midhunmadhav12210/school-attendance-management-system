import streamlit as st
import pandas as pd
import bcrypt

from datetime import date, timedelta
from db import get_connection

st.set_page_config(
    page_title="AIPA Attendance",
    page_icon="📚",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
/* Keep Material icon fonts intact */
[data-testid="stIconMaterial"],
.material-icons,
[class*="material-symbols"] {
    font-family: "Material Symbols Rounded", "Material Icons" !important;
}

/* Times New Roman font everywhere (icons excluded) */
html, body, .stApp,
.stApp *:not([data-testid="stIconMaterial"]):not(.material-icons):not([class*="material-symbols"]) {
    font-family: "Times New Roman", Times, serif !important;
}

/* Black text everywhere (icons excluded) */
.stApp,
.stApp *:not([data-testid="stIconMaterial"]):not(.material-icons):not([class*="material-symbols"]),
[data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-icons):not([class*="material-symbols"]) {
    color: #000000 !important;
}

.stApp {
    background: #F1F5F9;
}

/* Light sidebar so black text stays readable */
[data-testid="stSidebar"] {
    background: #DBEAFE;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 15px;
    border-radius: 12px;
}

/* Form controls, buttons, and dropdowns */
input, textarea, select, button,
[data-baseweb="select"] * {
    color: #000000 !important;
    font-family: "Times New Roman", Times, serif !important;
}
</style>
""", unsafe_allow_html=True)


# ---------- DATABASE ----------
def query(sql, values=()):
    con = get_connection()
    cur = con.cursor(dictionary=True)
    cur.execute(sql, values)
    data = cur.fetchall()
    cur.close()
    con.close()
    return data


def execute(sql, values=()):
    con = get_connection()
    cur = con.cursor()
    cur.execute(sql, values)
    con.commit()
    cur.close()
    con.close()


# ---------- LOGIN ----------
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:

    st.title("📚 AIPA Attendance Management")
    st.caption("Smart Attendance Portal")

    st.markdown("---")

    role = st.selectbox(
        "Select Login Type",
        ["Teacher", "Student"]
    )

    username = st.text_input("Username")

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login", type="primary"):

        users = query("""
            SELECT * FROM app_user
            WHERE username=%s
        """, (username.strip(),))

        if (
            users
            and users[0]["role"] == role.lower()
            and bcrypt.checkpw(
                password.encode(),
                users[0]["password_hash"].encode()
            )
        ):
            st.session_state.user = users[0]
            st.rerun()
        else:
            st.error("Invalid username or password")

    st.stop()


user = st.session_state.user


# ---------- SIDEBAR ----------
with st.sidebar:

    st.title("📚 AIPA PORTAL")

    st.write("Welcome!")
    st.write(user["username"])

    if st.button("Logout"):
        st.session_state.user = None
        st.rerun()


# ==================================================
# TEACHER SECTION
# ==================================================

if user["role"] == "teacher":

    st.title("👨‍🏫 Teacher Dashboard")

    menu = st.sidebar.radio(
        "Menu",
        [
            "Dashboard",
            "Mark Attendance",
            "Edit Attendance",
            "Students",
            "Reports"
        ]
    )

    # ---------- DASHBOARD ----------
    if menu == "Dashboard":

        today = date.today()

        total = query("""
            SELECT COUNT(*) AS n
            FROM student
            WHERE is_active=TRUE
        """)[0]["n"]

        records = query("""
            SELECT status
            FROM attendance
            WHERE attendance_date=%s
        """, (today,))

        present = sum(
            r["status"] == "Present" for r in records
        )

        absent = sum(
            r["status"] == "Absent" for r in records
        )

        late = sum(
            r["status"] == "Late" for r in records
        )

        a, b, c, d = st.columns(4)

        a.metric("Total Students", total)
        b.metric("Present", present)
        c.metric("Absent", absent)
        d.metric("Late", late)

        st.subheader("Today's Attendance")

        st.dataframe(
            pd.DataFrame(query("""
                SELECT s.student_name,
                       a.attendance_date,
                       a.status
                FROM attendance a
                JOIN student s
                ON s.student_id=a.student_id
                WHERE a.attendance_date=%s
                ORDER BY s.student_name
            """, (today,))),
            use_container_width=True,
            hide_index=True
        )

    # ---------- MARK ATTENDANCE ----------
    elif menu == "Mark Attendance":

        st.header("📝 Upload Attendance")

        selected_date = st.date_input(
            "Select Attendance Date",
            date.today()
        )

        students = query("""
            SELECT student_id, admission_no, student_name
            FROM student
            WHERE is_active=TRUE
            ORDER BY student_name
        """)

        old = query("""
            SELECT student_id, status
            FROM attendance
            WHERE attendance_date=%s
        """, (selected_date,))

        old_map = {
            r["student_id"]: r["status"]
            for r in old
        }

        df = pd.DataFrame(students)

        if not df.empty:

            df["Status"] = df["student_id"].map(
                lambda x: old_map.get(x, "Present")
            )

            edited = st.data_editor(
                df,
                hide_index=True,
                disabled=[
                    "student_id",
                    "admission_no",
                    "student_name"
                ],
                column_config={
                    "Status": st.column_config.SelectboxColumn(
                        options=[
                            "Present",
                            "Absent",
                            "Late",
                            "Leave"
                        ]
                    )
                },
                use_container_width=True
            )

            if st.button("Save Attendance", type="primary"):

                con = get_connection()
                cur = con.cursor()

                for _, row in edited.iterrows():

                    cur.execute("""
                        INSERT INTO attendance
                        (student_id, attendance_date,
                         status, marked_by)
                        VALUES (%s, %s, %s, %s)

                        ON DUPLICATE KEY UPDATE
                        status=VALUES(status),
                        marked_by=VALUES(marked_by)
                    """, (
                        int(row["student_id"]),
                        selected_date,
                        row["Status"],
                        user["teacher_id"]
                    ))

                con.commit()
                cur.close()
                con.close()

                st.success("Attendance saved!")
                st.rerun()

    # ---------- EDIT ATTENDANCE ----------
    elif menu == "Edit Attendance":

        st.header("✏️ Edit Attendance")

        selected_date = st.date_input(
            "Choose Date",
            date.today(),
            key="edit_date"
        )

        records = query("""
            SELECT a.student_id,
                   s.student_name,
                   a.status
            FROM attendance a
            JOIN student s
            ON s.student_id=a.student_id
            WHERE a.attendance_date=%s
            ORDER BY s.student_name
        """, (selected_date,))

        if records:

            df = pd.DataFrame(records)

            edited = st.data_editor(
                df,
                hide_index=True,
                disabled=["student_id", "student_name"],
                column_config={
                    "status": st.column_config.SelectboxColumn(
                        options=[
                            "Present",
                            "Absent",
                            "Late",
                            "Leave"
                        ]
                    )
                },
                use_container_width=True
            )

            if st.button("Update Attendance"):

                for _, row in edited.iterrows():

                    execute("""
                        UPDATE attendance
                        SET status=%s
                        WHERE student_id=%s
                        AND attendance_date=%s
                    """, (
                        row["status"],
                        int(row["student_id"]),
                        selected_date
                    ))

                st.success("Attendance updated!")
                st.rerun()

        else:
            st.info("No attendance records for this date.")

    # ---------- STUDENTS ----------
    elif menu == "Students":

        st.header("👨‍🎓 Student Management")

        tab1, tab2 = st.tabs([
            "All Students",
            "Add Student"
        ])

        with tab1:

            students = query("""
                SELECT student_id,
                       admission_no,
                       student_name,
                       is_active
                FROM student
                ORDER BY student_name ASC
            """)

            df = pd.DataFrame(students)

            if not df.empty:

                search = st.text_input("Search student")

                if search:
                    df = df[
                        df["student_name"].str.contains(
                            search,
                            case=False,
                            na=False
                        )
                    ]

                st.dataframe(
                    df,
                    hide_index=True,
                    use_container_width=True
                )

        with tab2:

            name = st.text_input("Student Name")
            admission = st.text_input("Admission Number")

            if st.button("Add Student"):

                if name.strip() and admission.strip():

                    hashed = bcrypt.hashpw(
                        b"Welcome@123",
                        bcrypt.gensalt()
                    ).decode()

                    con = get_connection()
                    cur = con.cursor()

                    try:

                        cur.execute("""
                            INSERT INTO student
                            (admission_no, student_name)
                            VALUES (%s, %s)
                        """, (
                            admission.strip(),
                            name.strip()
                        ))

                        student_id = cur.lastrowid

                        cur.execute("""
                            INSERT INTO app_user
                            (username, password_hash,
                             role, student_id)
                            VALUES (%s, %s, 'student', %s)
                        """, (
                            admission.strip(),
                            hashed,
                            student_id
                        ))

                        con.commit()

                        st.success("Student added successfully!")
                        st.info(
                            "Username: " + admission.strip()
                            + " | Temporary password: Welcome@123"
                        )

                    except Exception as e:
                        con.rollback()
                        st.error(str(e))

                    finally:
                        cur.close()
                        con.close()

                else:
                    st.warning("Enter student name and admission number.")

    # ---------- REPORTS ----------
    elif menu == "Reports":

        st.header("📊 Attendance Reports")

        period = st.selectbox(
            "Report Period",
            ["Daily", "Weekly", "Monthly", "Custom"]
        )

        today = date.today()

        if period == "Daily":
            start, end = today, today

        elif period == "Weekly":
            start = today - timedelta(days=today.weekday())
            end = today

        elif period == "Monthly":
            start = today.replace(day=1)
            end = today

        else:
            c1, c2 = st.columns(2)

            start = c1.date_input(
                "From Date",
                today.replace(day=1)
            )

            end = c2.date_input(
                "To Date",
                today
            )

        if start > end:
            st.error("Invalid date range.")
            st.stop()

        records = query("""
            SELECT s.student_id,
                   s.student_name,
                   s.admission_no,
                   a.status
            FROM student s
            LEFT JOIN attendance a
            ON s.student_id=a.student_id
            AND a.attendance_date BETWEEN %s AND %s
            WHERE s.is_active=TRUE
            ORDER BY s.student_name
        """, (start, end))

        df = pd.DataFrame(records)

        if not df.empty:

            search = st.text_input("Filter student name")

            if search:
                df = df[
                    df["student_name"].str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ]

            report = df.groupby(
                ["student_id", "student_name", "admission_no"],
                as_index=False
            ).agg(
                Total_Days=("status", "count"),
                Present=("status", lambda x: (x == "Present").sum()),
                Absent=("status", lambda x: (x == "Absent").sum()),
                Late=("status", lambda x: (x == "Late").sum()),
                Leave=("status", lambda x: (x == "Leave").sum())
            )

            report["Percentage"] = (
                (report["Present"] + report["Late"])
                / report["Total_Days"].replace(0, 1) * 100
            ).round(2)

            st.dataframe(
                report,
                hide_index=True,
                use_container_width=True
            )

            st.bar_chart(
                report.set_index("student_name")[
                    ["Present", "Absent", "Late", "Leave"]
                ]
            )

            st.download_button(
                "Download CSV Report",
                report.to_csv(index=False),
                "AIPA_Attendance.csv",
                "text/csv"
            )


# ==================================================
# STUDENT SECTION
# ==================================================

elif user["role"] == "student":

    student_id = user["student_id"]

    student = query("""
        SELECT * FROM student
        WHERE student_id=%s
    """, (student_id,))[0]

    st.title("🎓 Student Dashboard")
    st.subheader(student["student_name"])

    menu = st.sidebar.radio(
        "Menu",
        ["My Dashboard", "My Attendance"]
    )

    records = query("""
        SELECT attendance_date, status
        FROM attendance
        WHERE student_id=%s
        ORDER BY attendance_date DESC
    """, (student_id,))

    df = pd.DataFrame(records)

    if menu == "My Dashboard":

        total = len(df)

        present = (
            (df["status"] == "Present").sum()
            if total else 0
        )

        absent = (
            (df["status"] == "Absent").sum()
            if total else 0
        )

        late = (
            (df["status"] == "Late").sum()
            if total else 0
        )

        leave = (
            (df["status"] == "Leave").sum()
            if total else 0
        )

        percentage = (
            (present + late) / total * 100
            if total else 0
        )

        a, b, c, d = st.columns(4)

        a.metric("Total Days", total)
        b.metric("Present", present)
        c.metric("Absent", absent)
        d.metric("Attendance %", f"{percentage:.2f}%")

        st.subheader("Attendance Progress")

        st.progress(min(percentage / 100, 1.0))

        st.write("Late:", late, "| Leave:", leave)

    elif menu == "My Attendance":

        st.header("📅 My Attendance History")

        period = st.selectbox(
            "Select Period",
            ["Weekly", "Monthly", "All Time", "Custom"]
        )

        today = date.today()

        if period == "Weekly":
            start = today - timedelta(days=today.weekday())
            end = today

        elif period == "Monthly":
            start = today.replace(day=1)
            end = today

        elif period == "All Time":
            start = date(2000, 1, 1)
            end = today

        else:
            c1, c2 = st.columns(2)

            start = c1.date_input(
                "From Date",
                today.replace(day=1),
                key="student_from"
            )

            end = c2.date_input(
                "To Date",
                today,
                key="student_to"
            )

        if start > end:
            st.error("Invalid date range.")
            st.stop()

        history = pd.DataFrame(query("""
            SELECT attendance_date AS Date,
                   status AS Status
            FROM attendance
            WHERE student_id=%s
            AND attendance_date BETWEEN %s AND %s
            ORDER BY attendance_date DESC
        """, (student_id, start, end)))

        if not history.empty:
            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No attendance records found.")
