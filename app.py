import streamlit as st
import time
from agents import setup_gemini, parse_resume_with_gemini, simulate_job_discovery, generate_cover_letter, generate_interview_questions
from utils import extract_text_from_pdf, send_email

st.set_page_config(page_title="Agentic Job App Ecosystem", page_icon="🌊", layout="wide")

# Load CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Session State Initialization
if "jobs_identified" not in st.session_state:
    st.session_state.jobs_identified = 0
if "successful_dispatches" not in st.session_state:
    st.session_state.successful_dispatches = 0
if "api_fallbacks" not in st.session_state:
    st.session_state.api_fallbacks = 0
if "execution_logs" not in st.session_state:
    st.session_state.execution_logs = []

def log_event(message: str, level: str = "info"):
    st.session_state.execution_logs.append({"msg": message, "level": level})

def render_logs():
    log_html = "<div class='logs-container'>"
    for log in st.session_state.execution_logs:
        log_html += f"<div class='log-entry {log['level']}'>{log['msg']}</div>"
    log_html += "</div>"
    st.markdown("### Execution Logs")
    st.markdown(log_html, unsafe_allow_html=True)

# Dashboard Header
st.markdown("""
<div class='header-container'>
    <div class='header-title'>TOPS Technologies</div>
    <div class='header-subtitle'>Agentic Job Application Ecosystem</div>
</div>
""", unsafe_allow_html=True)

# Live Analytics Suite
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Jobs Identified", st.session_state.jobs_identified)
with col2:
    st.metric("Successful Dispatches", st.session_state.successful_dispatches)
with col3:
    st.metric("API Fallbacks/Skips", st.session_state.api_fallbacks)

# Sidebar and Security
st.sidebar.header("Configuration")

# Secret-First approach for Gemini
gemini_api_key = None
if "gemini" in st.secrets and "api_key" in st.secrets["gemini"]:
    gemini_api_key = st.secrets["gemini"]["api_key"]
else:
    gemini_api_key = st.sidebar.text_input("Gemini API Key", type="password")

if not gemini_api_key:
    st.sidebar.warning("Please provide a Gemini API Key to proceed.")
    st.stop()

setup_gemini(gemini_api_key)

# Gmail Config
gmail_user = st.secrets.get("gmail", {}).get("email", "")
gmail_pass = st.secrets.get("gmail", {}).get("app_password", "")
to_email = st.sidebar.text_input("Target Email (For Simulation)", value=gmail_user)

st.sidebar.markdown("---")
manual_role_input = st.sidebar.text_input("Manual Role Override (Optional)", help="If provided, overrides AI extraction.")
location_pref = st.sidebar.text_input("Preferred Location", value="Remote")

st.markdown("### 📤 Upload Resume")
uploaded_file = st.file_uploader("Choose a PDF Resume", type="pdf")

# Need an empty placeholder so that logs can be updated while the workflow runs.
# We'll use Streamlit's rerunning nature, but since logs are stateful, maybe an empty placeholder for logs?
# Actually, since sleep stops rendering, it's better to render logs with a placeholder
logs_placeholder = st.empty()

if st.button("Start Agentic Workflow"):
    if not uploaded_file:
        st.error("Please upload a resume first.")
    elif not to_email:
        st.error("Please provide a target email address for the simulation.")
    else:
        st.session_state.execution_logs = [] # clear logs for new run
        st.session_state.pop("interview_questions", None)
        log_event("Workflow initiated.", "info")
        
        # Helper to force a re-render of logs without full rerun
        def update_ui():
            with logs_placeholder.container():
                render_logs()
        
        update_ui()
        
        # Step 1: Intelligent Parsing
        log_event("Step 1: Parsing PDF and extracting data...", "info")
        update_ui()
        pdf_bytes = uploaded_file.read()
        try:
            resume_text = extract_text_from_pdf(pdf_bytes)
            extracted_data = parse_resume_with_gemini(resume_text)
            
            if "Fallback" in extracted_data.get("role", ""):
                st.session_state.api_fallbacks += 1
                log_event("Gemini failed/429. Used fallback parser.", "warning")
            else:
                log_event("Successfully parsed resume with Gemini.", "success")
            
            role = manual_role_input if manual_role_input else extracted_data.get("role", "Software Engineer")
            skills = extracted_data.get("skills", [])
            experience_level = extracted_data.get("experience_level", "Mid-Level")
            
            log_event(f"Identified Role: {role} | Experience: {experience_level}", "info")
            log_event(f"Identified Skills: {', '.join(skills)}", "info")
            update_ui()
            
            # Step 2: Simulated Discovery
            log_event("Step 2: Simulating Job Discovery...", "info")
            update_ui()
            time.sleep(1) # just for dramatic effect
            jobs = simulate_job_discovery(role, location_pref)
            st.session_state.jobs_identified += len(jobs)
            log_event(f"Found {len(jobs)} mock opportunities.", "success")
            update_ui()
            
            # Step 3: The Dispatch Loop
            log_event("Step 3: Starting Dispatch Loop...", "info")
            update_ui()
            for i, job in enumerate(jobs, 1):
                log_event(f"Processing Job {i}: {job['title']} at {job['company']}", "info")
                update_ui()
                
                # 1. Generate Cover Letter
                log_event(f"Generating tailored cover letter for {job['company']}...", "info")
                update_ui()
                cover_letter = generate_cover_letter(job, skills, experience_level)
                if cover_letter.startswith("Dear Hiring Manager at"): # Fallback signature
                    st.session_state.api_fallbacks += 1
                    
                # 2. Attach and Dispatch
                log_event(f"Dispatching email to {to_email}...", "info")
                update_ui()
                subject = f"Application: {job['title']} - {experience_level}"
                body = f"{cover_letter}\n\n[Attached: Resume]\n---\n*This is an automated simulation from the Agentic Job Ecosystem.*"
                
                try:
                    success = send_email(
                        sender_email=gmail_user,
                        app_password=gmail_pass,
                        to_email=to_email,
                        subject=subject,
                        body=body,
                        attachment_bytes=pdf_bytes,
                        attachment_name=uploaded_file.name
                    )
                    if success:
                        st.session_state.successful_dispatches += 1
                        log_event(f"Successfully dispatched to {job['company']}.", "success")
                except Exception as e:
                    log_event(f"Failed to send email: {e}", "error")
                    st.error(f"Email Error: {e}")
                update_ui()
                
                # 3. Rate Limiting (20-second sleep between emails)
                if i < len(jobs):
                    log_event("Rate Limiting: Sleeping for 20 seconds before next dispatch to respect SMTP limits...", "warning")
                    update_ui()
                    # create a progress bar for the wait
                    progress_bar = st.progress(0)
                    for sec in range(20):
                        time.sleep(1)
                        progress_bar.progress((sec + 1) / 20)
                    progress_bar.empty()
            
            # Step 4: Post-Process Value
            log_event("Step 4: Generating Interview Questions...", "info")
            update_ui()
            st.session_state.interview_questions = generate_interview_questions(role)
            log_event("Interview Questions generated successfully.", "success")
            update_ui()
            
            st.success("Workflow completed successfully!")
            
            # trigger rerun to update metrics
            st.rerun()
                
        except Exception as e:
            log_event(f"Critical workflow error: {e}", "error")
            st.error(f"An error occurred: {e}")
            update_ui()
else:
    # default render
    with logs_placeholder.container():
        render_logs()

if st.session_state.get("interview_questions"):
    with st.expander("View Interview Preparation Questions"):
        st.markdown(st.session_state.interview_questions)
