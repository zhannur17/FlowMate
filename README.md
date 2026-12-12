# FlowMate

### Intelligent Employee Onboarding Agent

*A smarter start for every employee.*

FlowMate is an AI-powered employee onboarding assistant that helps new employees navigate company policies, complete onboarding tasks, manage training sessions, and submit equipment requests through natural language.

Built for the **AGENT STACK 48 Hackathon**.

## Problem

Employee onboarding is often fragmented across corporate documents, HR systems, spreadsheets, and internal communication channels.

New employees frequently struggle to:

- Understand company policies.
- Identify their next onboarding tasks.
- Track onboarding progress.
- Schedule mandatory training.
- Request necessary workplace equipment.
- Find reliable answers without repeatedly contacting HR.

FlowMate brings these activities together into one intelligent, personalized workspace.

## Solution

FlowMate combines generative AI, semantic retrieval, Model Context Protocol (MCP), and human-controlled action execution.

Unlike a conventional chatbot, FlowMate can retrieve employee-specific information, search corporate documents, and execute approved operations that modify application data.

## Key Features

- **Personalized Dashboard:** Employee-specific onboarding progress, upcoming tasks, and training sessions.
- **AI Assistant:** Natural language interaction powered by Gemini.
- **Retrieval-Augmented Generation:** Semantic retrieval of relevant corporate policies with visible source references.
- **MCP Integration:** Nine tools for retrieving information and performing onboarding operations.
- **Human-in-the-Loop:** Employees review and confirm proposed actions before execution.
- **Task Management:** Track onboarding tasks, priorities, deadlines, and completion statuses.
- **Training Management:** View and schedule training sessions.
- **Equipment Requests:** Submit equipment requests for manager review.
- **Corporate Knowledge Base:** Search and browse company policies.
- **Persistent Embedding Cache:** Reuse document embeddings across MCP process restarts.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| AI Agent | Google Gemini |
| Embeddings | Gemini Embedding API |
| Agent Integration | Model Context Protocol (MCP) |
| Database | SQLite, SQLAlchemy |
| Semantic Search | NumPy, Cosine Similarity |
| UI/UX Design | Figma, Google Stitch |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    U[Employee] --> F[React Frontend]
    F --> B[FastAPI Backend]
    B --> A[Gemini AI Agent]
    A --> M[MCP Server]
    M --> D[(SQLite Database)]
    M --> S[Semantic Search]
    S --> C[(Persistent Embedding Cache)]
    S --> E[Gemini Embedding API]
    A --> H[Pending Action Store]
    H --> F
    F -->|Employee confirmation| B
    B -->|Execute confirmed action| M
