from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Tuple

"""  

This file defines how the data is structured. Using Pydantic, we enforce strict schemas
so the AI output is always predictable:
    * UserStory: Encapsulates the "As a... I want to... So that..." format.
    * ProcessStep: Represents a discrete step in a business process (BPMN node).
    * RiskReport: A list of contradictions or gaps identified by the AI in the raw text.
    
"""


class AcceptanceCriterion(BaseModel):
    """Represents a single Gherkin-style acceptance criterion."""

    given: str = Field(description="The initial context or state before the action.")
    when: str = Field(description="The action or event that triggers the behavior.")
    then: str = Field(description="The expected outcome or state after the action.")


class UserStory(BaseModel):
    """Represents a standardized user story for development tasks."""

    title: str = Field(description="A concise title for the user story.")
    role: str = Field(description="The persona or user type ('As a...').")
    goal: str = Field(description="The desired action ('I want to...').")
    benefit: str = Field(description="The underlying value or reason ('So that...').")
    acceptance_criteria: List[AcceptanceCriterion] = Field(
        description="A list of criteria that must be met for completion."
    )
    priority: Literal["Low", "Medium", "High", "Critical"] = Field(
        description="The business priority of the story."
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Labels for categorization (e.g., 'Frontend', 'Auth').",
    )


class Epic(BaseModel):
    """Represents a high-level epic that groups multiple user stories."""

    epic_title: str = Field(description="The title of the epic.")
    epic_description: str = Field(
        description="A high-level overview of the epic's goals."
    )
    user_stories: List[UserStory] = Field(
        description="The individual user stories belonging to this epic."
    )
    identified_risks: List[str] = Field(
        default_factory=list,
        description="Potential risks or blockers identified for this epic.",
    )


class Lane(BaseModel):
    """Represents a BPMN Lane within a Pool."""

    lane_id: str = Field(
        description="The unique identifier for the lane (e.g., 'Lane_1')."
    )
    name: str = Field(description="The name of the lane (e.g., 'Kunde', 'System').")


class ProcessStep(BaseModel):
    """Represents a single step within a business process."""

    step_id: str = Field(
        description="The unique identifier for the step (e.g., 'Task_1')."
    )
    name: str = Field(description="A short description of the action.")
    role: str = Field(description="The persona or system executing the step.")
    type: Literal["UserTask", "ServiceTask", "Gateway", "StartEvent", "EndEvent"] = (
        Field(description="The BPMN type of the step.")
    )
    lane_id: str = Field(description="The ID of the lane this step belongs to.")
    grid_x: int = Field(description="The horizontal grid position (0, 1, 2...).")
    grid_y: Optional[int] = Field(
        None, description="The vertical grid position (0, 1, 2...)."
    )
    x: Optional[int] = Field(
        None, description="The calculated X-coordinate for diagram layout."
    )
    y: Optional[int] = Field(
        None, description="The calculated Y-coordinate for diagram layout."
    )
    width: Optional[int] = Field(None, description="The width of the element.")
    height: Optional[int] = Field(None, description="The height of the element.")


class SequenceFlow(BaseModel):
    """Represents the connection between two process steps."""

    source_ref: str = Field(description="The step_id of the source step.")
    target_ref: str = Field(description="The step_id of the target step.")
    condition: Optional[str] = Field(
        None, description="The condition for the flow, typically used for gateways."
    )
    flow_name: Optional[str] = Field(
        None, description="The descriptive name of the flow (e.g., 'Ja', 'Nein')."
    )
    waypoints: Optional[List[Tuple[int, int]]] = Field(
        default_factory=list,
        description="A list of (x, y) coordinates representing the path of the flow.",
    )


class BPMNProcess(BaseModel):
    """Represents a complete BPMN business process."""

    process_id: str = Field(description="The unique identifier for the process.")
    process_name: str = Field(description="The descriptive name of the process.")
    lanes: List[Lane] = Field(description="A list of lanes (swimlanes) in the process.")
    steps: List[ProcessStep] = Field(
        description="A list of steps involved in the process."
    )
    flows: List[SequenceFlow] = Field(
        description="A list of sequence flows connecting the steps."
    )


class RiskReport(BaseModel):
    """Represents a report on logical conflicts and missing information in a transcript."""

    identified_conflicts: List[str] = Field(
        description="Logical contradictions found in the transcript (e.g., Stakeholder A wants X, Stakeholder B wants Y)."
    )
    missing_information: List[str] = Field(
        description="Unclear edge cases or missing details (e.g., 'What happens if the server is down?')."
    )
