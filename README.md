\# YC Companies Intelligence Platform



A production-grade data pipeline that scrapes Y Combinator company data, stores structured and historical records in PostgreSQL, exposes analytics APIs, and visualizes insights via a frontend dashboard.



---



\## 🚀 Architecture Overview



YC Companies Website  

↓  

Playwright-based Scraper (Index + Detail)  

↓  

Incremental Ingestion Logic (Hash-based)  

↓  

PostgreSQL (Companies + Snapshots + Scrape Runs)  

↓  

FastAPI (REST + Analytics APIs)  

↓  

Next.js Frontend (Explorer \& Dashboard)



---



\## 🛠️ Tech Stack



\- Scraper: Python, Playwright

\- Database: PostgreSQL

\- ORM: SQLAlchemy

\- API Layer: FastAPI

\- Frontend: Next.js (React)

\- Charts: Chart.js / Recharts



---



\## 🗄️ Database Schema



\### companies

\- id (PK)

\- yc\_company\_id (unique)

\- name

\- domain

\- first\_seen\_at

\- last\_seen\_at

\- is\_active



\### company\_snapshots

\- id (PK)

\- company\_id (FK)

\- batch

\- stage

\- description

\- location

\- tags (JSON)

\- employee\_range

\- scraped\_at

\- data\_hash (SHA256)



\### scrape\_runs

\- id (PK)

\- started\_at

\- ended\_at

\- total\_companies

\- new\_companies

\- updated\_companies

\- unchanged\_companies

\- failed\_companies

\- avg\_time\_per\_company\_ms



---



\## 🔁 Incremental Scraping Logic



\- Each company is identified by `yc\_company\_id`

\- For every scrape:

&nbsp; - Company data is normalized

&nbsp; - A SHA256 hash is generated from snapshot fields

&nbsp; - A new snapshot is inserted \*\*only if the hash changes\*\*

\- If a company disappears from YC:

&nbsp; - `is\_active` is set to false



\### Benefits

\- No duplicate companies

\- No duplicate snapshots

\- Full historical tracking

\- Safe re-runs (idempotent)



---



\## ⏱️ Performance Metrics



Captured per scrape run:

\- Total runtime

\- Average time per company

\- New vs updated vs unchanged companies

\- Failed companies



All metrics are stored in the `scrape\_runs` table.



---



\## 📡 API Endpoints



\### Companies

\- GET /api/companies

\- GET /api/companies/{id}



\### Analytics

\- GET /api/analytics



\### Scrape Monitoring

\- GET /api/scrape-runs



---



\## 🖥️ Frontend Features



\### Company Explorer

\- Search by name/domain

\- Filter by batch, stage, location

\- Pagination

\- Active/inactive toggle



\### Company Detail Page

\- Company profile

\- Snapshot history

\- Stage change timeline

\- Tag evolution



\### Analytics Dashboard

\- Companies per batch

\- Location distribution

\- Stage breakdown

\- Tag frequency charts



---



\## ▶️ Running Locally



\### Backend

```bash

uvicorn api.main:app --reload