```

## MCP Tools

| Tool | Purpose | Type |
|---|---|---|
| get_employee_profile | Retrieve employee information | Read |
| get_onboarding_tasks | Retrieve assigned onboarding tasks | Read |
| get_onboarding_progress | Calculate onboarding progress | Read |
| search_company_policies | Retrieve relevant corporate policies | Read |
| get_training_sessions | Retrieve training schedule | Read |
| get_equipment_requests | Retrieve equipment requests | Read |
| update_task_status | Modify onboarding task status | Action |
| schedule_training | Create a training session | Action |
| request_equipment | Submit an equipment request | Action |

## Human-in-the-Loop

FlowMate separates AI-generated action proposals from actual execution.

1. The employee submits a natural language request.
2. Gemini identifies the appropriate MCP tool and arguments.
3. The backend stores the proposed action with a unique identifier.
4. The employee reviews the action details.
5. The employee confirms or cancels the action.
6. Confirmed actions are executed through MCP.
7. Results are reflected in the employee workspace.

Pending actions expire after ten minutes. Previously executed or cancelled actions cannot be executed again within the same running backend process.

Employee confirmation authorizes the submission of a request. It does not replace managerial approval of equipment procurement.

## Demonstration Dataset

FlowMate uses a fictional company, NovaTech Solutions, with synthetic employee and corporate data.

| Entity | Records in the extended test dataset |
|---|---:|
| Employees | 15 |
| Onboarding tasks | 180 |
| Training sessions | 61 |
| Equipment requests | 47 |
| Company policies | 40 |
| Total | 343 |

The dataset includes six departments, three office locations, multiple work formats, and different onboarding progress scenarios.

Record counts may change as users perform actions. A fresh database may contain fewer records than the test dataset because the latter includes manually created test records.

## Semantic Search and RAG

FlowMate converts company policies and employee questions into vector embeddings.

Cosine similarity is used to rank corporate documents. The most relevant documents are provided to Gemini as context for generating grounded answers.

Retrieved sources and MCP execution details are visible in the AI Assistant interface.

### Persistent Embedding Cache

Document embeddings are stored in a local SQLite cache.

Cache keys incorporate the embedding model, task type, and document content. Modified documents therefore receive new embeddings.

With 40 unchanged documents and a populated cache:

| Metric | Before caching | After caching |
|---|---:|---:|
| Embedding API calls for a new search process | 41 | 1 |
| Calculated API call reduction | — | 97.56% |

The initial indexing of 40 corporate documents took 16.46 seconds in the development environment.

The API call reduction is a calculation based on the implemented retrieval workflow, not an independently measured end-to-end latency improvement.

## Testing Results

Manual functional and integration testing covered:

- Employee profile switching.
- Onboarding progress calculation.
- Corporate policy retrieval.
- Equipment request submission.
- Action confirmation and cancellation.
- Duplicate equipment request prevention.
- Rejection of previously cancelled actions.
- Training scheduling.
- Task status updates.
- Repeated database initialization without increasing record counts.

### RAG Evaluation

Five answerable corporate policy questions returned correct answers during manual testing. The expected primary document appeared first in the successful retrieval results.

After implementing persistent embedding caching, three repeated question scenarios were processed successfully, including a question about an undocumented employee benefit.

These results represent a small manual evaluation and should not be interpreted as a general accuracy guarantee.

## Application Pages

1. Overview Dashboard
2. My Tasks
3. Training
4. Equipment
5. Company Policies
6. AI Assistant

## Project Structure

```text
FlowMate/
├── backend/
│   ├── actions.py
│   ├── agent.py
│   ├── database.py
│   ├── main.py
│   ├── mcp_client.py
│   ├── mcp_server.py
│   ├── models.py
│   ├── seed.py
│   ├── seed_extended.py
│   └── semantic_search.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── api.ts
│   │   ├── App.tsx
│   │   ├── App.css
│   │   └── index.css
│   └── package.json
├── .gitignore
└── README.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/zhannur17/FlowMate.git
cd FlowMate
```

### 2. Create a Python virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the Python dependencies using the project's requirements file.

```bash
pip install -r backend/requirements.txt
```

### 3. Configure environment variables

Create a `backend/.env` file.

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
EMBEDDING_MODEL=gemini-embedding-001
```

Use Gemini model identifiers available to your API account.

Never commit real API keys.

### 4. Initialize the database

```bash
python -m backend.seed
python -m backend.seed_extended
```

### 5. Initialize the embedding cache

```bash
python -m backend.semantic_search
```

### 6. Start the backend

```bash
python -m uvicorn backend.main:app --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

### 7. Start the frontend

Open a separate terminal.

```bash
cd frontend
npm install
npm run dev
```

Open:

http://localhost:5173

## Current Limitations

FlowMate is a hackathon MVP intended for demonstration with synthetic data.

- Production authentication and role-based authorization are not implemented.
- Pending action storage is currently in memory.
- Manager approval workflows are not yet implemented.
- Conversation history is displayed in the frontend but is not persisted as long-term agent memory.
- Semantic retrieval does not currently use a calibrated relevance threshold.
- The evaluation dataset is limited in size.

## Future Development

- Secure employee authentication and role-based access control.
- Dedicated HR and manager dashboards.
- Persistent action approval records and audit logs.
- Multi-turn conversational memory.
- Integration with enterprise HR platforms.
- Calendar and notification integrations.
- Multilingual onboarding content.
- Automated RAG evaluation and regression testing.

## Author

**Zhannur Meirambek**

Solo Developer — FlowMate

AGENT STACK 48 Hackathon

GitHub: https://github.com/zhannur17

---

FlowMate — A smarter start for every employee.