import json
import streamlit as st

from src.pdf_parser import extract_text_from_pdf
from src.resume_parser import parse_resume_to_json
from src.jd_parser import parse_jd_to_json


st.set_page_config(
    page_title="CareerMate AI",
    page_icon="🧭",
    layout="wide"
)


def initialize_session_state():
    """
    Initialize Streamlit session state variables.
    Session state helps keep values after Streamlit reruns the app.
    """
    default_values = {
        "resume_text": "",
        "jd_text": "",
        "resume_json": None,
        "jd_json": None
    }

    for key, value in default_values.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_sidebar():
    st.sidebar.title("CareerMate AI")
    st.sidebar.markdown("AI Agent for Resume-JD Matching")

    st.sidebar.divider()

    st.sidebar.markdown("### Progress")
    st.sidebar.checkbox(
        "Day 1: PDF upload UI",
        value=True,
        disabled=True
    )
    st.sidebar.checkbox(
        "Day 2: LLM JSON parsing",
        value=st.session_state.resume_json is not None and st.session_state.jd_json is not None,
        disabled=True
    )
    st.sidebar.checkbox(
        "Day 3: Skill matching",
        value=False,
        disabled=True
    )
    st.sidebar.checkbox(
        "Day 4: RAG pipeline",
        value=False,
        disabled=True
    )


def main():
    initialize_session_state()
    render_sidebar()

    st.title("CareerMate AI")
    st.subheader("AI Agent for Resume-JD Matching and Career Guidance")

    st.markdown(
        """
        Upload your resume PDF and paste a job description.  
        Day 2 version extracts CV/JD text and parses them into structured JSON using an LLM.
        """
    )

    st.divider()

    left_col, right_col = st.columns(2)

    with left_col:
        st.header("1. Upload CV PDF")

        uploaded_cv = st.file_uploader(
            label="Choose a PDF file",
            type=["pdf"],
            accept_multiple_files=False
        )

        if uploaded_cv is not None:
            st.success(f"Uploaded file: {uploaded_cv.name}")

            if st.button("Extract CV Text"):
                try:
                    resume_text = extract_text_from_pdf(uploaded_cv)

                    if not resume_text.strip():
                        st.warning(
                            "No text was extracted. This PDF may be scanned or image-based."
                        )
                    else:
                        st.session_state.resume_text = resume_text
                        st.success("CV text extracted successfully.")

                except Exception as e:
                    st.error(str(e))

    with right_col:
        st.header("2. Paste Job Description")

        jd_text = st.text_area(
            label="Paste the job description here",
            height=300,
            placeholder="Example: We are looking for an AI Engineer Intern with Python, Machine Learning, SQL, RAG..."
        )

        if jd_text.strip():
            st.session_state.jd_text = jd_text

    st.divider()

    st.header("3. Analyze with AI")

    cv_ready = bool(st.session_state.resume_text.strip())
    jd_ready = bool(st.session_state.jd_text.strip())

    status_col_1, status_col_2, status_col_3 = st.columns(3)

    with status_col_1:
        st.metric("CV Text Ready", "Yes" if cv_ready else "No")

    with status_col_2:
        st.metric("JD Text Ready", "Yes" if jd_ready else "No")

    with status_col_3:
        st.metric("Ready to Analyze", "Yes" if cv_ready and jd_ready else "No")

    analyze_button = st.button(
        "Analyze with AI",
        disabled=not (cv_ready and jd_ready),
        type="primary"
    )

    if analyze_button:
        try:
            with st.spinner("Parsing resume with LLM..."):
                resume_json = parse_resume_to_json(st.session_state.resume_text)
                st.session_state.resume_json = resume_json

            with st.spinner("Parsing job description with LLM..."):
                jd_json = parse_jd_to_json(st.session_state.jd_text)
                st.session_state.jd_json = jd_json

            st.success("AI parsing completed successfully.")

        except Exception as e:
            st.error(f"Analysis failed: {e}")

    st.divider()

    st.header("4. Preview Raw Inputs")

    preview_left, preview_right = st.columns(2)

    with preview_left:
        st.subheader("CV Text Preview")

        if st.session_state.resume_text:
            st.text_area(
                label="Extracted CV text",
                value=st.session_state.resume_text,
                height=300
            )
        else:
            st.info("Upload a CV PDF and click Extract CV Text.")

    with preview_right:
        st.subheader("JD Text Preview")

        if st.session_state.jd_text:
            st.text_area(
                label="Job description text",
                value=st.session_state.jd_text,
                height=300
            )
        else:
            st.info("Paste a job description to preview it here.")

    st.divider()

    st.header("5. Parsed JSON Outputs")

    json_left, json_right = st.columns(2)

    with json_left:
        st.subheader("Resume JSON")

        if st.session_state.resume_json:
            st.json(st.session_state.resume_json)
        else:
            st.info("Click Analyze with AI to parse resume JSON.")

    with json_right:
        st.subheader("JD JSON")

        if st.session_state.jd_json:
            st.json(st.session_state.jd_json)
        else:
            st.info("Click Analyze with AI to parse JD JSON.")

    st.divider()

    st.header("6. Download Parsed Results")

    if st.session_state.resume_json and st.session_state.jd_json:
        combined_result = {
            "resume_json": st.session_state.resume_json,
            "jd_json": st.session_state.jd_json
        }

        st.download_button(
            label="Download parsed_result.json",
            data=json.dumps(combined_result, indent=2, ensure_ascii=False),
            file_name="parsed_result.json",
            mime="application/json"
        )
    else:
        st.info("Parsed JSON will be downloadable after AI analysis.")


if __name__ == "__main__":
    main()