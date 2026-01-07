# Risk Analysis Tool (OCTAVE-Based)

## Overview
This project is a **Risk Analysis Web Application** developed for my **Information Security Risk Analysis** module.
The application is based on the **OCTAVE (Operationally Critical Threat, Asset, and Vulnerability Evaluation)** framework
and is designed to help organisations identify, measure, and manage information security risks in a structured way.

The system was applied to the **2022 Dis-Chem data breach** case study to demonstrate third‑party risk analysis and POPIA‑aligned mitigation.

---

## Tech Stack
- **Backend:** Python (Flask)
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Frontend:** HTML / CSS (Flask templates)
- **Environment Management:** `.env` file
- **Methodology:** OCTAVE Risk Assessment Framework

---

## Core Features
- Threat identification and tracking
- Impact and likelihood scoring (1–5 scale)
- Automatic total risk calculation
- Residual risk calculation after controls
- Countermeasure tracking
- Structured and repeatable risk assessments

---

## Project Structure
```
project-root/
│
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── models.py
│   ├── templates/
│   └── static/
│
├── migrations/
├── .env
├── requirements.txt
├── run.py
└── README.md
```

---

## Environment Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd project-root
```

---

### 2. Create a Virtual Environment
```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

---

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Environment Variables (.env)

Create a `.env` file in the project root and configure it as follows:

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your_secret_key

DATABASE_URL=postgresql://username:password@localhost:5432/risk_analysis_db
```

Make sure PostgreSQL is running and the database exists.

---

## Database Setup

### 1. Create the Database
```sql
CREATE DATABASE risk_analysis_db;
```

---

### 2. Run Migrations
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

---

## Running the Application
```bash
flask run
```

or

```bash
python run.py
```

The application will be available at:
```
http://127.0.0.1:5000
```

---

## How the Application Works
1. Users define information security threats
2. Each threat is scored for **impact** and **likelihood**
3. The system calculates **total risk**
4. Controls are applied
5. **Residual risk** is recalculated
6. Results support informed decision‑making and compliance tracking

---

## Strengths
- Simple and intuitive design
- Business‑focused risk evaluation
- POPIA‑aligned approach
- Easily extendable into enterprise environments

---

## Limitations
- Manual scoring may introduce bias
- No real‑time monitoring
- No automated alerting

---

## Future Enhancements
- Real‑time dashboards
- Automated alerts
- Audit logging
- Risk appetite thresholds
- Cost‑benefit analysis integration

---

## Conclusion
This application demonstrates how the **OCTAVE framework** can be implemented in a practical web‑based system.
It reinforces that information security risk management is a **continuous process** that combines governance,
processes, and technology.

---

**Author:** Nathi Tshabalala  
**Module:** Information Security Risk Analysis  
