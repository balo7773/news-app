# 📑 Financial News App – Project Documentation

---
## Recent Progress & Actions

- **Folder Structure:**  
  - Created `frontend`, `backend`, and `docs` folders as per `architecture-rules.yaml`.
  - Added `SYMLINK.txt` in each folder referencing relevant phase YAMLs and documentation.

- **Backend Setup:**  
  - Created `backend/requirements.txt` with all core dependencies:
    - fastapi, sqlalchemy, mysqlclient, alembic, python-dotenv, uvicorn, redis, pytest, httpx, loguru.
  - Option to add `requests` for compatibility.

- **Phased Documentation:**  
  - Each major step (database, backend API, frontend architecture, deployment) is documented in its own YAML file.
  - Folders reference their respective phase YAMLs for traceability.

- **Frontend Architecture:**  
  - Defined layout, features, and user journey in `phase3-frontend_architecture.yaml`.
  - Planned for responsive, accessible UI with carousel, grid, filters, alerts, bookmarks, and authentication.

- **Deployment:**  
  - Outlined local deployment strategy in `phase4-deployment.yaml` (Docker, docker-compose, .env, etc.).

- **Optional Features:**  
  - Admin dashboard, analytics, push notifications, bookmarks, audit logs, and dark/light mode are planned for future expansion and referenced in the README under an "Optional" section.

---

## 0. Project Planning & Phase Documentation

### 0.1 Planning Approach & Phase Breakdown

This project follows a phased, ground-up architecture and implementation strategy to ensure scalability, maintainability, and clarity. Each phase is carefully documented and builds on the previous, with explicit design decisions and tradeoffs discussed and recorded.

#### **Phase 1: Database Design**
- **Goal:** Establish a normalized, scalable schema for storing news, sources, categories, users, and user alerts.
- **Process:**
  - Defined tables for `news`, `sources`, `categories`, `users`, and `user_alerts`.
  - Specified relationships (e.g., news to source/category, user alerts to users/categories/sources).
  - Chose MySQL as the database, SQLAlchemy as ORM, and Alembic for migrations.
  - Enforced unique constraints (e.g., news link, user email).
  - Planned for optional tables (bookmarks, roles, audit logs, archiving).
  - Security: Use `.env` for credentials, sanitize inputs, version-control migrations.
  - Notes: Authentication required only for alert/bookmark features; timestamps omitted from news as per requirements.

#### **Phase 2: Backend API Layer**
- **Goal:** Implement the backend API for news aggregation, parsing, caching, and user alerts.
- **Process:**
  - Adopted FastAPI for the backend, following a controller → service → repository pattern.
  - Integrated SQLAlchemy models and Alembic migrations based on phase 1 schema.
  - Chose `feedparser` for robust RSS parsing, with fallback to BeautifulSoup for edge cases.
  - Designed polling logic:
    - Configurable polling intervals per RSS provider.
    - Efficient fetching: Check latest item first; skip parsing if already in DB.
    - If X consecutive feeds (default 3, configurable) have no new items, skip further processing.
    - Exception handling for high-priority sources.
  - Implemented Redis caching to reduce redundant RSS requests and improve performance.
  - Scheduled jobs (APScheduler/Celery) for polling and automated deletion of old news (default retention: 30 days, configurable).
  - Optionally archive old news for analytics/history.
  - User alerts: On new news insert, match user preferences and send notifications asynchronously (email, push optional).
  - Monitoring: Log skipped feeds, failed fetches, parsing errors, and alert failures; retry with exponential backoff.
  - All configuration values (intervals, retention, etc.) adjustable via `.env` or config files.
  - Optional features (admin source management, analytics, push notifications) documented for future phases.

#### **General Observations & Best Practices**
- Each phase is documented in its own YAML file for clarity and versioning.
- Tradeoffs (e.g., polling interval, deletion vs. archiving) are discussed and made configurable.
- Security, scalability, and maintainability are prioritized at every step.
- Optional/admin features are planned for future expansion but not included in the core MVP.

---

## 1. Project Overview
**Title:** Financial News App  
**Purpose:** Provide users with timely financial news from multiple sources.  

**Scope:**  
- ✅ What it will do:  
  - Fetch financial news from RSS feeds.  
  - Display news in a user-friendly interface.  
  - Provide filters for category, source, and latest updates.  
  - Notify users about breaking news (opt-in alerts).  
  - Use caching to avoid redundant server calls.  

- ❌ What it will not do:  
  - Host original news content.  
  - Display full articles directly in-app.  
  - Allow community interactions (comments, chats, etc.).  

---

## 2. Requirements

### Core Features
- Display financial news (title, source, timestamp, snippet, link).
- Filter by category (e.g., stocks, crypto, forex, economy).
- Filter by source (Bloomberg, Reuters, etc.).
- Filter by recency (latest posts).
- Alerts/notifications for opted-in users.
- Caching system to reduce redundant fetches.

