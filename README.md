# Cloud-Based Clinic & Patient Management System

A full-stack **Cloud-Based Clinic & Patient Management System** built with **Python (Flask)** and **PostgreSQL**, paired with an interactive **Power BI** analytics dashboard to streamline clinic operations, patient records, appointments, prescriptions, and billing.

## Key Features
- **Patient & Doctor Management:** Manage patient registrations, doctor profiles, and appointment scheduling (`booked`, `cancelled`, `completed`).
- **EMR & Prescriptions:** Maintain medical records and prescription details efficiently.
- **Billing & Revenue Tracking:** Track billing transactions, payment status, and daily/total revenue.
- **Interactive Analytics Dashboard (Power BI):** Monitor key metrics (`Total Patients`, `Total Doctors`, `Total Appointments`, `Total Revenue`), appointments by doctor/status, prescriptions by medicine, and daily revenue trends.

## Tech Stack & Tools
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **Backend:** Python, Flask
- **Database:** PostgreSQL
- **BI & Visualization:** Power BI Desktop
- **Development & Design Tools:** VS Code, Git, GitHub, Draw.io

## Database Schema Overview
Core tables supporting the application and analytics model:
- `users`
- `patients`
- `doctors`
- `appointments`
- `medical_records`
- `prescriptions`
- `billing`

## Power BI Dashboard
The Power BI report (`clinic_management_dashboard.pbix`) provides:
- **KPI Cards:** `Total Patients`, `Total Doctors`, `Total Appointments`, `Total Revenue`
- **Visuals:** `Appointments by Doctor`, `Appointments by Status`, `Revenue by Payment Status`, `Prescriptions by Medicine`, `Daily Revenue Trend`
- **Interactive Filtering:** Status tile slicer (`booked`, `cancelled`, `completed`) with cross-filtering across visuals.

## Dashboard Preview

![Dashboard Preview](dashboard_preview.png)

## System Design & Diagrams

### System Architecture
![System Architecture](system_architecture.png)

### Database ER Diagram
![ER Diagram](er_diagram.png)

### Clinic Workflow Flowchart
![Workflow Flowchart](workflow_flowchart.png)

---

## Project Resources & Downloads
- **GitHub Repository:** [Clinic & Patient Management System](https://github.com/Parveen4888/clinic-management-system)
- **Editable Architecture & Diagrams:** [View / Download clinic_management_diagrams.drawio](https://drive.google.com/file/d/1CiI7U8TvmKmjrq_-KL4UeBoun2QVX7HD/view?usp=sharing)
- **Power BI Dashboard File:** [Download clinic_management_dashboard.pbix](clinic_management_dashboard.pbix)


