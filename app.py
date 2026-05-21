import json
import streamlit as st

from src.pdf_parser import extract_text_from_pdf
from src.resume_parser import parse_resume_to_json
from src.jd_parser import parse_jd_to_json
from src.skill_matcher import match_skills
from src.scoring import calculate_match_score, get_score_label
from src.rag import build_vector_store, retrieve_context, format_retrieved_context
from src.recommendation import (
    generate_resume_recommendations,
    generate_learning_roadmap
)
from src.cover_letter import generate_cover_letter
from src.db import (
    init_db,
    save_analysis,
    get_analysis_history,
    get_analysis_by_id,
    delete_analysis
)
from src.chatbot import answer_chatbot_question

st.set_page_config(
    page_title="CareerMate AI",
    page_icon="🧭",
    layout="wide"
)

def initialize_session_state():
    default_values = {
        "resume_text": "",
        "jd_text": "",
        "resume_json": None,
        "jd_json": None,
        "match_result": None,
        "score_result": None,
        "rag_context": "",
        "rag_query": "",
        "recommendations": "",
        "learning_roadmap": "",
        "cover_letter": "",
        "chat_messages": [],
        "selected_history_id": None
    }

    for key, value in default_values.items():
        if key not in st.session_state:
            st.session_state[key] = value

def render_sidebar():
    st.sidebar.title("CareerMate AI")
    st.sidebar.markdown("AI Agent for Resume-JD Matching")

    st.sidebar.divider()

    day_2_done = (
        st.session_state.resume_json is not None
        and st.session_state.jd_json is not None
    )

    day_3_done = (
        st.session_state.match_result is not None
        and st.session_state.score_result is not None
    )

    day_5_done = (
        bool(st.session_state.recommendations)
        and bool(st.session_state.learning_roadmap)
        and bool(st.session_state.cover_letter)
    )

    st.sidebar.markdown("### Progress")
    st.sidebar.checkbox("Day 1: PDF upload UI", value=True, disabled=True)
    st.sidebar.checkbox("Day 2: LLM JSON parsing", value=day_2_done, disabled=True)
    st.sidebar.checkbox("Day 3: Skill matching", value=day_3_done, disabled=True)
    st.sidebar.checkbox("Day 4: RAG pipeline", value=bool(st.session_state.rag_context), disabled=True)
    st.sidebar.checkbox("Day 5: Recommendations and cover letter", value=day_5_done, disabled=True)

def render_score_card(score_result):
    final_score = score_result.get("final_score", 0)
    label = get_score_label(final_score)

    st.subheader("Match Score")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Overall Match", f"{final_score}%")

    with col2:
        st.metric("Required Skills", f"{score_result.get('required_score', 0)}%")

    with col3:
        st.metric("Preferred Skills", f"{score_result.get('preferred_score', 0)}%")

    st.progress(min(final_score / 100, 1.0))
    st.info(f"Match Level: **{label}**")

def render_skill_list(title, skills, empty_message):
    st.markdown(f"### {title}")

    if skills:
        for skill in skills:
            st.markdown(f"- {skill}")
    else:
        st.caption(empty_message)

