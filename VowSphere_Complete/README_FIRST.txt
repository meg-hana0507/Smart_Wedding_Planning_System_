VOWSPHERE — START HERE
======================

This is the existing VowSphere Streamlit project with a refreshed visual
design. The current SQLAlchemy models, services, authentication flow,
role separation, and wedding_planner.db database from your uploaded ZIP
have been retained. The database was not migrated or rewritten.

WHAT IS INCLUDED
----------------
- Login and couple registration
- Separate Admin and Couple portals
- Couple dashboard and wedding profile
- Guest, venue, vendor, event, task and expense management
- SQLAlchemy database models and services
- VowSphere styling and a native login card
- Local verification script and Windows launch file

RUN ON WINDOWS
--------------
1. Extract this folder.
2. Open the extracted VowSphere folder in VS Code.
3. Open Terminal > New Terminal.
4. If you already have a working .venv, activate it:
       .venv\Scripts\Activate.ps1
   If PowerShell blocks activation, use this instead:
       .venv\Scripts\activate.bat
5. If this is a new environment, create and activate it:
       py -m venv .venv
       .venv\Scripts\Activate.ps1
6. Install dependencies:
       python -m pip install --upgrade pip
       python -m pip install -r requirements.txt
7. Run the read-only checks:
       python check_vowsphere.py
8. Start the app:
       python -m streamlit run app.py

You can also double-click run_vowsphere.bat after dependencies are installed.

IMPORTANT DATABASE NOTE
-----------------------
The ZIP contains the database file that was inside the project ZIP you
uploaded. Keep a separate copy of database\wedding_planner.db before
replacing any existing local project folder. If you have added new records
after creating the uploaded ZIP, keep your newer local database and copy
that database into this project's database folder before running it.

Do not delete database\wedding_planner_backup.db. It is included as an
additional backup from your uploaded project.

IMPORTANT ACCOUNT NOTE
----------------------
Use your existing account credentials. New registrations create Couple
accounts. Admin access is determined by the role stored in the users table.
Do not run setup_vowsphere_accounts.py unless you intentionally want to
reapply its role assignment logic.

TESTING HONESTY
---------------
The uploaded SQLite database passed its integrity check, all expected
tables were present, ORM read queries succeeded, all Python files compiled,
and the app's module import graph was checked. This build environment did
not have Streamlit installed and could not download packages, so a full
interactive browser launch could not be performed here. Run the local checks
and launch commands above on your Windows machine to complete that final test.


VENUE BOOKING FEATURE
Couples can use Find & Book Venues to filter venues by location, maximum budget and guest capacity, submit a dated booking request, and track its status. Admins can review requests under Venue Booking Requests and set Pending, Approved or Rejected. The venue_bookings table is created automatically on app startup by SQLAlchemy create_all; existing tables and records are preserved.

ROYAL EDITORIAL UI UPDATE
========================
This version includes a complete visual refresh for VowSphere:
- Deep forest-green navigation with champagne-gold accents
- Editorial wedding-photo hero panels and refined typography
- Elevated cards, clearer spacing, softer forms and responsive layouts
- Updated welcome/login presentation

The redesign is presentation-focused. Existing Python workflows, SQLAlchemy
models, venue booking features and the included database have been retained.

For the photographic hero backgrounds and Google Fonts to load, the computer
running the app needs an internet connection. If offline, the app still runs;
backgrounds fall back to the underlying colour treatments and system fonts.

Start the app from this folder with:
  python -m streamlit run app.py
