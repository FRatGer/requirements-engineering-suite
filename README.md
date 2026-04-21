# Requirements Engineering Suite

An AI-driven platform designed to transform unstructured meeting transcripts into production-ready Jira tickets and BPMN 2.0 process models. This project demonstrates advanced LLM orchestration, structured data extraction, and enterprise API integration.

## Key Features

- **Automated Risk Audit:** Identifies logical conflicts and missing information in raw transcripts using Google Gemini.
- **Structured User Story Extraction:** Converts dialogue into standardized User Stories with Gherkin-style Acceptance Criteria.
- **BPMN 2.0 Process Generation:** Automatically generates executable BPMN XML from verbal process descriptions.
- **Enterprise Jira Integration:** Multi-project export functionality supporting Jira Wiki Markup for high-quality documentation.
- **Wizard-Driven UX:** A clean, professional B2B interface built with Streamlit, guiding users from input to export.

## Tech Stack

- **Frontend:** [Streamlit](https://streamlit.io/) (B2B-grade UI/UX)
- **AI/LLM:** [Google Gemini](https://ai.google.dev/) via [LangChain](https://www.langchain.com/)
- **Logic & Models:** Python 3.12+, [Pydantic v2](https://docs.pydantic.dev/) for strict schema enforcement
- **Integration:** Jira Cloud REST API v2
- **Process Modeling:** Custom BPMN 2.0 XML Builder

## Installation

### Prerequisites
- Python 3.12+
- A Jira Cloud Account (API Token required)
- A Google AI Studio API Key (free Tier enough)

### Setup
1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/requirements-engineering-suite.git
   cd requirements-engineering-suite
   ```

2. **Install dependencies:**
   Using `uv` (recommended):
   ```bash
   uv sync
   ```
   Or using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration:**
   Create a `.env` file in the root directory:
   ```env
   GOOGLE_API_KEY=your_gemini_api_key
   JIRA_URL=https://your-domain.atlassian.net
   JIRA_EMAIL=your-email@example.com
   JIRA_API_TOKEN=your_jira_api_token
   ```

## Usage

Start the application:
```bash
streamlit run src/app.py
```

1. **Step 1 (Analysis):** Paste your meeting transcript into the text area.
2. **Step 2 (Audit):** Review the AI-identified risks and gaps.
3. **Step 3 (Mapping):** Refine the generated user stories and assign them to specific Jira projects using the interactive data editor.
4. **Step 4 (Export):** Click "Export" to push all tickets directly to your Jira boards.

## Architecture

The project follows a modular architecture to ensure scalability and maintainability:
- `src/app.py`: UI orchestration and session state management.
- `src/extractor.py`: LLM logic for risk analysis and requirement extraction.
- `src/jira_api.py`: Robust API client for Jira Cloud.
- `src/models.py`: Centralized Pydantic schemas for data integrity.
- `src/llm_client.py`: Configuration and wrapper for Gemini API calls.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
*Developed as a showcase for AI-enhanced Requirements Engineering.*