def main():
    initialize_session_state()
    render_sidebar()
    init_db()
    
    st.title("CareerMate AI")
    st.subheader("AI Agent for Resume-JD Matching and Career Guidance")

    st.markdown(
        """
        Upload your resume PDF and paste a job description.  
        Day 5 version generates resume recommendations, a learning roadmap, and a tailored cover letter using RAG context.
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
                        st.warning("No text was extracted. This PDF may be scanned or image-based.")
                    else:
                        st.session_state.resume_text = resume_text

                        st.session_state.resume_json = None
                        st.session_state.match_result = None
                        st.session_state.score_result = None
                        st.session_state.recommendations = ""
                        st.session_state.learning_roadmap = ""
                        st.session_state.cover_letter = ""

                        st.success("CV text extracted successfully.")

                except Exception as e:
                    st.error(str(e))

    with right_col:
        st.header("2. Paste Job Description")

        jd_text = st.text_area(
            label="Paste the job description here",
            height=300,
            value=st.session_state.jd_text,
            placeholder="Example: We are looking for an AI Engineer Intern with Python, Machine Learning, SQL, RAG..."
        )

        if jd_text.strip() and jd_text != st.session_state.jd_text:
            st.session_state.jd_text = jd_text

            st.session_state.jd_json = None
            st.session_state.match_result = None
            st.session_state.score_result = None
            st.session_state.recommendations = ""
            st.session_state.learning_roadmap = ""
            st.session_state.cover_letter = ""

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
                st.session_state.resume_json = parse_resume_to_json(st.session_state.resume_text)

            with st.spinner("Parsing job description with LLM..."):
                st.session_state.jd_json = parse_jd_to_json(st.session_state.jd_text)

            with st.spinner("Matching skills and calculating score..."):
                st.session_state.match_result = match_skills(
                    resume_json=st.session_state.resume_json,
                    jd_json=st.session_state.jd_json
                )

                st.session_state.score_result = calculate_match_score(
                    st.session_state.match_result
                )

            score_label = get_score_label(st.session_state.score_result.get("final_score", 0))

            saved_id = save_analysis(
                resume_json=st.session_state.resume_json,
                jd_json=st.session_state.jd_json,
                match_result=st.session_state.match_result,
                score_result=st.session_state.score_result,
                recommendations=st.session_state.recommendations,
                learning_roadmap=st.session_state.learning_roadmap,
                cover_letter=st.session_state.cover_letter,
                score_label=score_label
            )

            st.session_state.selected_history_id = saved_id

            st.success("Analysis completed successfully.")

        except Exception as e:
            st.error(f"Analysis failed: {e}")

    st.divider()

    st.header("4. Match Result")

    if st.session_state.score_result and st.session_state.match_result:
        render_score_card(st.session_state.score_result)

        st.divider()

        match_result = st.session_state.match_result

        col_a, col_b = st.columns(2)

        with col_a:
            render_skill_list(
                title="Matched Required Skills",
                skills=match_result.get("matched_required_skills", []),
                empty_message="No required skills matched."
            )

            render_skill_list(
                title="Matched Preferred Skills",
                skills=match_result.get("matched_preferred_skills", []),
                empty_message="No preferred skills matched."
            )

        with col_b:
            render_skill_list(
                title="Missing Required Skills",
                skills=match_result.get("missing_required_skills", []),
                empty_message="No missing required skills."
            )

            render_skill_list(
                title="Missing Preferred Skills",
                skills=match_result.get("missing_preferred_skills", []),
                empty_message="No missing preferred skills."
            )

    else:
        st.info("Click Analyze with AI to generate match result.")

    st.divider()

    st.header("5. RAG Knowledge Base")

    st.markdown(
        """
        This section tests the local RAG pipeline.  
        It retrieves relevant guidance from markdown files stored in `data/knowledge_base/`.
        """
    )

    rag_col_1, rag_col_2 = st.columns([1, 2])

    with rag_col_1:
        if st.button("Build / Rebuild Knowledge Base"):
            try:
                with st.spinner("Building ChromaDB vector store..."):
                    build_vector_store(force_rebuild=True)

                st.success("Knowledge base indexed successfully.")

            except Exception as e:
                st.error(f"Failed to build knowledge base: {e}")

    with rag_col_2:
        default_query = "How should I improve my resume for an AI Engineer Intern role?"
        rag_query = st.text_input(
            label="Ask a career guidance question",
            value=st.session_state.rag_query or default_query,
            placeholder=default_query
        )

        if rag_query.strip():
            st.session_state.rag_query = rag_query

        if st.button("Retrieve RAG Context"):
            try:
                if not st.session_state.rag_query.strip():
                    st.warning("Please enter a query first.")
                else:
                    with st.spinner("Retrieving relevant context..."):
                        retrieved_docs = retrieve_context(
                            query=st.session_state.rag_query,
                            k=4
                        )

                        st.session_state.rag_context = format_retrieved_context(
                            retrieved_docs
                        )

                    st.success("Context retrieved successfully.")

            except Exception as e:
                st.error(f"RAG retrieval failed: {e}")

    if st.session_state.rag_context:
        st.subheader("Retrieved Context")
        st.text_area(
            label="RAG context",
            value=st.session_state.rag_context,
            height=350
        )
    else:
        st.info("Build the knowledge base and retrieve context to test RAG.")

    st.divider()

    st.header("6. AI Career Guidance")

    guidance_ready = (
        st.session_state.resume_json is not None
        and st.session_state.jd_json is not None
        and st.session_state.match_result is not None
        and st.session_state.score_result is not None
    )

    if not guidance_ready:
        st.info("Run Analyze with AI first to generate career guidance.")
    else:
        st.markdown(
            """
            This section uses Resume JSON, JD JSON, skill matching results, match score, and RAG context
            to generate practical career guidance.
            """
        )

        if not st.session_state.rag_context:
            st.warning(
                "RAG context is empty. You can still generate outputs, but results will be better if you retrieve RAG context first."
            )

        guide_col_1, guide_col_2, guide_col_3 = st.columns(3)

        with guide_col_1:
            if st.button("Generate Recommendations"):
                try:
                    with st.spinner("Generating resume recommendations..."):
                        st.session_state.recommendations = generate_resume_recommendations(
                            resume_json=st.session_state.resume_json,
                            jd_json=st.session_state.jd_json,
                            match_result=st.session_state.match_result,
                            score_result=st.session_state.score_result,
                            rag_context=st.session_state.rag_context
                        )

                    st.success("Recommendations generated.")

                except Exception as e:
                    st.error(f"Failed to generate recommendations: {e}")

        with guide_col_2:
            if st.button("Generate Learning Roadmap"):
                try:
                    with st.spinner("Generating learning roadmap..."):
                        st.session_state.learning_roadmap = generate_learning_roadmap(
                            resume_json=st.session_state.resume_json,
                            jd_json=st.session_state.jd_json,
                            match_result=st.session_state.match_result,
                            score_result=st.session_state.score_result,
                            rag_context=st.session_state.rag_context
                        )

                    st.success("Learning roadmap generated.")

                except Exception as e:
                    st.error(f"Failed to generate learning roadmap: {e}")

        with guide_col_3:
            if st.button("Generate Cover Letter"):
                try:
                    with st.spinner("Generating cover letter..."):
                        st.session_state.cover_letter = generate_cover_letter(
                            resume_json=st.session_state.resume_json,
                            jd_json=st.session_state.jd_json,
                            match_result=st.session_state.match_result,
                            rag_context=st.session_state.rag_context
                        )

                    st.success("Cover letter generated.")

                except Exception as e:
                    st.error(f"Failed to generate cover letter: {e}")

        tab_1, tab_2, tab_3 = st.tabs(
            ["Recommendations", "Learning Roadmap", "Cover Letter"]
        )

        with tab_1:
            if st.session_state.recommendations:
                st.markdown(st.session_state.recommendations)
            else:
                st.info("Click Generate Recommendations.")

        with tab_2:
            if st.session_state.learning_roadmap:
                st.markdown(st.session_state.learning_roadmap)
            else:
                st.info("Click Generate Learning Roadmap.")

        with tab_3:
            if st.session_state.cover_letter:
                st.text_area(
                    label="Generated cover letter",
                    value=st.session_state.cover_letter,
                    height=500
                )

                st.download_button(
                    label="Download cover_letter.txt",
                    data=st.session_state.cover_letter,
                    file_name="cover_letter.txt",
                    mime="text/plain"
                )
            else:
                st.info("Click Generate Cover Letter.")

        st.divider()

        if st.button("Save Current Analysis to History"):
            try:
                score_label = get_score_label(
                    st.session_state.score_result.get("final_score", 0)
                )

                saved_id = save_analysis(
                    resume_json=st.session_state.resume_json,
                    jd_json=st.session_state.jd_json,
                    match_result=st.session_state.match_result,
                    score_result=st.session_state.score_result,
                    recommendations=st.session_state.recommendations,
                    learning_roadmap=st.session_state.learning_roadmap,
                    cover_letter=st.session_state.cover_letter,
                    score_label=score_label
                )

                st.session_state.selected_history_id = saved_id
                st.success(f"Saved analysis to history. ID: {saved_id}")

            except Exception as e:
                st.error(f"Failed to save analysis: {e}")

    st.divider()

    st.header("7. Chatbot Q&A")

    chatbot_ready = (
        st.session_state.resume_json is not None
        and st.session_state.jd_json is not None
        and st.session_state.match_result is not None
        and st.session_state.score_result is not None
    )

    if not chatbot_ready:
        st.info("Run Analyze with AI first to enable chatbot.")
    else:
        st.markdown(
            """
            Ask questions about your resume, the job description, missing skills, learning plan, or interview preparation.
            The chatbot retrieves relevant context from the RAG knowledge base for each question.
            """
        )

        for message in st.session_state.chat_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        user_question = st.chat_input(
            "Ask CareerMate AI a question..."
        )

        if user_question:
            st.session_state.chat_messages.append(
                {
                    "role": "user",
                    "content": user_question
                }
            )

            with st.chat_message("user"):
                st.markdown(user_question)

            try:
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        answer = answer_chatbot_question(
                            user_question=user_question,
                            resume_json=st.session_state.resume_json,
                            jd_json=st.session_state.jd_json,
                            match_result=st.session_state.match_result,
                            score_result=st.session_state.score_result
                        )

                        st.markdown(answer)

                st.session_state.chat_messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

            except Exception as e:
                error_message = f"Chatbot failed: {e}"
                st.error(error_message)

                st.session_state.chat_messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

        if st.button("Clear Chat"):
            st.session_state.chat_messages = []
            st.rerun()

    st.divider()

    st.header("8. Analysis History")

    history = get_analysis_history(limit=20)

    if not history:
        st.info("No analysis history yet.")
    else:
        history_options = {
            f"ID {row['id']} | {row['created_at']} | {row.get('candidate_name') or 'Unknown'} | {row.get('job_title') or 'Unknown Role'} | Score: {row.get('final_score', 0)}%": row["id"]
            for row in history
        }

        selected_label = st.selectbox(
            "Select an analysis record",
            options=list(history_options.keys())
        )

        selected_id = history_options[selected_label]
        st.session_state.selected_history_id = selected_id

        selected_record = get_analysis_by_id(selected_id)

        if selected_record:
            col_h1, col_h2, col_h3 = st.columns(3)

            with col_h1:
                st.metric("Candidate", selected_record.get("candidate_name") or "Unknown")

            with col_h2:
                st.metric("Job Title", selected_record.get("job_title") or "Unknown")

            with col_h3:
                st.metric("Score", f"{selected_record.get('final_score', 0)}%")

            with st.expander("View Full Saved Analysis"):
                st.subheader("Resume JSON")
                st.json(selected_record.get("resume_json", {}))

                st.subheader("JD JSON")
                st.json(selected_record.get("jd_json", {}))

                st.subheader("Match Result")
                st.json(selected_record.get("match_result", {}))

                st.subheader("Score Result")
                st.json(selected_record.get("score_result", {}))

                if selected_record.get("recommendations"):
                    st.subheader("Recommendations")
                    st.markdown(selected_record.get("recommendations"))

                if selected_record.get("learning_roadmap"):
                    st.subheader("Learning Roadmap")
                    st.markdown(selected_record.get("learning_roadmap"))

                if selected_record.get("cover_letter"):
                    st.subheader("Cover Letter")
                    st.text_area(
                        label="Saved cover letter",
                        value=selected_record.get("cover_letter"),
                        height=300
                    )

            col_load, col_delete = st.columns(2)

            with col_load:
                if st.button("Load This Analysis into Current Session"):
                    st.session_state.resume_json = selected_record.get("resume_json", {})
                    st.session_state.jd_json = selected_record.get("jd_json", {})
                    st.session_state.match_result = selected_record.get("match_result", {})
                    st.session_state.score_result = selected_record.get("score_result", {})
                    st.session_state.recommendations = selected_record.get("recommendations", "")
                    st.session_state.learning_roadmap = selected_record.get("learning_roadmap", "")
                    st.session_state.cover_letter = selected_record.get("cover_letter", "")
                    st.session_state.chat_messages = []

                    st.success("Loaded selected analysis into current session.")
                    st.rerun()

            with col_delete:
                if st.button("Delete This Analysis"):
                    delete_analysis(selected_id)
                    st.success(f"Deleted analysis ID {selected_id}.")
                    st.rerun()

    st.divider()

    st.header("9. Parsed JSON Outputs")

    json_left, json_right = st.columns(2)

    with json_left:
        st.subheader("Resume JSON")

        if st.session_state.resume_json:
            st.json(st.session_state.resume_json)
        else:
            st.info("Resume JSON will appear here after analysis.")

    with json_right:
        st.subheader("JD JSON")

        if st.session_state.jd_json:
            st.json(st.session_state.jd_json)
        else:
            st.info("JD JSON will appear here after analysis.")

    st.divider()

    st.header("10. Raw Inputs")

    preview_left, preview_right = st.columns(2)

    with preview_left:
        st.subheader("CV Text Preview")

        if st.session_state.resume_text:
            st.text_area(
                label="Extracted CV text",
                value=st.session_state.resume_text,
                height=250
            )
        else:
            st.info("Upload a CV PDF and click Extract CV Text.")

    with preview_right:
        st.subheader("JD Text Preview")

        if st.session_state.jd_text:
            st.text_area(
                label="Job description text",
                value=st.session_state.jd_text,
                height=250
            )
        else:
            st.info("Paste a job description to preview it here.")

    st.divider()

    st.header("11. Download Results")

    if (
        st.session_state.resume_json
        and st.session_state.jd_json
        and st.session_state.match_result
        and st.session_state.score_result
    ):
        combined_result = {
            "resume_json": st.session_state.resume_json,
            "jd_json": st.session_state.jd_json,
            "match_result": st.session_state.match_result,
            "score_result": st.session_state.score_result,
            "rag_context": st.session_state.rag_context,
            "recommendations": st.session_state.recommendations,
            "learning_roadmap": st.session_state.learning_roadmap,
            "cover_letter": st.session_state.cover_letter
        }

        st.download_button(
            label="Download analysis_result.json",
            data=json.dumps(combined_result, indent=2, ensure_ascii=False),
            file_name="analysis_result.json",
            mime="application/json"
        )
    else:
        st.info("Full analysis result will be downloadable after analysis.")

if __name__ == "__main__":
    main()