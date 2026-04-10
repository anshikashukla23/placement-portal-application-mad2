# Placement Portal Application (PPA) 
**Project Overview & Documentation**

This document serves as the complete, human-readable guide to the Placement Portal Application. The codebase was designed strictly keeping simplicity, modularity, and readability in mind. No overly complex, nested 'black-box' logic was used—just straightforward, easy-to-read Python and Javascript according to the fundamental developer patterns.

---

## 💻 Allowed Technology Stack Used
The project was built adhering **100%** to the strict framework constraints listed in the requirements. No other frameworks or libraries were used.

- **Backend API:** Flask (Flask-RESTful structure without heavy abstract extensions)
- **Database:** SQLite (Managed cleanly via Flask-SQLAlchemy)
- **Frontend UI:** VueJS 3 (Bootstrapped lightly with Vite, utilizing standard Context and Routing)
- **Styling:** Bootstrap 5 (Standard HTML utility classes, no custom CSS libraries like Tailwind)
- **Caching:** Redis (Via Flask-Caching to improve dashboard active drive loads)
- **Batch Jobs:** Celery + Redis Broker (Handles background CSV exports and scheduled email generation)
- **Templating:** Jinja2 (Strictly utilized backend-side to assemble HTML structures for mock-emails as per requirements)

---

## ⚙️ Core Application Architecture

The application is structured into two main independent folders: `backend` and `frontend`. 

### 1. Backend (`/backend`)
The backend is structured into Blueprints to keep your codebase incredibly simple and human-readable. Instead of dumping all routes into `app.py`, they are separated logically:

* `models.py`: Programmatically defines the SQLite relationships (`User`, `Student`, `Company`, `Drive`, and `Application`). No manual databases were created.
* `init_db.py`: A simple script you run once. It creates the physical `ppa.db` file, reads `models.py`, and automatically inserts the default `admin` profile so you never have to mess with manual SQL injection.
* `celery_worker.py` & `tasks.py`: Holds the configuration for background tasks decoupled from the main Flask thread. `tasks.py` contains exactly the logic for CSV generation and parsing database stats into Jinja email simulations.
* `/routes`: 
   * `auth.py`: Simple user registration and login token generation.
   * `admin.py`: Secure routes restricted to the `admin` token. Handles verifying companies/drives, blacklisting users, and searching.
   * `student.py`: REST routes for retrieving active placements, parsing CGPA matching regex, and editing basic profile data.
   * `company.py`: REST routes for posting drives to the admin and receiving/updating application states.

### 2. Frontend (`/frontend`)
The frontend leverages clean, standalone `View` components utilizing the modern Vue Composition API (`<script setup>`). It's readable top-to-bottom.

* `src/router/index.js`: Intercepts URLs (like `/admin` or `/student`) and checks your `localStorage` token. If a student tries to access the admin page, they are immediately bounced back to `/login`.
* `src/views/AdminDashboard.vue`: Presents three cards (Students, Companies, Drives) alongside unified tables to click "Approve/Reject" or "Blacklist". 
* `src/views/CompanyDashboard.vue`: A straightforward two-column layout. The left shows jobs they posted with their applicant table; the right provides the form to request a new drive setup. 
* `src/views/StudentDashboard.vue`: Tracks whether the student's CGPA is eligible, stops duplicate application pushes, and provides dynamic search/filtering to make parsing jobs easier.

---

## 🛠️ Detailed Feature Check & Logic Map

Here is exactly how the core functionalities were fulfilled programmatically:

#### Admin Capabilities
* **System Start:** The `admin` user is hard-coded physically inside `init_db.py` to prevent unauthorized admin creation on the normal register screen.
* **Approve / Reject Logic:** Companies create drives, but they default to `status='Pending'`. The Admin sees this table on their dashboard and issues a standard HTTP `PUT` request to activate it.
* **Search / Blacklist:** A custom endpoint in `routes/admin.py` joins the `User` table to dynamically filter active profiles dynamically setting `user.active = False` if deactivated, meaning the user can no longer cleanly log in.

#### Student Actions
* **Custom Profile Handling:** Handled via a local standard Vue form, sending `branch`, `cgpa`, and `resume_link` strings securely across the wire.
* **Strict Eligibility Filtering:** Our `student.py` dynamically scans the written eligibility using a straightforward Python regex (`re.search(r'CGPA\s*>\s*([0-9.]+)')`). If they apply, it extracts that requirement float and explicitly stops it if `student.cgpa < required_cgpa`.

#### Backend Job System (Celery)
* **Background Tasks:** Because emails and CSV generation involve heavy CPU operations, we offload them. The CSV functions (`export_student_applications_csv`) dump the `csv` directly to the server folder, answering the async requirement without freezing the frontend API!
* **Emails / Timed Jobs (Phase 4):** Real automated daily execution using Celery `crontab()`. Since the constraints did not permit loading massive unapproved external mock-email servers like mailtrap into our project, Python pulls real production data (student lists/admin drive counts), processes them natively using Jinja2 strings, and safely writes the formatted HTML files out to the `/backend/mock_emails` environment variable folder. 

---

## 🚀 How to Run the App (Locally)

Because the project explicitly respects isolated frameworks without Docker, you can run everything easily on your own machine.

**Database Initialization (One-time Setup):**
> Inside `/backend`
```bash
python init_db.py
```
*(This builds the SQLite Database without you needing DB Browser).*

**Booting Core Backend (Flask):**
> Inside `/backend`
```bash
python app.py
```

**Booting Batch Jobs (Celery):**
> Inside `/backend`
```bash
celery -A celery_worker.celery_app worker -l info -P eventlet
```

**Booting Interface Engine (Vue):**
> Inside `/frontend`
```bash
npm run dev
```

You can now navigate cleanly to `http://localhost:5173` utilizing the automatically provisioned admin account (`User: admin`, `Pass: admin123`).
