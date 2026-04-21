import os
import requests
import logging
from typing import Optional, List, Dict, Any
from models import Epic

"""
 This component interacts directly with the Jira Cloud REST API.
   * It takes the generated User Stories and pushes them as tickets into your Jira
     project.
   * It uses "Jira Wiki Markup" to ensure the tickets are perfectly formatted (bold
     headers, bullet points, etc.) when they appear in Jira.
"""

# Configure logging for production-ready traceability
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JiraClient:
    """
    A professional client for interacting with Jira Cloud REST API v2.
    Handles issue creation and project retrieval with robust error handling.
    """

    def __init__(self):
        """Initializes the JiraClient using environment variables."""
        self.url = os.getenv("JIRA_URL")
        self.email = os.getenv("JIRA_EMAIL")
        self.token = os.getenv("JIRA_API_TOKEN")
        
        if not all([self.url, self.email, self.token]):
            logger.error("Jira configuration missing in environment variables.")
            raise ValueError("JIRA_URL, JIRA_EMAIL, and JIRA_API_TOKEN must be set.")
            
        self.auth = (self.email, self.token)
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    def get_projects(self) -> List[Dict[str, str]]:
        """
        Fetches all accessible projects from the Jira instance.
        
        Returns:
            List[Dict[str, str]]: A list of project dictionaries containing 'key' and 'name'.
        """
        endpoint = f"{self.url}/rest/api/2/project"
        
        try:
            response = requests.get(endpoint, auth=self.auth, headers=self.headers, timeout=10)
            response.raise_for_status()
            projects = response.json()
            return [{"key": p["key"], "name": p["name"]} for p in projects]
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch Jira projects: {e}")
            return []

    def create_issue(self, project_key: str, summary: str, description: str, issue_type: str = "Story") -> Optional[str]:
        """
        Creates a single issue in Jira.
        
        Args:
            project_key: The shorthand key of the target project (e.g., 'DEV').
            summary: The title of the ticket.
            description: The detailed description (supports Jira Wiki Markup).
            issue_type: The type of issue, defaults to 'Story'.
            
        Returns:
            Optional[str]: The created issue key (e.g., 'DEV-123') or None if failed.
        """
        endpoint = f"{self.url}/rest/api/2/issue"
        
        payload = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "description": description,
                "issuetype": {"name": issue_type}
            }
        }

        try:
            response = requests.post(endpoint, json=payload, auth=self.auth, headers=self.headers, timeout=10)
            response.raise_for_status()
            issue_key = response.json().get("key")
            logger.info(f"Successfully created Jira issue: {issue_key}")
            return issue_key
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to create Jira issue: {e}")
            if response := getattr(e, 'response', None):
                logger.error(f"Response status: {response.status_code}, body: {response.text}")
            return None

    def export_epic_to_jira(self, epic: Epic, project_key: str) -> List[str]:
        """
        Exports all user stories from an Epic to Jira as individual tickets.
        
        Args:
            epic: The Epic model containing user stories.
            project_key: The target Jira project key.
            
        Returns:
            List[str]: A list of created issue keys.
        """
        created_keys = []
        for story in epic.user_stories:
            # Construct description with Jira Wiki Markup for high-quality formatting
            description = (
                f"*User Story:*\n"
                f"{story.role} {story.goal}, {story.benefit}.\n\n"
                f"*Acceptance Criteria:*\n\n"
            )
            
            for ac in story.acceptance_criteria:
                description += (
                    f"- *Given:* {ac.given}\n"
                    f"  *When:* {ac.when}\n"
                    f"  *Then:* {ac.then}\n\n"
                )

            ticket_key = self.create_issue(
                project_key=project_key,
                summary=story.title,
                description=description
            )

            if ticket_key:
                created_keys.append(ticket_key)
        
        return created_keys
