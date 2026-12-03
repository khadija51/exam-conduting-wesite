import streamlit as st
import datetime
import pandas as pd
from database import init_db, add_user, authenticate_user, save_result, get_all_results

# --- INITIALIZATION ---
# Initialize the database when the app starts
init_db()

# Set page configuration to look like a modern website
st.set_page_config(page_title="ExamDesk", page_icon="📝", layout="centered")

# Custom CSS to make it look closer to your screenshots
st.markdown("""
<style>
    .stButton>button {
        background-color: #E65100; 
        color: white; 
        border-radius: 8px; 
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #FF6D00;
        color: white;
    }
    .main-title {
        color: #1E293B;
        font-family: serif;
    }
</style>
""", unsafe_allow_html=True)


# --- SESSION STATE MANAGEMENT ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = ""
if 'role' not in st.session_state:
    st.session_state.role = ""
if 'exam_started' not in st.session_state:
    st.session_state.exam_started = False

# --- QUESTIONS DATA ---
# You can add as many questions here as you want!
QUESTIONS = [
    {
        "question": "What is the capital of France?",
        "options": ["Berlin", "Madrid", "Paris", "Rome"],
        "answer": "Paris"
    },
    {
        "question": "Which planet is known as the Red Planet?",
        "options": ["Earth", "Mars", "Jupiter", "Venus"],
        "answer": "Mars"
    },
    {
        "question": "What is 5 + 7?",
        "options": ["10", "11", "12", "13"],
        "answer": "12"
    }
]

# --- LOGOUT FUNCTION ---
def logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""
    st.session_state.exam_started = False
    st.rerun()

# --- LOGIN / SIGNUP PAGE ---
def login_page():
    st.markdown("<h1 style='text-align: center; color: #1E293B;'>📝 ExamDesk</h1>", unsafe_allow_html=True)
    st.write("---")
    
    tab1, tab2 = st.tabs(["Sign In", "Create Account"])
    
    with tab1:
        st.subheader("Sign in to your account")
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        
        if st.button("Sign In", use_container_width=True):
            role = authenticate_user(login_user, login_pass)
            if role:
                st.session_state.logged_in = True
                st.session_state.username = login_user
                st.session_state.role = role
                st.rerun()
            else:
                st.error("Invalid username or password")
                
    with tab2:
        st.subheader("Create a new account")
        new_user = st.text_input("Choose a Username", key="new_user")
        new_pass = st.text_input("Choose a Password", type="password", key="new_pass")
        role = st.selectbox("Register as:", ["Student", "Teacher"])
        
        if st.button("Create Account", use_container_width=True):
            if len(new_pass) < 6:
                st.warning("Password must be at least 6 characters.")
            elif len(new_user) < 3:
                st.warning("Username must be at least 3 characters.")
            else:
                if add_user(new_user, new_pass, role):
                    st.success("Account created! Please go to the Sign In tab.")
                else:
                    st.error("Username already exists. Try another one.")

# --- STUDENT EXAM PAGE ---
def student_exam():
    st.sidebar.title(f"Welcome, {st.session_state.username}")
    if st.sidebar.button("Logout"):
        logout()

    st.title("📝 General Knowledge Exam")
    st.write("Please answer all questions below. The exam will auto-grade instantly.")

    with st.form("exam_form"):
        user_answers = {}
        for i, q in enumerate(QUESTIONS):
            st.markdown(f"**Question {i+1}: {q['question']}**")
            user_answers[i] = st.radio("Select an option:", q['options'], key=f"q_{i}", label_visibility="collapsed")
            st.write("---")
            
        submit_exam = st.form_submit_button("Submit Exam")

    if submit_exam:
        score = 0
        for i, q in enumerate(QUESTIONS):
            if user_answers[i] == q['answer']:
                score += 1
        
        total = len(QUESTIONS)
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        
        # Save to database
        save_result(st.session_state.username, score, total, current_date)
        
        st.success(f"Exam Submitted! You scored {score} out of {total}.")
        st.balloons()

# --- TEACHER DASHBOARD ---
def teacher_dashboard():
    st.sidebar.title(f"Teacher: {st.session_state.username}")
    if st.sidebar.button("Logout"):
        logout()
        
    st.title("📊 Teacher Dashboard")
    st.write("Here you can see the results of all students who have taken the exam. It supports unlimited students.")
    
    results = get_all_results()
    
    if results:
        # Convert to Pandas DataFrame for a beautiful table
        df = pd.DataFrame(results, columns=["ID", "Student Name", "Score", "Total Questions", "Date & Time"])
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Simple statistics
        st.subheader("Class Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Students Tested", len(df))
        with col2:
            avg_score = (df["Score"] / df["Total Questions"] * 100).mean()
            st.metric("Average Score", f"{avg_score:.1f}%")
            
    else:
        st.info("No students have taken the exam yet.")

# --- MAIN APP ROUTING ---
if not st.session_state.logged_in:
    login_page()
else:
    if st.session_state.role == "Student":
        student_exam()
    elif st.session_state.role == "Teacher":
        teacher_dashboard()
