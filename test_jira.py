import os
from dotenv import load_dotenv, find_dotenv
from src.jira_api import JiraClient
from src.models import Epic, UserStory, AcceptanceCriterion

# 1. Lade die .env Umgebungsvariablen
load_dotenv(find_dotenv())


def test_jira_export():
    # 2. Erstelle ein hartgecodetes Epic-Objekt (Dummy-Daten)
    dummy_epic = Epic(
        epic_title="API Test Epic",
        epic_description="Ein Test-Epic zur Verifizierung der Jira REST API Integration.",
        user_stories=[
            UserStory(
                title="Jira API Integration testen",
                role="Entwickler",
                goal="möchte ich die Jira API testen",
                benefit="damit ich keine CSV mehr brauche",
                priority="High",
                acceptance_criteria=[
                    AcceptanceCriterion(
                        given="Der JiraClient ist korrekt konfiguriert",
                        when="die Methode export_epic_to_jira aufgerufen wird",
                        then="sollte für jede User Story ein Ticket in Jira erstellt werden",
                    ),
                    AcceptanceCriterion(
                        given="Ein gültiger Project Key ist vorhanden",
                        when="die API aufgerufen wird",
                        then="sollte der Response-Status 201 sein",
                    ),
                ],
                tags=["Test", "API", "Jira"],
            )
        ],
    )

    # 3. Initialisiere den JiraClient
    client = JiraClient()

    # 4. Exportiere das Epic nach Jira
    # HINWEIS: Ersetze "DEIN_PROJECT_KEY" durch dein echtes Jira-Projekt-Kürzel (z.B. "SCRUM")
    project_key = "SWAG"

    print(f"Starte Test-Export für Projekt: {project_key}...")
    client.export_epic_to_jira(dummy_epic, project_key=project_key)


if __name__ == "__main__":
    test_jira_export()