### Optional Features (future)
- Admin dashboard to manage news sources.
- Bookmark/favorite articles.
- Dark/light mode toggle.
- Trending analysis (e.g., most covered topics).

### Non-Functional Features
- **Performance:** Async requests, caching, pagination.
- **Security:** Protect API keys, sanitize inputs, limit scraping abuse.
- **Scalability:** Add new sources easily.
- **Reliability:** Fallback plan if a source fails.

---

## 3. Design

### Tech Stack
- **Frontend:** ReactJS
- **Backend:** FastAPI
- **Database:** MySQL
- **Data Scraping:** BeautifulSoup (RSS feeds)
- **Caching:** In-memory (Redis or Python dict w/ TTL)

### High-Level Architecture
`[News Sources (RSS)] → [Backend API (FastAPI)] → [Cache Layer] → [Database] → [Frontend (ReactJS)]`


### UI Sketch (idea)
- **Header:** App name + search bar
- **Sidebar:** Filters (category, source)
- **Main content:** News cards (title, snippet, source, timestamp)
- **Footer:** Optional credits / disclaimer

---

## 4. Deployment & Maintenance

**Phase 1:** Localhost testing  
**Phase 2:** Backend → Railway / Render / Heroku  
**Phase 3:** Frontend → Vercel / Netlify  

**Maintenance:**  
- Update/add/remove RSS source links regularly.  
- Monitor caching performance.  
- Add new categories when needed.  

---

## 5. Risks & Constraints
- RSS feeds may change or become unavailable → need fallback APIs.  
- Cache might grow too large → must implement TTL expiration.  
- Legal: Ensure scraping respects `robots.txt` and fair use.  

---

## 6. Future Ideas
- Personalized news feed (based on user preferences).  
- NLP-powered summaries of news.  
- Sentiment analysis of financial articles.  
- Mobile version (React Native).  

---

## 6. AI Integration Strategy

### 6.1 Code Generation
- **IDE/CLI Assistance:**  
  - Use AI agents (e.g., GPT extensions or Copilot) to scaffold React components, FastAPI routes, and MySQL models.  
  - Auto-generate CRUD endpoints for the database.  
  - Suggest caching logic (e.g., Redis TTL or in-memory strategies).  

- **Workflow:**  
  - Developer outlines the feature (e.g., “filter news by category”).  
  - AI expands it into functional code.  
  - Developer tests and integrates.  

✅ *Example Prompt:*  
> *“Generate a FastAPI endpoint `/news/category/{name}` that fetches news by category from MySQL, applies caching, and returns JSON.”*  

---

### 6.2 Testing
- **Unit Testing:**  
  - AI generates `pytest` tests for backend endpoints.  
- **Integration Testing:**  
  - Create test cases that validate backend–database–cache interactions.  

- **Workflow:**  
  - Developer states the test objective.  
  - AI generates `pytest` or Jest files.  
  - Tests are executed and refined manually.  

✅ *Example Prompt:*  
> *“Write pytest unit tests for the FastAPI endpoint `/news/source/{source}` with valid and invalid inputs.”*  

---

### 6.3 Documentation
- **Docstrings & Inline Comments:**  
  - AI generates Google-style or NumPy-style docstrings for Python functions.  
  - Inline comments for complex sections (e.g., cache invalidation).  

- **README.md Maintenance:**  
  - AI helps update feature descriptions.  
  - Summarize commits into changelog entries.  

- **Workflow:**  
  - Highlight code → ask AI to generate docstrings/comments.  
  - After new feature, prompt AI to update README.  

✅ *Example Prompt:*  
> *“Generate docstrings and inline comments for this caching utility function.”*  

---

### 6.4 Context-Aware Techniques
- **API Specs:**  
  - Feed FastAPI’s OpenAPI schema into AI for consistent endpoint docs/tests.  
- **File Trees:**  
  - Share repo structure to help AI suggest file placement for utilities or modules.  
- **Diffs / Git Integration:**  
  - Feed `git diff` into AI to auto-generate commit messages, tests, or README updates.  

✅ *Example Prompt:*  
> *“Here’s my git diff for adding caching. Generate test cases and update the README accordingly.”*  

---

### 6.5 Advanced AI Use (Optional)
- **Summarization:** Use AI to generate short summaries of financial news.  
- **Sentiment Analysis:** Classify articles as positive, negative, or neutral in market tone.  
- **Chatbot Interface:** Enable queries like *“What’s the latest crypto news?”* with filtered results.  

---


## 7. Contribution Guidelines (optional for personal project)
- Fork, clone, and create PRs if you want to collaborate.  
- Issues can be raised for bugs, features, or improvements.  

---

## 8. License (optional)
Add an open-source license if needed (MIT, Apache, etc.).  

---
## 9. Contact Information
- Email: balogunabdulmalik04@gmail.com
- GitHub: [github.com/balo7773](https://github.com/balo7773)