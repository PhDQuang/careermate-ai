import streamlit as st

from src.pdf_parser import extract_text_from_pdf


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
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = ""

    if "jd_text" not in st.session_state:
        st.session_state.jd_text = ""


def main():
    initialize_session_state()

    st.title("CareerMate AI")
    st.subheader("AI Agent for Resume-JD Matching and Career Guidance")

    st.markdown(
        """
        Upload your resume PDF and paste a job description.  
        Day 1 version only extracts raw text and displays your input.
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
            st.success("Job description received.")

    st.divider()

    st.header("3. Preview Extracted Inputs")

    preview_left, preview_right = st.columns(2)

    with preview_left:
        st.subheader("CV Text Preview")

        if st.session_state.resume_text:
            st.text_area(
                label="Extracted CV text",
                value=st.session_state.resume_text,
                height=400
            )
        else:
            st.info("Upload a CV PDF and click Extract CV Text.")

    with preview_right:
        st.subheader("JD Text Preview")

        if st.session_state.jd_text:
            st.text_area(
                label="Job description text",
                value=st.session_state.jd_text,
                height=400
            )
        else:
            st.info("Paste a job description to preview it here.")

    st.divider()

    st.header("4. Day 1 Status")

    cv_ready = bool(st.session_state.resume_text.strip())
    jd_ready = bool(st.session_state.jd_text.strip())

    status_col_1, status_col_2, status_col_3 = st.columns(3)

    with status_col_1:
        st.metric("CV Parsed", "Yes" if cv_ready else "No")

    with status_col_2:
        st.metric("JD Provided", "Yes" if jd_ready else "No")

    with status_col_3:
        ready_for_day_2 = cv_ready and jd_ready
        st.metric("Ready for Day 2", "Yes" if ready_for_day_2 else "No")

    if ready_for_day_2:
        st.success(
            "You are ready for Day 2: LLM parsing CV and JD into structured JSON."
        )
    else:
        st.warning(
            "Complete both CV upload and JD input before moving to Day 2."
        )


if __name__ == "__main__":
    main()