import csv
from models import Epic, UserStory



def export_epic_to_jira_csv(epic: Epic, project_key: str = "SWAG", project_name: str = "SWAG Projekt", project_type: str = "software", filename="data/jira_import.csv"):
    """
    Exports an Epic and its User Stories to a Jira-compliant CSV format.
    """
    headers = ["Project Name", "Project Key", "Project Type", "Issue Type", "Summary", "Description", "Priority", "Labels"]

    with open(filename, mode='w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, delimiter=',', quoting=csv.QUOTE_MINIMAL)
        
        # Write header
        writer.writerow(headers)
        
        # Iteriere über User Stories
        for story in epic.user_stories:
            # Baue die Description zusammen
            description = f"User Story:\n{story.role} {story.goal}, {story.benefit}\n\nAkzeptanzkriterien:\n"
            
            for ac in story.acceptance_criteria:
                description += f"- Given: {ac.given}\n  When: {ac.when}\n  Then: {ac.then}\n"
            
            # Labels: Leerzeichengetrennte Wörter
            labels = " ".join(story.tags)
            
            # Datenzeile für Jira (Issue Type ist immer "Story")
            row = [
                project_name,
                project_key,
                project_type,
                "Story",
                story.title,
                description,
                story.priority,
                labels
            ]
            
            writer.writerow(row)

    print(f"Jira-CSV erfolgreich exportiert: {filename}")
