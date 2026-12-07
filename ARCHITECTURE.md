# Architecture

A proof of concept that lets people ask questions about a MySQL database in plain English. An LLM (Google Gemini) turns each question into SQL, and the SQL runs against the database.

## The big picture

```
 CSV files ──load──▶  MySQL database
 (Data_CSV/)         (regional_sales_data)
                          │  ▲
              table schema│  │ SQL result
                          ▼  │
 User question ──▶  LangChain  ──▶  Gemini  ──▶  SQL query
                    (prompt + schema)            │
                                                 ▼
                                      run on MySQL ──▶ answer
```

## Components

| Component | What it does |
|---|---|
| **Data (`Data_CSV/`, `data_dump/`)** | Raw sales data as CSVs: customers, products, regions, sales orders, 2017 budgets. Loaded into MySQL by hand. |
| **MySQL** | Stores the data. Notebooks connect through SQLAlchemy using `mysql+pymysql://user:pass@localhost:3306/<schema>`. |
| **LangChain `SQLDatabase`** | Reads the table definitions, plus a few sample rows, so the LLM knows the schema. Also runs the final SQL. |
| **Gemini (`gemini-2.0-flash`)** | The LLM that writes the SQL. |
| **Prompt template** | Tells the model: "Given this schema, write one SQL query for this question. Return only the SQL." |
| **Output parsing** | A regex pulls the SQL out of the model's markdown code block before it runs. |
| **RAGAS (evaluation)** | Scores the generated SQL against hand-written reference queries. |

## The code: four notebooks

There are no scripts or app. Each notebook is a separate experiment.

1. **`gemini.ipynb`: chain-based approach (the core flow)**
   1. Connect to MySQL (`regional_sales_data`).
   2. Build a prompt with `{schema}` and `{question}` placeholders.
   3. Build the chain: `schema → prompt → Gemini → string parser`.
   4. Ask a question, extract the SQL, and run it with `db.run(query)`.

2. **`Gemini Chatbot.ipynb`: the same chain**, an earlier version against a `text_to_sql` database. It stops after generating the SQL and doesn't run it.

3. **`Gemini Chatbot (including RAGAS).ipynb`: chain plus evaluation**
   - Runs five test questions through the chain.
   - Compares the generated SQL to reference SQL.
   - Scores it with RAGAS (`ContextPrecision`, `RubricsScore`, `AspectCritic`).
   - Uses a Groq model (`gemma2-9b-it`) as the judge and HuggingFace embeddings.

4. **`Agentic Approach.ipynb`: agent-based approach**
   - Uses LangChain's `SQLDatabaseToolkit` with a LangGraph ReAct agent.
   - The agent has four tools: list tables, get table info, check a query, run a query.
   - It decides for itself which tools to call, and can fix its own SQL errors.

### Chain vs. agent

| | Chain | Agent |
|---|---|---|
| Flow | Fixed: one LLM call, then run | The LLM chooses its steps |
| Speed and cost | Faster and cheaper | Slower, more LLM calls |
| Error handling | None; bad SQL just fails | Can inspect the schema and retry |
| Best for | Simple questions | Multi-table or tricky questions |

## Known gaps

- Credentials and API keys are hard-coded in the notebooks. Move them to environment variables.
- The chain approach runs whatever SQL the model returns. Use a read-only DB user.
- No UI. The README suggests Streamlit or Flask as a next step.
- Evaluation covers only five simple questions.
