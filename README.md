# Clinic & Patient Management System

A full-stack web application and analytics solution designed to streamline daily clinic operations, patient records, appointment scheduling, prescriptions, billing, and healthcare performance monitoring. Built with **Python (Flask)**, **PostgreSQL**, **HTML/CSS/JavaScript**, and **Power BI**.

---

## Key Features
- **Authentication & Role Access (`users`):** Secure user login and role-based workflows for clinic staff, doctors, and administrators.
- **Patient & Doctor Management (`patients`, `doctors`):** Maintain detailed patient profiles, medical histories, doctor specializations, and availability.
- **Appointment Scheduling (`appointments`):** Book, track, and manage patient appointments (`booked`, `completed`, `cancelled`).
- **Clinical Records & Prescriptions (`medical_records`, `prescriptions`):** Record visit notes, diagnoses, and prescribed medicines cleanly.
- **Billing & Revenue Tracking (`billing`):** Manage consultation charges, payment statuses (`paid`, pending, etc.), and daily revenue trends.
- **Interactive Analytics (`Power BI`):** Visualize key metrics such as Total Patients, Total Doctors, Total Appointments, Total Revenue, Appointments by Doctor/Status, Prescriptions by Medicine, and Daily Revenue Trends.

---

## Tech Stack
- **Backend:** Python, Flask
- **Database:** PostgreSQL (`users`, `patients`, `doctors`, `appointments`, `medical_records`, `prescriptions`, `billing`)
- **Frontend:** HTML, CSS, JavaScript
- **Data Visualization & BI:** Microsoft Power BI Desktop (`.pbix`)
- **Diagramming & Modeling:** draw.io (`.drawio`, PNG exports)
- **Version Control:** Git & GitHub

---

## Database Schema (Core Entities)
- `users` — System login credentials and user roles
- `patients` — Patient demographics and contact/medical details
- `doctors` — Doctor profiles, departments, and consultation info
- `appointments` — Appointment scheduling, timings, and status tracking
- `medical_records` — Clinical observations, symptoms, and diagnoses
- `prescriptions` — Medication details linked to consultations/patients
- `billing` — Invoices, amounts, and payment status records

---

## Dashboard Preview
![Dashboard Preview](dashboard_preview.png)

---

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
- **Power BI Dashboard File:** [Download clinic_management_dashboard.pbix](https://github.com/Parveen4888/clinic-management-system/raw/main/clinic_management_dashboard.pbix)
- **Editable Architecture & Diagrams (GitHub):** [Download clinic_management_diagrams.drawio](https://github.com/Parveen4888/clinic-management-system/raw/main/clinic_management_diagrams.drawio)
- **Editable Architecture & Diagrams (Google Drive):** [View / Open in draw.io](https://drive.google.com/file/d/1CiI7U8TvmKmjrq_-KL4UeBoun2QVX7HD/view?usp=sharing)


