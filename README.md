# CRM Lead Management System

A full-stack CRM (Customer Relationship Management) web application
built with Django and PostgreSQL. Designed to manage the complete
lead lifecycle — from first contact to conversion.

---

## 🔗 Live Features

- **3 User Roles** — Admin, Salesperson, and Customer Portal
- **Lead Management** — Full CRUD with search, filter, and pagination
- **Analytics Dashboard** — KPI cards, Chart.js bar and doughnut charts
- **Lead Activity Log** — Complete audit trail for every lead
- **Lead Status History** — Automatic tracking of every status change
- **Email Integration** — Send emails directly from the CRM
- **Lead Assignment** — Assign leads to salespeople via AJAX
- **CSV Export** — Download filtered leads as Excel-ready file
- **AI Priority Suggestion** — Anthropic Claude API integration
- **Customer Portal** — Leads can log in to track their enquiry status
- **AJAX Interactions** — Live search, filter, and delete without page reload

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 5.x |
| Database | PostgreSQL |
| Frontend | HTML, CSS, Bootstrap 5, JavaScript |
| Charts | Chart.js |
| AI | Anthropic Claude API |
| ORM | Django ORM |
| Auth | Django Authentication |
| Version Control | Git, GitHub |

---

## 📁 Project Structure
crm_project/

│

├── crm_core/          # Project settings and main URLs

├── leads/             # Lead management app

│   ├── models.py      # Lead, LeadActivity, LeadStatusHistory

│   ├── views.py       # All lead views including AJAX

│   ├── forms.py       # LeadForm, LeadActivityForm, LeadEmailForm

│   └── urls.py        # Lead URL patterns

│

├── dashboard/         # Analytics dashboard app

├── accounts/          # Authentication app

├── portal/            # Customer portal app

│

├── templates/         # All HTML templates

│   ├── base.html      # Master template with Bootstrap

│   ├── leads/         # Lead templates

│   ├── dashboard/     # Dashboard templates

│   ├── accounts/      # Login and profile templates

│   └── portal/        # Customer portal template

│

├── .env               # Environment variables (not in repo)

├── requirements.txt   # Python dependencies

└── README.md          # This file


---

## 🗄️ Database Design

The project uses PostgreSQL with 5 main tables:

| Table | Description |
|---|---|
| `leads_lead` | Core lead data with FK to auth_user |
| `leads_leadactivity` | Activity log — FK to lead and user |
| `leads_leadstatushistory` | Status change history — FK to lead |
| `auth_user` | Django built-in user table |
| `django_session` | Session management |

---

## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/your-username/crm-lead-management.git
cd crm-lead-management
```

### 2. Create and activate virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Create PostgreSQL database
```bash
psql postgres
```
```sql
CREATE DATABASE crm_db;
CREATE USER crm_user WITH PASSWORD 'crm_password123';
GRANT ALL PRIVILEGES ON DATABASE crm_db TO crm_user;
GRANT ALL ON SCHEMA public TO crm_user;
\q
```

### 5. Create .env file
ANTHROPIC_API_KEY=your-api-key-here
### 6. Run migrations
```bash
python manage.py migrate
```

### 7. Create superuser
```bash
python manage.py createsuperuser
```

### 8. Run the server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000`

---

## 👥 User Roles

| Role | Access |
|---|---|
| **Admin** | Full access — all leads, all users, all stats |
| **Salesperson** | Own leads only — cannot delete |
| **Lead/Customer** | Portal only — own enquiry status |

Admin creates all users via the Django admin panel at `/admin/`

---

## 🤖 AI Feature

The AI Lead Priority Suggester uses the Anthropic Claude API to
analyse a lead's status, source, and notes and suggest whether
the lead should be High, Medium, or Low priority for follow-up.

To activate: add your Anthropic API key to the `.env` file.

---

## 📊 Key Business Metrics Tracked

- Total leads and conversion rate
- Pipeline breakdown by status
- Lead source performance analysis
- Individual salesperson performance
- Complete activity audit trail

---

## 🎯 Interview Talking Points

- Built normalised PostgreSQL schema with FK relationships
- Used Django ORM — GROUP BY, COUNT, JOIN, ILIKE queries
- Implemented AJAX for live search and delete without page reload
- Built role-based access control for 3 user types
- Integrated AI API with structured prompt engineering
- Used template inheritance — DRY principle across 15+ templates
- CSV export connects Django directly to Excel workflow

---

## 📝 License

This project was built for portfolio and learning purposes.

---

*Built by Prasun — Business Analyst transitioning into
full-stack development*