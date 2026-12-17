# AI Multi-Agent e-Portal for Case Management and Hearing Prioritization

An AI-assisted e-Portal designed to streamline legal case management through document text extraction, precedent retrieval, case-priority assessment, lawyer matching, and priority-aware hearing scheduling.

## Overview

The AI Multi-Agent e-Portal provides a centralized platform for managing legal cases and supporting different participants in the case-management process.

The system uses task-specific agents to assist with repetitive tasks and provide recommendations. Important decisions, including hearing approval and legal review, remain under authorized human supervision.

## Key Features

- **Role-Based Authentication:** Separate access for Litigants, Lawyers, Judges, Registrars and Administrators.
- **Case Management:** Register cases, maintain case information and track case workflows.
- **OCR Agent:** Extract text from uploaded documents and scanned images using Tesseract OCR.
- **Precedent Retrieval Agent:** Retrieve relevant records from the portal's local precedent knowledge base using case-type and keyword matching.
- **Priority Scoring Agent:** Calculate preliminary case-priority scores using rule-based indicators, urgency and case information.
- **Hearing Scheduling Agent:** Recommend hearing slots using registered judge availability and case priority.
- **Lawyer Matching:** Identify eligible lawyers based on case type and expertise, with litigant-controlled selection.
- **Human Review:** Judges can review proposed hearing schedules and approve, reject or modify proposals.
- **Notifications:** Provide users with case-related updates and reminders.
- **Administrative Management:** Review professional accounts, approve or revoke access, manage account status and maintain platform administration.

## Technology Stack

### Frontend
- React
- JavaScript
- React Router
- Vite
- CSS

### Backend
- Python
- FastAPI
- SQLite
- Pydantic

### AI and Document Processing
- Tesseract OCR
- PyMuPDF
- Pillow
- Rule-based priority assessment
- Keyword-based precedent retrieval

## System Architecture

The application follows a frontend-backend architecture.

1. Users interact with the React frontend.
2. Requests are sent to the FastAPI backend.
3. Authentication and role-based authorization control access.
4. Task-specific agents process authorized requests.
5. SQLite stores application records and workflow information.
6. Results and recommendations are returned to the frontend for review.

## Project Structure

```text
AI-Multi-Agent-ePortal-Case-Management/
│
├── backend/
│   ├── admin_routes.py
│   ├── auth.py
│   ├── auth_routes.py
│   ├── database.py
│   ├── judge_routes.py
│   ├── lawyer_routes.py
│   ├── main.py
│   ├── security.py
│   └── requirements.txt
│
├── public/
│
├── src/
│   ├── assets/
│   ├── components/
│   ├── pages/
│   ├── App.jsx
│   ├── index.css
│   └── main.jsx
│
├── .gitignore
├── package.json
├── package-lock.json
└── vite.config.js
```

## Getting Started

### Prerequisites

- Python
- Node.js and npm
- Tesseract OCR installed on the system

### 1. Clone the Repository

```bash
git clone https://github.com/bhuvannayak98-prog/AI-Multi-Agent-ePortal-Case-Management.git
cd AI-Multi-Agent-ePortal-Case-Management
```

### 2. Set Up the Backend

```bash
python -m venv venv
```

Activate the virtual environment.

Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Configure the required environment variables in `backend/.env` before starting the application.

### 3. Start the Backend

From the repository root:

```bash
uvicorn backend.main:app --reload
```

Backend API documentation:

```text
http://127.0.0.1:8000/docs
```

### 4. Set Up the Frontend

Open another terminal from the repository root:

```bash
npm install
npm run dev
```

Open the local frontend address displayed by Vite, usually:

```text
http://localhost:5173
```

## Important Notes

- The priority scoring system is an experimental, rule-based prototype and is not a validated legal assessment tool.
- Precedent retrieval uses records maintained in the local knowledge base. Sample records must not be treated as verified court judgments.
- OCR output may contain recognition errors and should be checked against the original documents.
- Hearing schedules are recommendations based on registered portal availability, not verified official court calendars.
- Authorized human review is required for important legal and scheduling decisions.

## Academic Project

**Institution:** Presidency University, Bengaluru  
**Project:** Mini Project – PRJ_326 / CSE7102  
**SDG Alignment:** SDG 9 – Industry, Innovation and Infrastructure

**Project Guide:** Ms. Seerat ul Nisa  
Assistant Professor, School of Computer Science and Engineering

## Contributors

- Bhuvan Raghavendra Nayak
- Thrupthi M
- Deepa Poojary

---

**Disclaimer:** This project is developed for academic and demonstration purposes. It does not replace professional legal advice, judicial discretion or official court-management systems.



## Application Screenshots

<table>
  <tr>
    <td><img src="screenshots/Screenshot%202026-12-02%20115653.png" width="400"/></td>
    <td><img src="screenshots/Screenshot%202026-12-02%20115842.png" width="400"/></td>
  </tr>
  <tr>
    <td><img src="screenshots/Screenshot%202026-12-02%20115959.png" width="400"/></td>
    <td><img src="screenshots/Screenshot%202026-12-02%20120250.png" width="400"/></td>
  </tr>
  <tr>
    <td><img src="screenshots/Screenshot%202026-12-02%20120557.png" width="400"/></td>
    <td><img src="screenshots/Screenshot%202026-12-02%20120850.png" width="400"/></td>
  </tr>
  <tr>
    <td><img src="screenshots/Screenshot%202026-12-02%20121004.png" width="400"/></td>
    <td><img src="screenshots/Screenshot%202026-12-02%20121055.png" width="400"/></td>
  </tr>
  <tr>
    <td><img src="screenshots/Screenshot%202026-12-02%20121102.png" width="400"/></td>
    <td><img src="screenshots/Screenshot%202026-12-02%20121123.png" width="400"/></td>
  </tr>
  <tr>
    <td><img src="screenshots/Screenshot%202026-12-02%20121228.png" width="400"/></td>
    <td><img src="screenshots/Screenshot%202026-12-02%20121316.png" width="400"/></td>
  </tr>
  <tr>
    <td colspan="2"><img src="screenshots/Screenshot%202026-12-02%20121334.png" width="400"/></td>
  </tr>
</table>

