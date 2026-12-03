# Qalamora – AI-Powered Business Automation System 🤖

**Drive Ready – AI Agents | OPC 2026**  
**Roll Number:** 24B11AI371

## 📌 Project Overview

Qalamora is an AI-powered business automation project developed around a fictional personalized calligraphy studio based in Kakinada.

The project demonstrates how Large Language Models (LLMs), AI agents, Retrieval-Augmented Generation (RAG), and multi-agent workflows can be used to automate business operations.

The main objective is to build an intelligent assistant that can understand customer queries, provide product information, extract order details, retrieve business policies, coordinate specialized AI agents, and integrate with external applications.

The project is developed progressively through daily tasks, starting with basic LLM API integration and moving towards a supervisor-based multi-agent system.

## 🎯 Problem Statement

Small businesses often handle customer communication and order management manually.

This can result in:
- Delayed responses to customer queries.
- Incorrect product information.
- Manual order processing.
- Repetitive administrative tasks.
- Difficulty managing customer requests.
- Lack of coordination between business operations.

**Qalamora explores how AI-powered automation can reduce these manual activities while keeping the business owner involved in important decisions.**

## 💡 Project Objectives

- Understand and integrate Large Language Models.
- Develop effective prompts for business-related conversations.
- Maintain conversation context and memory.
- Build AI agents using LangChain.
- Connect AI agents with Python tools.
- Extract and validate structured customer orders.
- Implement RAG using business policy documents.
- Build stateful workflows using LangGraph.
- Implement human-in-the-loop approval.
- Coordinate multiple specialized AI agents using a supervisor.
- Integrate Telegram, Google Sheets and Gmail.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Groq API | LLM inference |
| OpenAI Python SDK | API communication with Groq |
| LangChain | LLM application development |
| LangGraph | Agent workflow and orchestration |
| Pydantic | Data validation and structured output |
| JSON | Structured information exchange |
| PyPDFLoader | Loading PDF documents |
| Hugging Face Embeddings | Text embeddings |
| Chroma | Vector storage and retrieval |
| Google Sheets API | Order storage |
| gspread | Google Sheets integration |
| Telegram Bot API | Customer interaction |
| Gmail SMTP | Email notifications |
| CSV | Sample data and local storage |
| Python Logging | Execution monitoring |

## 📅 Day-Wise Implementation

### Day 1 – LLM Fundamentals and First API Call
- Understood Large Language Models and next-token prediction.
- Integrated Groq using the OpenAI-compatible API.
- Experimented with temperature and token usage.
- Explored context windows and stateless API calls.
- Compared responses with and without business facts.
- Studied hallucinations and conversation history.

### Day 2 – Prompts, Memory and Python for Agents
- Implemented prompt engineering using Role, Facts, Rules and Format.
- Compared responses from different prompts.
- Implemented message classification.
- Extracted structured order information using JSON.
- Created conversation memory with bounded history.
- Implemented Python functions, logging and error handling.

### Day 3 – First AI Agent Using LangChain
- Learned LangChain fundamentals.
- Created customized system prompts.
- Compared baseline and improved prompts.
- Explored the difference between normal LLM calls and AI agents.
- Prepared business tools such as pricing and availability functions.
- Developed the foundation for an agent-based application.

### Day 4 – Tools, Structured Output and Google Sheets
- Created Python tools for product pricing and business information.
- Used Pydantic for structured order extraction and validation.
- Implemented order previews and customer confirmation.
- Explored tool calling and structured output.
- Connected a private Google Sheets test spreadsheet for order storage.

### Day 5 – PDF RAG and Conversation Memory
- Loaded business policy documents using PyPDFLoader.
- Split documents into smaller overlapping chunks.
- Generated embeddings using Hugging Face.
- Stored and retrieved document vectors using Chroma.
- Implemented retrieval-based question answering.
- Explored conversation state and thread isolation using InMemorySaver.

### Day 6 – LangGraph Routing
- Learned LangGraph nodes, edges and conditional routing.
- Implemented structured intent classification.
- Created typed workflow state.
- Developed specialized Inventory, FAQ and Other handlers.
- Used CSV-based sample inventory data.
- Built a stateful customer-query workflow.

### Day 7 – Human-in-the-Loop Approval
- Developed an owner-approval workflow using LangGraph.
- Implemented Sales, approval, Operations and Decline stages.
- Used Pydantic models for structured order data.
- Implemented workflow interruption using interrupt().
- Resumed workflows using Command and checkpointing.
- Ensured orders follow the approval process before recording.

### Day 8 – Qalamora AI Workforce with Supervisor
- Developed a supervisor-managed multi-agent architecture.
- Created specialized Sales & Support, Marketing and Operations agents.
- Implemented supervisor-based task routing.
- Added owner approval before order processing.
- Implemented order persistence and invoice generation.
- Added logging and workflow tests.
- Ensured marketing produces drafts instead of publishing automatically.

