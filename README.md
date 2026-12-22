# Smart Wedding Planning System

A centralized web-based wedding management application built with **Python**, **Streamlit**, **SQLAlchemy ORM**, and **SQLite**, featuring a cohesive **Royal Editorial UI** (warm ivory canvas, deep forest navigation rail, gold accents, and responsive layout). It helps couples and wedding organizers manage wedding profiles, venues, vendors, budgets, expenses, guests, invitations, events, preparation tasks, and an integrated AI planning assistant in one place.

---

## Key Features & Functional Modules

### Module 1 — Authentication & Wedding Profile
- **Portals:** Dedicated Landing Page, Administrator Portal, and User (Couple) Portal (`modules/authentication/`).
- **Security:** Password hashing via `bcrypt` / `pbkdf2_sha256` and input validation (`auth.py`, `user_login.py`, `user_signup.py`).
- **Wedding Profile:** Create, view, and update couple names, wedding date, location, and total budget (`profile.py`, `modules/ui/wedding_profile.py`), with user-level data isolation.
- **AI Wedding Planning Assistant:** Interactive chat widget integrated in the Wedding Profile view (`backend/chatbot/`).

### Module 2 — Venue & Vendor Management
- Browse, add, edit, and manage wedding venues with location, guest capacity, rental pricing, and contact info (`modules/venue_vendors.py`, `modules/venues.py`).
- Manage service providers across categories (Catering, Photography, Decor, Music, Makeup, etc.) with ratings and vendor booking records.

### Module 3 — Budget & Expense Management
- Set overall wedding budgets, allocate category-wise limits, and record itemized expenses (`modules/expenses/budget_management.py`, `services/budget_management_services.py`).
- Real-time calculation of total spending, remaining balance, percentage utilized, and overspending alerts with analytics views.

### Module 4 — Guest & Invitation Management
- Add, search, filter, and manage guest lists grouped by category (`Family`, `Friends`, `Relatives`, `Colleagues`, `VIP`, `General`) and dietary preference (`Veg`, `Non-Veg`, `Vegan`, `Jain`, `Standard`).
- Track invitation delivery status and RSVP responses (`Pending`, `Accepted`, `Declined`) (`modules/attendees/`, `services/guest_services.py`).

### Module 5 — Event & Task Management
- Schedule wedding ceremonies (`Mehendi`, `Sangeet`, `Haldi`, `Wedding Ceremony`, `Reception`) with dates, start/end times, and locations (`modules/events/event_scheduler.py`, `modules/events_tasks/event.py`).
- Create and update preparation tasks (event-linked or general) with deadlines, priority levels (`High`, `Medium`, `Low`), status tracking (`Pending`, `In-Progress`, `Completed`), and live planning progress (`modules/events/task_tracker.py`, `modules/events_tasks/task.py`).

### Dashboard & Database Explorer
- **Live Dashboard:** Couple summary card, real-time counts (guests, events, tasks, venues, vendors), budget progress bar, upcoming events, and quick module navigation (`modules/ui/dashboard.py`).
- **Database Explorer:** Inspect all 11 SQLite tables, search records, view table schemas, export CSVs, and view RSVP & budget charts (`app.py`).

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend & UI** | Streamlit + Custom CSS (`.streamlit/config.toml`, `styles/style.css`, `modules/ui/theme.py`) |
| **Backend** | Python 3.11+ |
| **ORM** | SQLAlchemy |
| **Database** | SQLite (`wedding_planner.db`) |
| **Data & Analytics** | Pandas, Plotly |
| **Security** | `bcrypt`, `hashlib` (PBKDF2-SHA256) |
| **API / Chatbot Support** | FastAPI (`backend/main.py`, `main.py`, `backend/chatbot/`) |

---

## Database Schema (11 Tables)

Defined in `database/models.py` and initialized via `database/initialize_db.py`:

| Module | Tables |
| :--- | :--- |
| **Module 1** | `users`, `wedding_profiles` |
| **Module 2** | `venues`, `vendors`, `vendor_bookings` |
| **Module 3** | `budget_categories`, `expenses` |
| **Module 4** | `guests`, `invitations` |
| **Module 5** | `events`, `tasks` |

---

## Project Structure

```text
SmartWeddingPlanning/
├── .streamlit/
│   └── config.toml                 # Streamlit light editorial theme config
├── assets/
│   └── wedding_background.jpeg
├── backend/
│   ├── main.py
│   └── chatbot/                    # Intent handler, context & module handlers
├── database/
│   ├── __init__.py
│   ├── base.py                     # Shared SQLAlchemy declarative Base
│   ├── credential_manager.py
│   ├── database.py                 # SQLAlchemy engine & SessionLocal
│   ├── initialize_db.py            # Table creation & DB exports
│   ├── models.py                   # 11 ORM table models across 5 modules
│   ├── schema.sql
│   └── seed_data.py                # Initial sample dataset
├── frontend/                       # Standalone chatbot HTML/CSS/JS assets
├── modules/
│   ├── attendees/                  # Module 4: Guest & invitation management
│   ├── authentication/             # Module 1: Landing, login, signup & profile backend
│   ├── events/                     # Module 5 backend: event_scheduler & task_tracker
│   ├── events_tasks/               # Module 5 UI & CRUD: event.py & task.py
│   ├── expenses/                   # Module 3: Budget & expense UI
│   ├── ui/                         # Shared UI: theme, sidebar, dashboard, wedding_profile
│   ├── venue_vendors.py            # Module 2: Venues, vendors & bookings UI
│   └── venues.py
├── services/
│   ├── auth_service.py
│   ├── budget_management_services.py
│   └── guest_services.py
├── styles/
│   └── style.css                   # Royal Editorial UI stylesheet
├── app.py                          # Main Streamlit application entry point
├── config.py                       # Dynamic SQLite DATABASE_URL configuration
├── main.py                         # FastAPI service endpoints
├── populate_large_dataset.py       # Bulk seed script (60–70 rows per table)
├── test_module1.py                 # Module 1 backend verification script
├── test_module4.py                 # Module 4 verification script
├── test_module5.py                 # Module 5 backend verification script
├── wedding_planner.db              # Persistent SQLite database
├── Project_Report.pdf              # Project documentation report
└── requirements.txt
```

---

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/meg-hana0507/Smart_Wedding_Planning_System_.git
cd Smart_Wedding_Planning_System_
```

### 2. Install Dependencies
Create and activate a virtual environment, then install the required packages:
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install streamlit sqlalchemy pandas plotly bcrypt fastapi uvicorn
```

### 3. Initialize or Seed the Database (Optional — `wedding_planner.db` is included)
```bash
python -m database.initialize_db
python -m database.seed_data
```

### 4. Run the Streamlit Application
```bash
python -m streamlit run app.py
```
Open the URL shown in your terminal (usually `http://localhost:8501`).

#### Demo Accounts (for quick testing)
- **Admin Portal:** `admin@wedding.com` / `Admin@12345`
- **User Portal:** `user@wedding.com` / `User@12345` (or register a new account on the Sign Up page)

---

## Running Backend Verification Tests

```bash
python test_module1.py
python test_module5.py
```
