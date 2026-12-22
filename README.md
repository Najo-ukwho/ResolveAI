# ResolveAI – Agentic IT Support Ticket Assistant

ResolveAI is an agentic AI-based IT support ticket assistant built using Python, LangGraph, and the Gemini API. It analyses IT support tickets, classifies issues, retrieves relevant troubleshooting knowledge, and generates structured resolution suggestions for human review.

## Features

- **Ticket classification:** Categorises incoming tickets into application errors, database connectivity, and authentication issues.
- **Priority assessment:** Assigns a priority level to each ticket.
- **Knowledge retrieval:** Retrieves relevant troubleshooting notes from a ChromaDB knowledge base.
- **AI-powered resolution:** Uses the Gemini API to generate structured troubleshooting steps and proposed responses.
- **Ticket management:** Stores submitted tickets and their analysis in SQLite.
- **Human-in-the-loop review:** Keeps a human reviewer responsible for approving proposed resolutions.

## Supported Ticket Categories

- Application errors
- Database connectivity
- Authentication failures

## Workflow

1. A user submits an IT support ticket through the Streamlit dashboard.
2. The workflow classifies the ticket and determines its priority.
3. Relevant troubleshooting information is retrieved from the ChromaDB knowledge base.
4. The Gemini API generates a proposed resolution using the retrieved information.
5. The analysis and recommendations are displayed for human review.

## Technology Stack

- **Language:** Python
- **Agent workflow:** LangGraph
- **LLM:** Google Gemini API
- **Vector database:** ChromaDB
- **Application database:** SQLite
- **Frontend:** Streamlit

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Najo-ukwho/ResolveAI
cd ResolveAI
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Do not commit your `.env` file or expose your API key.

### 5. Run the application

```bash
streamlit run frontend/dashboard.py
```

## Safety and Limitations

ResolveAI is an MVP demonstration. It generates recommendations based on retrieved knowledge and available ticket information. It does not automatically execute commands, modify production systems, or perform infrastructure changes. All proposed resolutions require human review.

## Future Improvements

- More precise retrieval based on individual error descriptions.
- Expanded troubleshooting knowledge base.
- Improved ticket classification and priority assessment.
- Integration with external ticketing systems.
- More advanced human approval and feedback mechanisms.