### Day 9 – Telegram, Google Sheets and Gmail Capstone
- Developed a Telegram bot for customer interaction.
- Implemented bot commands such as /start, /help, /status and /order.
- Created message routing and order validation.
- Integrated Google Sheets for order recording.
- Integrated Gmail for owner notifications.
- Connected customer-support responses with Groq when configured.
- Added environment-based configuration for API credentials.

## 🏗️ Overall System Architecture

```text
             CUSTOMER / BUSINESS OWNER
                       |
                       v
                 INPUT MESSAGE
                       |
                       v
                LLM / GROQ API
                       |
                       v
                SUPERVISOR AGENT
                       |
          +------------+------------+
          |            |            |
          v            v            v
        SALES       MARKETING    OPERATIONS
       SUPPORT       AGENT        AGENT
          |            |            |
          v            v            |
     Customer       Content         |
     Questions       Drafts         |
          |                         |
          v                         |
     Order Extraction               |
          |                         |
          v                         |
      HUMAN APPROVAL ---------------+
          |
       +--+--+
       |     |
      YES    NO
       |     |
       v     v
    Process Decline
       |
       v
  GOOGLE SHEETS
       |
       v
    GMAIL ALERT
       |
       v
  CUSTOMER RESPONSE
     (TELEGRAM)
```

*This diagram represents the overall project concepts. The individual daily implementations are separate exercises and capstone components, not necessarily one continuously deployed application.*

## 📂 Repository Structure

```text
24B11AI371_DRIVEREADY_OPC_2026/
│
├── Qalamora_Day_1/
│   └── Day-1/
│
├── Qalamora_Day_2/
│   └── Day-2/
│
├── Qalamora_Day_3/
│   └── Day-3/
│
├── Qalamora_Day_4/
│   └── Day-4/
│
├── Qalamora_Day_5/
│   └── Day-5/
│
├── Qalamora_Day_6/
│   └── Day-6/
│
├── Qalamora_Day_7/
│   └── Day-7/
│
├── Qalamora_Day_8/
│   └── Day-8/
│
├── Qalamora_Day_9/
│   └── Day-9/
│       ├── teams.py
│       ├── tools.py
│       ├── agents.py
│       ├── bot.py
│       ├── bot.requirements.py
│       ├── requirements.txt
│       ├── .env.example
│       └── README.md
│
└── README.md
```

Each daily folder contains its corresponding implementation, notebooks, requirements, test files or sample business data where applicable.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/rokhiya-hub/24B11AI371_DRIVEREADY_OPC_2026.git
```

### 2. Open the required daily folder

For example:

```bash
cd 24B11AI371_DRIVEREADY_OPC_2026/Qalamora_Day_8/Day-8
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure API credentials

Set your Groq API key using an environment variable or a private `.env` file, according to the individual day's instructions.

Never upload API keys, passwords or private credentials to GitHub.

### 6. Run the application

Follow the run instructions in the README inside the corresponding daily folder.

For Day 9, configure Telegram, Google Sheets and Gmail credentials using its `.env.example` file and run:

```bash
python bot.py
```

## 🧪 Testing and Evaluation

The repository includes:
- CSV-based test cases.
- Python unit tests.
- LangGraph workflow tests.
- Order validation tests.
- Prompt experiments.
- RAG retrieval evaluation plans.
- Sample business data.

Some live API experiments and external integrations require credentials and actual execution before their results can be verified.

## 🔐 Security and Limitations

- API keys and credentials must be stored in environment variables.
- Google Sheets requires an authorized service account.
- Gmail requires appropriate account configuration and an App Password.
- Sample Qalamora prices and inventory are demonstration data.
- The project does not represent a fully deployed commercial business system.
- Owner approval is required before the Day 7–8 order-processing workflow proceeds.
- Day 9 records orders as new and awaiting owner review; it does not automatically approve production.
- External integrations must be tested with valid credentials.

## 🚀 Future Enhancements

- Build a unified customer and owner dashboard.
- Add persistent database storage.
- Implement authentication and role-based access.
- Add payment gateway integration.
- Introduce live inventory management.
- Improve agent error handling and retry mechanisms.
- Add automated order status tracking.
- Deploy the complete application to a cloud platform.

## 🎓 Learning Outcomes

Through this project, I gained practical experience in:

- LLM API integration and prompt engineering.
- Python-based AI application development.
- Conversation memory and structured output.
- LangChain tools and AI agents.
- Retrieval-Augmented Generation.
- Embeddings and vector databases.
- LangGraph state management and routing.
- Human-in-the-loop workflows.
- Supervisor-based multi-agent architecture.
- External API integration and business automation.

## 👩‍💻 Project Information

**Project:** Qalamora – AI-Powered Business Automation System  
**Program:** Drive Ready – AI Agents  
**Year:** 2026  
**Roll Number:** 24B11AI371  
**GitHub:** https://github.com/rokhiya-hub/24B11AI371_DRIVEREADY_OPC_2026

---

**Built as a hands-on learning project to explore how AI agents can transform traditional business workflows into intelligent, automated systems.** 
