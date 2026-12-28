"""Streamlit + Plotly Dashboard for Multi-Organization Humanitarian Aid Allocation."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.agent_graph import run_revised_pipeline
from src.data_loader import load_validated_synthetic_datasets
from src.rag_engine import HumanitarianRAGEngine
from src.voice_input import transcribe_audio_bytes

st.set_page_config(
    page_title="GenAI Humanitarian Aid Allocation",
    page_icon="🚑",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner=False)
def get_synthetic_data():
    return load_validated_synthetic_datasets()


@st.cache_resource(show_spinner=False)
def get_rag_engine() -> HumanitarianRAGEngine:
    return HumanitarianRAGEngine()


def main() -> None:
    st.title("GenAI Humanitarian Needs Assessment & Aid Allocation Platform")
    st.caption(
        "Household Intake • Regional Aggregation • FAISS Sphere/NDMA RAG • Multi-Org OR-Tools Optimization"
    )

    datasets, data_summary = get_synthetic_data()
    rag_engine = get_rag_engine()

    # --- Sidebar Configuration ---
    with st.sidebar:
        st.header("Configuration")
        llm_provider = st.selectbox("LLM Provider", ["groq", "gemini"], index=0)
        api_key_input = st.text_input(
            f"{llm_provider.upper()} API Key (optional)",
            type="password",
            help="Leave blank to use .env key or deterministic fallback mode.",
        )

        st.divider()
        st.subheader("Data & RAG Status")
        st.success(
            f"Loaded {data_summary.individual_requests_count} requests across "
            f"{data_summary.regions_count} regions ({data_summary.organizations_count} NGOs)."
        )
        if rag_engine.is_index_ready():
            st.success("FAISS guideline index ready.")
        else:
            st.warning("FAISS index not built yet.")

        st.divider()
        st.subheader("Allocation Controls")
        reg_df = datasets["regional_needs"]
        available_states = sorted(reg_df["state"].unique().tolist())
        selected_states = st.multiselect("Filter States (optional)", options=available_states, default=[])
        top_n_regions = st.slider("Top Priority Regions", min_value=3, max_value=20, value=8)
        equity_weight = st.slider(
            "Equity Floor Weight (Fairness vs. Priority)",
            min_value=0.0,
            max_value=1.0,
            value=0.35,
            step=0.05,
        )

    # --- Household Request Intake (Voice or Text Mode) ---
    with st.expander("Submit New Household Request (Voice or Text)", expanded=True):
        input_mode = st.radio(
            "Select Input Mode",
            options=["Text Mode", "Voice Mode"],
            horizontal=True,
        )

        # Cascading region/place filters from regional_needs
        c1, c2, c3, c4 = st.columns(4)
        in_state = c1.selectbox("Region / State", options=available_states, index=0)
        state_districts = sorted(reg_df[reg_df["state"] == in_state]["district"].unique().tolist())
        in_district = c2.selectbox("District / Place", options=state_districts, index=0)
        dist_villages = sorted(
            reg_df[(reg_df["state"] == in_state) & (reg_df["district"] == in_district)]["village"]
            .unique()
            .tolist()
        )
        in_village = c3.selectbox("Village / Locality", options=dist_villages, index=0)
        in_incident = c4.selectbox(
            "Incident Type",
            options=["Flood", "Flash Flood", "Urban Flooding", "Landslide", "Cyclone"],
            index=0,
        )

        c5, c6, c7 = st.columns([1, 1, 2])
        in_hh_size = c5.number_input("Household Size", min_value=1, max_value=15, value=5)
        in_vuln = c6.number_input("Vulnerable Members", min_value=0, max_value=10, value=2)
        in_resources = c7.multiselect(
            "Required Resources",
            options=["Clean Water", "Food Rations", "Medical Supplies", "Emergency Shelter"],
            default=["Clean Water", "Food Rations", "Medical Supplies"],
        )

        if input_mode == "Voice Mode":
            audio_val = st.audio_input("Record your disaster relief request (microphone)")
            uploaded_audio = st.file_uploader(
                "Or upload an audio file (.wav, .mp3, .m4a)",
                type=["wav", "mp3", "m4a"],
            )
            audio_bytes = None
            suffix = ".wav"
            if audio_val is not None:
                audio_bytes = audio_val.getvalue()
            elif uploaded_audio is not None:
                audio_bytes = uploaded_audio.getvalue()
                suffix = "." + uploaded_audio.name.split(".")[-1].lower()

            if audio_bytes is not None:
                transcript, voice_warn = transcribe_audio_bytes(audio_bytes, suffix=suffix)
                if voice_warn:
                    st.info(voice_warn)
                if transcript:
                    st.session_state["voice_transcript"] = transcript

            in_text = st.text_area(
                "Voice Transcript (review or edit before submitting):",
                value=st.session_state.get(
                    "voice_transcript",
                    f"{in_incident} in {in_village}, {in_district} ({in_state}). We need {', '.join(in_resources).lower()}.",
                ),
                height=80,
            )
        else:
            default_res_str = ", ".join(r.lower() for r in in_resources) if in_resources else "emergency aid"
            in_text = st.text_area(
                "Request Description:",
                value=f"{in_incident} affected our household of {in_hh_size} in {in_village}, {in_district} ({in_state}). We urgently need {default_res_str}.",
                height=80,
            )

        include_new_req = st.checkbox("Include this household request in the next run", value=True)

    run_clicked = st.button(
        "Run Multi-Org Assessment & Aid Optimization",
        type="primary",
        use_container_width=True,
    )

    if run_clicked:
        if not rag_engine.is_index_ready():
            with st.spinner("Indexing Sphere & NDMA PDFs into FAISS..."):
                rag_engine.build_index()
        else:
            rag_engine.load_index()

        new_reqs = (
            [
                {
                    "text": in_text,
                    "state": in_state,
                    "district": in_district,
                    "village": in_village,
                    "household_size": in_hh_size,
                    "vulnerable_members": in_vuln,
                }
            ]
            if include_new_req and in_text.strip()
            else []
        )

        with st.spinner("Running 5-node LangGraph workflow..."):
            result = run_revised_pipeline(
                synthetic_datasets=datasets,
                rag_engine=rag_engine,
                new_household_requests=new_reqs,
                states_filter=selected_states if selected_states else None,
                top_n_regions=top_n_regions,
                equity_weight=equity_weight,
                llm_provider=llm_provider,
                api_key=api_key_input.strip() or None,
            )
        st.session_state.revised_result = result

    if "revised_result" not in st.session_state:
        st.info("Click **Run Multi-Org Assessment & Aid Optimization** to execute the end-to-end pipeline.")
        return

    res = st.session_state.revised_result
    for warn in res.warnings:
        st.warning(warn)

    tab_brief, tab_priority, tab_alloc, tab_rag = st.tabs(
        [
            "Executive Brief & Explanations",
            "Regional Prioritization & Scoring",
            "Multi-Org Allocation & Budgets",
            "RAG Guideline Evidence",
        ]
    )

    # --- Tab 1: Executive Brief & Explanations ---
    with tab_brief:
        needs = res.extracted_needs
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Urgency", needs.urgency_level)
        m2.metric("Water Need", f"{needs.water_need_score:.2f}")
        m3.metric("Food Need", f"{needs.food_need_score:.2f}")
        m4.metric("Medical Need", f"{needs.medical_need_score:.2f}")
        m5.metric("LLM Mode", res.used_llm_provider.upper())

        st.markdown(res.executive_brief)
        st.subheader("Per-Region Allocation Explanations")
        for exp in res.allocation_explanations:
            st.markdown(f"- {exp}")

        st.download_button(
            "Download Decision Brief (Markdown)",
            data=res.executive_brief + "\n\n## Regional Explanations\n" + "\n".join(f"- {e}" for e in res.allocation_explanations),
            file_name="humanitarian_allocation_brief.md",
            mime="text/markdown",
        )

    # --- Tab 2: Regional Prioritization & Scoring ---
    with tab_priority:
        reg_rows = []
        for r in res.prioritized_regions:
            reg_rows.append(
                {
                    "region_id": r.region_id,
                    "state": r.state,
                    "district": r.district,
                    "village": r.village,
                    "population": r.total_population,
                    "vulnerable": r.vulnerable_population,
                    "priority_score": r.priority_score,
                    "urgency_pts": r.priority_breakdown.urgency_component,
                    "vulnerability_pts": r.priority_breakdown.vulnerability_component,
                    "critical_pts": r.priority_breakdown.critical_density_component,
                    "scale_pts": r.priority_breakdown.scale_component,
                }
            )
        p_df = pd.DataFrame(reg_rows)
        fig_p = px.bar(
            p_df,
            x="region_id",
            y=["urgency_pts", "vulnerability_pts", "critical_pts", "scale_pts"],
            title="Transparent Priority Score Breakdown by Region (Max 100)",
            hover_data=["state", "district", "village"],
        )
        st.plotly_chart(fig_p, use_container_width=True)
        st.dataframe(p_df, use_container_width=True, hide_index=True)

    # --- Tab 3: Multi-Org Allocation & Budgets ---
    with tab_alloc:
        opt = res.optimization_summary
        k1, k2, k3 = st.columns(3)
        k1.metric("Solver Status", opt.status)
        k2.metric("Mean Coverage", f"{opt.mean_coverage_pct:.1f}%")
        k3.metric("Estimated Dispatch Cost", f"INR {opt.total_estimated_cost_inr:,.2f}")

        alloc_df = pd.DataFrame([a.model_dump() for a in opt.regional_allocations])
        fig_cov = go.Figure()
        for col_name, label in [
            ("water_coverage_pct", "Water %"),
            ("food_coverage_pct", "Food %"),
            ("medical_coverage_pct", "Medical %"),
            ("shelter_coverage_pct", "Shelter %"),
        ]:
            fig_cov.add_trace(go.Bar(name=label, x=alloc_df["region_id"], y=alloc_df[col_name]))
        fig_cov.update_layout(
            title="Demand Satisfaction (%) by Region & Resource",
            barmode="group",
            yaxis_range=[0, 105],
            height=380,
        )
        st.plotly_chart(fig_cov, use_container_width=True)

        st.subheader("Organization Dispatch Schedule")
        dispatch_df = pd.DataFrame([d.model_dump() for d in opt.dispatch_lines])
        st.dataframe(dispatch_df, use_container_width=True, hide_index=True)

    # --- Tab 4: RAG Guideline Evidence ---
    with tab_rag:
        for i, chunk in enumerate(res.retrieved_guidelines, start=1):
            with st.expander(
                f"#{i} — {chunk.source} (Page {chunk.page}) | Cosine Similarity: {chunk.score:.4f}",
                expanded=(i <= 2),
            ):
                st.write(chunk.content)


if __name__ == "__main__":
    main()
