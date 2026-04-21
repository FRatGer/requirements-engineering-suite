import streamlit as st
import pandas as pd
from extractor import analyze_transcript_risks, extract_process_flow, extract_requirements
from bpmn_builder import generate_bpmn_xml
from jira_api import JiraClient
from models import Epic, UserStory
from dotenv import load_dotenv, find_dotenv

"""
 This is the Streamlit frontend. It provides a UI that guides you
  through the process:
   1. Input: Paste the meeting transcript.
   2. Audit: Review the risks and gaps detected by the AI.
   3. Mapping: View a data table of User Stories, edit them if needed, and select which
      Jira projects they should be exported to.
   4. Export: One click triggers the batch upload to Jira.
"""

load_dotenv(find_dotenv())

# Seiten-Setup & Styling (Seriöses B2B-Layout)
st.set_page_config(
    page_title="Requirements Engineering Suite", 
    layout="wide"
)

# Initialisierung Jira Client & Projekte
client = JiraClient()
if "jira_projects" not in st.session_state:
    try:
        projects = client.get_projects()
        st.session_state.jira_projects = [f"{p['name']} ({p['key']})" for p in projects]
        st.session_state.project_map = {f"{p['name']} ({p['key']})": p['key'] for p in projects}
    except Exception:
        st.session_state.jira_projects = ["Default (B2B)"]
        st.session_state.project_map = {"Default (B2B)": "B2B"}

# Initialisierung Session State für Wizard
if "current_step" not in st.session_state:
    st.session_state.current_step = 0
if "risk_report" not in st.session_state:
    st.session_state.risk_report = None
if "epic_result" not in st.session_state:
    st.session_state.epic_result = None

# --- SCREEN 1: Input & Analyse ---
if st.session_state.current_step == 0:
    st.title("Requirements Engineering Suite")
    
    transcript = st.text_area(
        "Anforderungs-Transkript oder Dokumentation einfügen", 
        height=300, 
        placeholder="Fügen Sie hier den Text der Anforderungsaufnahme ein..."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.button("Microsoft Teams Transkript importieren (In Entwicklung)", disabled=True, use_container_width=True)
    with col2:
        if st.button("Analyse starten", type="primary", use_container_width=True):
            if not transcript.strip():
                st.error("Bitte geben Sie ein Transkript ein.")
            else:
                with st.spinner("Analysiere Daten..."):
                    # Backend-Prozesse
                    risk_report = analyze_transcript_risks(transcript)
                    epic_result = extract_requirements(transcript)
                    
                    # Ergebnisse speichern
                    st.session_state.risk_report = risk_report
                    st.session_state.epic_result = epic_result
                    st.session_state.current_step = 1
                    st.rerun()

# --- SCREEN 2: Risiko-Audit ---
elif st.session_state.current_step == 1:
    st.header("Risiko- und Konsistenzprüfung")
    
    if st.session_state.risk_report:
        # Konflikte
        if st.session_state.risk_report.identified_conflicts:
            for conflict in st.session_state.risk_report.identified_conflicts:
                st.error(conflict)
        
        # Fehlende Informationen
        if st.session_state.risk_report.missing_information:
            for missing in st.session_state.risk_report.missing_information:
                st.warning(missing)
        
        if not st.session_state.risk_report.identified_conflicts and not st.session_state.risk_report.missing_information:
            st.info("Keine kritischen Risiken oder fehlenden Informationen identifiziert.")

    if st.button("Gelesen und verstanden - Weiter zur Story-Zuordnung", type="primary"):
        st.session_state.current_step = 2
        st.rerun()

# --- SCREEN 3: Story-Management & Multi-Projekt-Zuweisung ---
elif st.session_state.current_step == 2:
    st.header("User Story Mapping und Export")
    
    if st.session_state.epic_result:
        # Daten für den Editor vorbereiten
        stories_data = []
        default_project = st.session_state.jira_projects[0] if st.session_state.jira_projects else ""
        
        for story in st.session_state.epic_result.user_stories:
            stories_data.append({
                "Titel": story.title,
                "Rolle": story.role,
                "Ziel": story.goal,
                "Nutzen": story.benefit,
                "Projekt-Zuweisung": default_project
            })
        
        df = pd.DataFrame(stories_data)
        
        # Data Editor Konfiguration
        edited_df = st.data_editor(
            df, 
            num_rows="dynamic", 
            use_container_width=True,
            column_config={
                "Titel": st.column_config.TextColumn("Titel", width="medium"),
                "Rolle": st.column_config.TextColumn("Rolle", width="small"),
                "Ziel": st.column_config.TextColumn("Ziel", width="medium"),
                "Nutzen": st.column_config.TextColumn("Nutzen", width="medium"),
                "Projekt-Zuweisung": st.column_config.SelectboxColumn(
                    label="Projekt-Zuweisung",
                    options=st.session_state.jira_projects,
                    width="medium",
                    help="Wählen Sie das Zielprojekt für diese User Story."
                )
            }
        )

        if st.button("Ausgewählte User Stories nach Jira exportieren", type="primary"):
            with st.spinner("Exportiere Tickets nach Jira..."):
                # Gruppierung der Stories nach Projekten für effizienten Export
                for _, row in edited_df.iterrows():
                    selected_project_label = row["Projekt-Zuweisung"]
                    project_key = st.session_state.project_map.get(selected_project_label, "B2B")
                    
                    # Da wir die Acceptance Criteria im Editor nicht anzeigen, 
                    # suchen wir die ursprüngliche Story für die Details
                    orig_story = next(
                        (s for s in st.session_state.epic_result.user_stories if s.title == row["Titel"]), 
                        None
                    )
                    
                    ac = orig_story.acceptance_criteria if orig_story else []
                    tags = orig_story.tags if orig_story else []
                    
                    # Temporäres Epic-Objekt für den Export einer einzelnen Story erstellen
                    # (jira_api.py export_epic_to_jira erwartet ein Epic-Objekt)
                    priority = orig_story.priority if orig_story else "Medium"

                    temp_story = UserStory(
                        title=row["Titel"],
                        role=row["Rolle"],
                        goal=row["Ziel"],
                        benefit=row["Nutzen"],
                        acceptance_criteria=ac,
                        priority=priority,
                        tags=tags
                    )
                    
                    temp_epic = Epic(
                        epic_title="Export",
                        epic_description="",
                        user_stories=[temp_story],
                        identified_risks=[]
                    )
                    
                    client.export_epic_to_jira(temp_epic, project_key=project_key)
                
                st.success("Export erfolgreich abgeschlossen.")
                if st.button("Neue Analyse starten"):
                    st.session_state.current_step = 0
                    st.rerun()
