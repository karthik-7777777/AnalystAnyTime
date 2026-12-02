# AnalystAnyTime 📊🤖

**An AI-powered data analysis assistant that helps users understand, analyze, and clean datasets using natural language.**

AnalystAnyTime is designed for students, small businesses, and users who want to perform data analysis without writing complex code or SQL queries.

Upload a dataset, ask questions in plain English, receive data-driven answers, visualize insights, and preview cleaned data through an interactive interface.

---

## 🚀 Features

### 1. Dataset Upload
- Upload CSV, XLSX, and XLS datasets.
- Automatically inspect uploaded datasets.
- Identify column names, data types, and dataset dimensions.

### 2. Automated Data Profiling
- Generate dataset summaries.
- Identify missing values.
- Inspect column types and statistical information.
- Detect potential data-quality issues and unusual values.

### 3. AI-Powered Data Analysis
- Ask questions about your dataset using natural language.
- Interpret user questions and map them to available dataset columns.
- Generate SQL queries based on the dataset structure.
- Execute analytical queries using DuckDB.
- Receive explanations of calculated results using an LLM.

### 4. Data Visualization
- Recommend suitable charts based on analysis results.
- Generate visual representations of data.
- Present analytical insights in an understandable format.

### 5. Data Cleaning
- Identify common data-quality problems.
- Preview suggested cleaning operations.
- Handle missing and invalid values.
- Review cleaned data before downloading it.

### 6. Session Management
- Maintain dataset-related session information.
- Associate uploaded datasets with their sessions.
- Support temporary dataset handling and cleanup.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, TanStack Start, Vite |
| Backend | Python, FastAPI |
| Data Processing | Pandas, NumPy |
| Query Execution | DuckDB |
| AI / LLM | LangChain, Groq |
| Workflow Orchestration | LangGraph |
| Visualization | Python chart-rendering tools |
| Development Tools | VS Code, Git, GitHub |

---

## 🏗️ Project Architecture

```text
                 USER
                   |
                   v
          React Frontend
                   |
                   v
             FastAPI API
                   |
          Dataset Upload
                   |
                   v
          Dataset Processing
                   |
          +--------+--------+
          |                 |
          v                 v
     Pandas Profiling   Data Cleaning
          |                 |
          +--------+--------+
                   |
                   v
          Natural Language Query
                   |
                   v
          LLM Query Generation
                   |
                   v
            SQL Validation
                   |
                   v
             DuckDB Engine
                   |
                   v
           Analysis Results
                   |
          +--------+--------+
          |                 |
          v                 v
    Chart Recommendation  LLM Explanation
          |                 |
          +--------+--------+
                   |
                   v
             Frontend UI
```

---

## 📁 Project Structure

```text
AnalystAnyTime/
│
├── app/
│   ├── api/
│   │   ├── analysis.py
│   │   ├── clean_preview.py
│   │   ├── cleaning.py
│   │   ├── sessions.py
│   │   └── uploads.py
│   │
│   ├── services/
│   │   ├── analyzer.py
│   │   ├── chart_recommender.py
│   │   ├── chart_renderer.py
│   │   ├── cleaner.py
│   │   ├── dataset_store.py
│   │   ├── profiler.py
│   │   ├── result_explainer.py
│   │   ├── session_store.py
│   │   ├── sql_executor.py
│   │   └── sql_generator.py
│   │
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── lib/
│   │   ├── routes/
│   │   └── services/
│   ├── package.json
│   └── vite.config.ts
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.12+
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/karthik-7777777/AnalystAnyTime.git

cd AnalystAnyTime
```

### 2. Backend Setup

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in your backend `.env` file, including your LLM provider API key.

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Open the local URL printed by Vite in your browser.

---

## 🔄 Application Workflow

1. Upload a dataset.
2. Automatically inspect and profile the dataset.
3. Ask analytical questions using natural language.
4. Convert the question into an appropriate analytical query.
5. Validate and execute the query using DuckDB.
6. Generate visualizations and explain the results.
7. Preview data-cleaning operations.
8. Download the cleaned dataset.

---

## 🎯 Project Objective

The main objective of AnalystAnyTime is to make data analytics more accessible by combining traditional data-processing tools with AI-powered natural language interaction.

Instead of requiring users to manually write SQL queries or perform repetitive analysis, AnalystAnyTime provides an interface where users can interact with their datasets conversationally.

---

## 🔮 Future Enhancements

- Support for additional file formats.
- Advanced statistical analysis.
- More interactive visualizations.
- Improved AI-driven analytical workflows.
- Scalable cloud deployment.
- Enhanced session and dataset storage.

---

## 👨‍💻 Author

**Karthik**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: [karthik-7777777](https://github.com/karthik-7777777)

---

⭐ If you find this project useful, consider giving it a star!
