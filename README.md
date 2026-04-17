## Recipe Extractor & Meal Planner

This project provides a small end-to-end system that:

- **Scrapes** a recipe blog URL using BeautifulSoup.
- **Extracts structured recipe data** and additional insights using an LLM (Gemini via LangChain).
- **Stores everything in PostgreSQL** via SQLAlchemy.
- Exposes a **FastAPI backend** and a lightweight **React (CDN) frontend** with two tabs:
  - **Extract Recipe**: paste a URL and view the structured result.
  - **Saved Recipes**: browse history, open a details modal, and build a combined shopping list.

---

### Tech Stack

- **Backend**: FastAPI (Python), SQLAlchemy, LangChain + `langchain-google-genai`
- **Database**: PostgreSQL
- **Frontend**: React 18 via CDN in a single `index.html` file
- **Scraping**: `requests` + `beautifulsoup4`

---

### Backend Setup

1. Create and activate a virtual environment.

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate  # Windows PowerShell
pip install -r requirements.txt
```

2. Ensure PostgreSQL is running and create a database (e.g. `recipes`).

3. Set environment variables (or rely on defaults):

```bash
set POSTGRES_USER=postgres
set POSTGRES_PASSWORD=postgres
set POSTGRES_DB=recipes
set POSTGRES_HOST=localhost
set POSTGRES_PORT=5432
set GEMINI_API_KEY=YOUR_GEMINI_KEY
```

4. Start the FastAPI server:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

This will automatically create the `recipes` table.

---

### Frontend Setup

No Node.js backend is used. The frontend is a single static file.

1. From the project root, serve the `frontend` folder with any static server
   (for example, using Python):

```bash
cd frontend
python -m http.server 5173
```

2. Open `http://localhost:5173` in your browser.

3. Ensure the backend is available at `http://localhost:8000` (this is the
   default `API_BASE` inside `frontend/index.html`).

---

### API Endpoints

- **POST** `/api/recipes/extract`
  - Body:
    ```json
    { "url": "https://example.com/your-recipe-url" }
    ```
  - Behaviour:
    - Scrapes the URL.
    - Runs the HTML text through the LLM (`llm.extract_recipe`).
    - Stores the full structured recipe + raw HTML in PostgreSQL.
    - Returns the full recipe as JSON (see sample structure in
      `sample_data/sample_recipe_grilled_cheese.json`).

- **GET** `/api/recipes`
  - Returns an array of recipe summaries:
    - `id`, `title`, `cuisine`, `difficulty`, `created_at`.
  - Used by the **Saved Recipes** (history) tab.

- **GET** `/api/recipes/{id}`
  - Returns the full recipe record for use in the details modal and meal
    planner.

---

### Prompts

Prompts for LangChain / Gemini live in the `prompts/` folder:

- `recipe_extraction.txt`: main structured recipe + generation prompt.
- `nutrition_estimation.txt`: focused nutrition estimate prompt.
- `substitution_generation.txt`: ingredient substitution prompt.
- `meal_planning.txt`: prompt for merging multiple shopping lists (if you
  choose to offload that step to the LLM instead of doing it client-side).

`backend/llm.py` currently uses a single combined prompt equivalent to
`prompts/recipe_extraction.txt`.

---

### sample_data/

The `sample_data/` folder contains:

- `urls.txt` – example tested URL(s).
- `sample_recipe_grilled_cheese.json` – example API output structure that
  matches the assignment’s sample schema.

---

### Testing Instructions

1. Start PostgreSQL and create the `recipes` database.
2. Configure environment variables, including `GEMINI_API_KEY`.
3. Run the FastAPI server.
4. Open the frontend in a browser.
5. In **Tab 1**:
   - Paste a recipe blog URL (e.g. AllRecipes).
   - Click **Extract Recipe**.
   - Verify that:
     - Title, timings, servings, difficulty populate.
     - Ingredients are structured with `quantity`, `unit`, and `item`.
     - Instructions are step-by-step.
     - Nutrition, substitutions, shopping list, and related recipes appear.
6. Switch to **Tab 2**:
   - Confirm the recipe appears in the history table.
   - Click **Details** to open the modal and inspect the full recipe layout.
   - Select multiple recipes (once you have more than one) and click
     **Build Meal Plan** to generate a merged shopping list.

Error handling:
- Invalid or unreachable URLs return a `400` with a helpful message.
- Missing or misconfigured `GEMINI_API_KEY` returns a `500` with guidance.
- Non-recipe pages will return `422` if a confident recipe extraction is not
  possible.

