import os
import tempfile

import plotly.graph_objects as go
import streamlit as st

from speech_analysis import analyze_speech
from video_analysis import analyze_video
from match_analysis import resume_job_match
from llm_analysis import grade_answer

st.set_page_config(page_title="InterviewLens", page_icon="🎤", layout="wide")

st.title("🎤 InterviewLens")
st.caption("AI feedback on your mock interview: what you said, how you said it, and how well you fit the job.")

# ---------- Inputs ----------
QUESTIONS = [
    "Tell me about yourself.",
    "Why do you want this role?",
    "Describe a project you are proud of.",
    "What is your biggest weakness?",
    "Tell me about a time you faced a challenge.",
]

question = st.selectbox("1. Pick an interview question", QUESTIONS)
video_file = st.file_uploader("2. Upload your answer video (3 to 5 minutes is best)", type=["mp4", "mov"])

col1, col2 = st.columns(2)
resume = col1.text_area("3. Paste your resume text", height=150)
job = col2.text_area("4. Paste the job description", height=150)

analyze_clicked = st.button("Analyze my answer", type="primary", disabled=video_file is None)

# ---------- Analysis ----------
if analyze_clicked and video_file is not None:
    # Save the upload to a temporary file so our modules can open it
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        tmp.write(video_file.getvalue())
        path = tmp.name

    try:
        with st.spinner("Listening to your answer (Whisper)..."):
            speech = analyze_speech(path)
        with st.spinner("Watching your face (MediaPipe)..."):
            video = analyze_video(path)

        if "error" in speech:
            st.error("I could not hear any speech in this video.")
            st.stop()

        transcript = speech["transcript"]

        with st.spinner("Grading your answer like a recruiter (LLM)..."):
            grade = grade_answer(question, transcript)

        fit = None
        if resume.strip() and job.strip():
            with st.spinner("Matching your resume to the job..."):
                fit = resume_job_match(resume, job)
    finally:
        os.remove(path)

    if "error" in grade:
        st.error(grade["error"])
        st.stop()

    # ---------- Turn raw numbers into 0 to 10 scores ----------
    eye_score = 0 if "error" in video else video["eye_contact_percent"] / 10
    pace_score = max(0, 10 - abs(speech["wpm"] - 140) / 10)
    filler_rate = 100 * speech["filler_count"] / speech["total_words"]
    fluency_score = max(0, 10 - filler_rate * 0.5)

    labels = ["Clarity", "Structure", "Depth", "Relevance", "Eye contact", "Pace", "Fluency"]
    values = [grade["clarity"], grade["structure"], grade["depth"], grade["relevance"],
              round(eye_score, 1), round(pace_score, 1), round(fluency_score, 1)]
    overall = round(10 * sum(values) / len(values))

    # ---------- Show the scorecard ----------
    st.divider()
    st.header("Your scorecard")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall score", f"{overall} / 100")
    m2.metric("Speaking pace", f"{speech['wpm']} wpm", help="Ideal: 120 to 160 words per minute")
    m3.metric("Filler words", speech["filler_count"])
    m4.metric("Resume-job match", f"{fit}%" if fit is not None else "not given")

    left, right = st.columns(2)

    with left:
        fig = go.Figure(go.Scatterpolar(
            r=values + [values[0]], theta=labels + [labels[0]], fill="toself"))
        fig.update_layout(polar=dict(radialaxis=dict(range=[0, 10])), showlegend=False,
                          margin=dict(t=30, b=30))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Eye contact, second by second")
        if "error" in video:
            st.warning(video["error"])
        else:
            st.caption(f"Looking at the camera {video['eye_contact_percent']}% of the time (1 = looking, 0 = away)")
            st.bar_chart(video["timeline"])

    st.subheader("Feedback")
    st.success("**What was good:** " + grade["good"])
    st.warning("**What to improve:** " + grade["improve"])

    st.subheader("A better version of your answer")
    st.info(grade["better_answer"])

    with st.expander("Speech details"):
        st.write("**Fillers found:**", speech["fillers"])
        st.write("**Long pauses (seconds):**", speech["pauses"])
        st.write("**Transcript:**", transcript)