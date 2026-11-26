from datetime import date
import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import psycopg2

load_dotenv()

app = Flask(__name__, template_folder="../templates", static_folder="../static")
app.secret_key = os.getenv("SECRET_KEY", "dev_secret_key")


def get_db_connection():
  return psycopg2.connect(
      host=os.getenv("DB_HOST", "localhost"),
      port=os.getenv("DB_PORT", "5432"),
      dbname=os.getenv("DB_NAME", "clinic_management"),
      user=os.getenv("DB_USER", "postgres"),
      password=os.getenv("DB_PASSWORD"),
  )


@app.route("/")
def home():
  if "user_id" in session:
    return redirect(url_for("dashboard"))
  return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
  error = None
  if request.method == "POST":
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()

    try:
      conn = get_db_connection()
      cur = conn.cursor()
      cur.execute(
          """
                SELECT user_id, username, password, role
                FROM users
                WHERE username = %s
                """,
          (username,),
      )
      user = cur.fetchone()
      cur.close()
      conn.close()

      if user and user[2] == password:
        session["user_id"] = user[0]
        session["username"] = user[1]
        session["role"] = user[3]
        return redirect(url_for("dashboard"))
      else:
        error = "Invalid username or password."
    except Exception as e:
      error = f"Database error: {e}"

  return render_template("login.html", error=error)


@app.route("/dashboard")
def dashboard():
  if "user_id" not in session:
    return redirect(url_for("login"))

  stats = {
      "patients": 0,
      "appointments": 0,
      "medical_records": 0,
      "prescriptions": 0,
      "total_bills": 0,
      "paid_amount": 0.0,
      "pending_amount": 0.0,
  }
  error = None

  try:
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM patients;")
    stats["patients"] = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM appointments;")
    stats["appointments"] = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM medical_records;")
    stats["medical_records"] = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM prescriptions;")
    stats["prescriptions"] = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM billing;")
    stats["total_bills"] = cur.fetchone()[0]

    cur.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM billing
            WHERE LOWER(TRIM(payment_status)) = 'paid';
            """)
    stats["paid_amount"] = float(cur.fetchone()[0])

    cur.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM billing
            WHERE LOWER(TRIM(payment_status)) = 'pending';
            """)
    stats["pending_amount"] = float(cur.fetchone()[0])

    cur.close()
    conn.close()
  except Exception as e:
    error = f"Error loading dashboard summary: {e}"

  return render_template(
      "dashboard.html",
      username=session.get("username"),
      role=session.get("role"),
      stats=stats,
      error=error,
  )

@app.route("/patients", methods=["GET", "POST"])
def patients():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        action = request.form.get("action", "").strip()

        if action in ("add_patient", "create_patient", "add"):
            patient_name = request.form.get("patient_name", "").strip()
            age = request.form.get("age", "").strip()
            gender = request.form.get("gender", "").strip()
            phone = request.form.get("phone", "").strip()
            address = request.form.get("address", "").strip()
            registration_date = request.form.get("registration_date") or str(date.today())

            if not patient_name:
                flash("Patient name is required.", "error")
                return redirect(url_for("patients"))

            age_val = int(age) if age.isdigit() else None

            conn = None
            cur = None
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute(
                    """
                    INSERT INTO patients (patient_name, age, gender, phone, address, registration_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (patient_name, age_val, gender, phone, address, registration_date),
                )
                conn.commit()
                flash("Patient added successfully.", "success")
            except Exception as e:
                if conn:
                    conn.rollback()
                flash(f"Error adding patient: {e}", "error")
            finally:
                if cur:
                    cur.close()
                if conn:
                    conn.close()

            return redirect(url_for("patients"))

        flash(f"Unknown action: '{action}'", "error")
        return redirect(url_for("patients"))

    patients_list = []

    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
            SELECT patient_id, patient_name, age, gender, phone, address, registration_date
            FROM patients
            ORDER BY patient_id ASC;
            """
        )
        patients_list = cur.fetchall()
    except Exception as e:
        if conn:
            conn.rollback()
        flash(f"Error loading patients: {e}", "error")
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

    return render_template(
        "patients.html",
        username=session.get("username"),
        role=session.get("role"),
        patients=patients_list,
        today=str(date.today()),
    )
@app.route("/billing", methods=["GET", "POST"])
def billing():
  if "user_id" not in session:
    return redirect(url_for("login"))

  if request.method == "POST":
    action = request.form.get("action", "").strip()

    if action == "create_bill":
      patient_id = request.form.get("patient_id", "").strip()
      amount = request.form.get("amount", "").strip()
      payment_status = (
          request.form.get("payment_status", "pending").strip().lower()
      )
      if payment_status not in ("pending", "paid"):
        payment_status = "pending"
      bill_date = request.form.get("billing_date") or str(date.today())

      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        INSERT INTO billing (patient_id, amount, payment_status, bill_date)
                        VALUES (%s, %s, %s, %s)
                        """,
            (int(patient_id), float(amount), payment_status, bill_date),
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Bill generated successfully.", "success")
      except Exception as e:
        flash(f"Error generating bill: {e}", "error")

      return redirect(url_for("billing"))

    elif action == "update_status":
      bill_id = request.form.get("bill_id", "").strip()
      new_status = request.form.get("payment_status", "pending").strip().lower()
      if new_status not in ("pending", "paid"):
        new_status = "pending"

      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        UPDATE billing
                        SET payment_status = %s
                        WHERE bill_id = %s
                        """,
            (new_status, int(bill_id)),
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Payment status updated.", "success")
      except Exception as e:
        flash(f"Error updating payment status: {e}", "error")

      return redirect(url_for("billing"))

  
  patients_list = []
  bills = []

  try:
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT patient_id, patient_name FROM patients ORDER BY patient_id ASC;")
    patients_list = cur.fetchall()

    cur.execute("""
            SELECT b.bill_id,
                   b.patient_id,
                   b.amount,
                   b.payment_status,
                   b.bill_date,
                   p.patient_name
            FROM billing b
            LEFT JOIN patients p ON b.patient_id = p.patient_id
            ORDER BY b.bill_id ASC;
            """)
    bills = cur.fetchall()

    cur.close()
    conn.close()
  except Exception as e:
    flash(f"Error loading billing data: {e}", "error")

  return render_template(
      "billing.html",
      username=session.get("username"),
      role=session.get("role"),
      patients_list=patients_list,
      bills=bills,
      today=str(date.today()),
  )

@app.route("/medical-records", methods=["GET", "POST"])
def medical_records():
  if "user_id" not in session:
    return redirect(url_for("login"))

  if request.method == "POST":
    action = request.form.get("action", "").strip()

    if action in ("add_record", "create_record", "add"):
      patient_id = request.form.get("patient_id", "").strip()
      diagnosis = request.form.get("diagnosis", "").strip()
      treatment = (
          request.form.get("treatment") or request.form.get("notes") or ""
      ).strip()
      record_date = request.form.get("record_date") or str(date.today())

      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        INSERT INTO medical_records (patient_id, diagnosis, treatment, record_date)
                        VALUES (%s, %s, %s, %s)
                        """,
            (int(patient_id), diagnosis, treatment, record_date),
        )
        conn.commit()
        cur.close()
        conn.close()
        flash("Medical record saved successfully.", "success")
      except Exception as e:
        flash(f"Error saving medical record: {e}", "error")

      return redirect(url_for("medical_records"))

  patients_list = []
  records_list = []

  try:
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT patient_id, patient_name FROM patients ORDER BY patient_id ASC;"
    )
    patients_list = cur.fetchall()

    cur.execute("""
            SELECT mr.record_id,
                   mr.patient_id,
                   mr.diagnosis,
                   mr.treatment,
                   mr.record_date,
                   p.patient_name
            FROM medical_records mr
            LEFT JOIN patients p ON mr.patient_id = p.patient_id
            ORDER BY mr.record_id ASC;
            """)
    records_list = cur.fetchall()

    cur.close()
    conn.close()
  except Exception as e:
    flash(f"Error loading medical records: {e}", "error")

  return render_template(
      "medical_records.html",
      username=session.get("username"),
      role=session.get("role"),
      patients_list=patients_list,
      records=records_list,
      today=str(date.today()),
  )

@app.route("/prescriptions", methods=["GET", "POST"])
def prescriptions():
  if "user_id" not in session:
    return redirect(url_for("login"))

  if request.method == "POST":
    action = request.form.get("action", "").strip()

    if action in ("add_prescription", "create_prescription", "add"):
      patient_id = request.form.get("patient_id", "").strip()
      doctor_id = request.form.get("doctor_id", "").strip()
      medicine = request.form.get("medicine", "").strip()
      dosage = request.form.get("dosage", "").strip()
      prescription_date = request.form.get("prescriptions_date") or str(
          date.today()
      )

      if not patient_id or not doctor_id or not medicine:
        flash("Patient, doctor, and medicine are required.", "error")
        return redirect(url_for("prescriptions"))

      conn = None
      cur = None
      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        INSERT INTO prescriptions (patient_id, doctor_id, medicine, dosage, prescription_date)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
            (
                int(patient_id),
                int(doctor_id),
                medicine,
                dosage,
                prescription_date,
            ),
        )
        conn.commit()
        flash("Prescription saved successfully.", "success")
      except Exception as e:
        if conn:
          conn.rollback()
        flash(f"Error saving prescription: {e}", "error")
      finally:
        if cur:
          cur.close()
        if conn:
          conn.close()

      return redirect(url_for("prescriptions"))

    flash(f"Unknown action: '{action}'", "error")
    return redirect(url_for("prescriptions"))

  patients_list = []
  doctors_list = []
  prescriptions_list = []

  conn = None
  cur = None
  try:
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT patient_id, patient_name FROM patients ORDER BY patient_id ASC;"
    )
    patients_list = cur.fetchall()

    cur.execute(
        "SELECT doctor_id, doctor_name FROM doctors ORDER BY doctor_id ASC;"
    )
    doctors_list = cur.fetchall()

    cur.execute("""
            SELECT pr.prescription_id,
                   pr.patient_id,
                   pr.doctor_id,
                   pr.medicine,
                   pr.dosage,
                   pr.prescription_date,
                   p.patient_name,
                   d.doctor_name
            FROM prescriptions pr
            LEFT JOIN patients p ON pr.patient_id = p.patient_id
            LEFT JOIN doctors d ON pr.doctor_id = d.doctor_id
            ORDER BY pr.prescription_id ASC;
            """)
    prescriptions_list = cur.fetchall()
  except Exception as e:
    if conn:
      conn.rollback()
    flash(f"Error loading prescriptions: {e}", "error")
  finally:
    if cur:
      cur.close()
    if conn:
      conn.close()

  return render_template(
      "prescriptions.html",
      username=session.get("username"),
      role=session.get("role"),
      patients_list=patients_list,
      doctors_list=doctors_list,
      prescriptions=prescriptions_list,
      today=str(date.today()),
  )

@app.route("/doctors", methods=["GET", "POST"])
def doctors():
  if "user_id" not in session:
    return redirect(url_for("login"))

  if request.method == "POST":
    action = request.form.get("action", "").strip()

    if action in ("add_doctor", "create_doctor", "add"):
      doctor_name = request.form.get("doctor_name", "").strip()
      specialization = request.form.get("specialization", "").strip()
      phone = request.form.get("phone", "").strip()
      email = request.form.get("email", "").strip()

      if not doctor_name or not specialization:
        flash("Doctor name and specialization are required.", "error")
        return redirect(url_for("doctors"))

      conn = None
      cur = None
      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        INSERT INTO doctors (doctor_name, specialization, phone, email)
                        VALUES (%s, %s, %s, %s)
                        """,
            (doctor_name, specialization, phone, email),
        )
        conn.commit()
        flash("Doctor added successfully.", "success")
      except Exception as e:
        if conn:
          conn.rollback()
        flash(f"Error adding doctor: {e}", "error")
      finally:
        if cur:
          cur.close()
        if conn:
          conn.close()

      return redirect(url_for("doctors"))

    flash(f"Unknown action: '{action}'", "error")
    return redirect(url_for("doctors"))

  doctors_list = []

  conn = None
  cur = None
  try:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
            SELECT doctor_id, doctor_name, specialization, phone, email
            FROM doctors
            ORDER BY doctor_id ASC;
            """)
    doctors_list = cur.fetchall()
  except Exception as e:
    if conn:
      conn.rollback()
    flash(f"Error loading doctors: {e}", "error")
  finally:
    if cur:
      cur.close()
    if conn:
      conn.close()

  return render_template(
      "doctors.html",
      username=session.get("username"),
      role=session.get("role"),
      doctors=doctors_list,
  )

@app.route("/users", methods=["GET", "POST"])
def users():
  if "user_id" not in session:
    return redirect(url_for("login"))

  if request.method == "POST":
    action = request.form.get("action", "").strip()

    if action in ("add_user", "create_user", "add"):
      username = request.form.get("username", "").strip()
      password = request.form.get("password", "").strip()
      role = request.form.get("role", "staff").strip().lower()

      if not username or not password or not role:
        flash("Username, password, and role are required.", "error")
        return redirect(url_for("users"))

      conn = None
      cur = None
      try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT user_id FROM users WHERE LOWER(username) = LOWER(%s);",
            (username,),
        )
        if cur.fetchone():
          flash(f"Username '{username}' already exists.", "error")
          return redirect(url_for("users"))

        cur.execute(
            """
                        INSERT INTO users (username, password, role)
                        VALUES (%s, %s, %s)
                        """,
            (username, password, role),
        )
        conn.commit()
        flash("User added successfully.", "success")
      except Exception as e:
        if conn:
          conn.rollback()
        flash(f"Error adding user: {e}", "error")
      finally:
        if cur:
          cur.close()
        if conn:
          conn.close()

      return redirect(url_for("users"))

    elif action == "delete_user":
      target_user_id = request.form.get("user_id", "").strip()

      if target_user_id and int(target_user_id) == session.get("user_id"):
        flash("You cannot delete your own logged-in account.", "error")
        return redirect(url_for("users"))

      conn = None
      cur = None
      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM users WHERE user_id = %s;", (int(target_user_id),)
        )
        conn.commit()
        flash("User deleted successfully.", "success")
      except Exception as e:
        if conn:
          conn.rollback()
        flash(f"Error deleting user: {e}", "error")
      finally:
        if cur:
          cur.close()
        if conn:
          conn.close()

      return redirect(url_for("users"))

    flash(f"Unknown action: '{action}'", "error")
    return redirect(url_for("users"))

  users_list = []

  conn = None
  cur = None
  try:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
            SELECT user_id, username, role
            FROM users
            ORDER BY user_id ASC;
            """)
    users_list = cur.fetchall()
  except Exception as e:
    if conn:
      conn.rollback()
    flash(f"Error loading users: {e}", "error")
  finally:
    if cur:
      cur.close()
    if conn:
      conn.close()

  return render_template(
      "users.html",
      username=session.get("username"),
      role=session.get("role"),
      users=users_list,
  )

@app.route("/appointments", methods=["GET", "POST"])
def appointments():
  if "user_id" not in session:
    return redirect(url_for("login"))

  if request.method == "POST":
    action = request.form.get("action", "").strip()

    if action in ("book", "book_appointment"):
      patient_id = request.form.get("patient_id", "").strip()
      doctor_id = request.form.get("doctor_id", "").strip()
      appointment_date = request.form.get("appointment_date", "").strip()
      appointment_time = request.form.get("appointment_time", "").strip()
      status = request.form.get("status", "booked").strip().lower()

      if not patient_id or not doctor_id or not appointment_date:
        flash("Patient, doctor, and date are required.", "error")
        return redirect(url_for("appointments"))

      conn = None
      cur = None
      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, status)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
            (
                int(patient_id),
                int(doctor_id),
                appointment_date,
                appointment_time,
                status,
            ),
        )
        conn.commit()
        flash("Appointment booked successfully.", "success")
      except Exception as e:
        if conn:
          conn.rollback()
        flash(f"Error booking appointment: {e}", "error")
      finally:
        if cur:
          cur.close()
        if conn:
          conn.close()

      return redirect(url_for("appointments"))

    elif action == "update_status":
      appointment_id = request.form.get("appointment_id", "").strip()
      new_status = request.form.get("status", "booked").strip().lower()

      conn = None
      cur = None
      try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            """
                        UPDATE appointments
                        SET status = %s
                        WHERE appointment_id = %s
                        """,
            (new_status, int(appointment_id)),
        )
        conn.commit()
        flash("Appointment status updated.", "success")
      except Exception as e:
        if conn:
          conn.rollback()
        flash(f"Error updating status: {e}", "error")
      finally:
        if cur:
          cur.close()
        if conn:
          conn.close()

      return redirect(url_for("appointments"))

    flash(f"Unknown action: '{action}'", "error")
    return redirect(url_for("appointments"))

  patients_list = []
  doctors_list = []
  appointments_list = []

  conn = None
  cur = None
  try:
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT patient_id, patient_name FROM patients ORDER BY patient_id ASC;"
    )
    patients_list = cur.fetchall()

    cur.execute(
        "SELECT doctor_id, doctor_name FROM doctors ORDER BY doctor_id ASC;"
    )
    doctors_list = cur.fetchall()

    cur.execute("""
            SELECT a.appointment_id,
                   a.patient_id,
                   a.doctor_id,
                   a.appointment_date,
                   a.appointment_time,
                   a.status,
                   p.patient_name,
                   d.doctor_name
            FROM appointments a
            LEFT JOIN patients p ON a.patient_id = p.patient_id
            LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
            ORDER BY a.appointment_id ASC;
            """)
    appointments_list = cur.fetchall()
  except Exception as e:
    if conn:
      conn.rollback()
    flash(f"Error loading appointments: {e}", "error")
  finally:
    if cur:
      cur.close()
    if conn:
      conn.close()

  return render_template(
      "appointments.html",
      username=session.get("username"),
      role=session.get("role"),
      patients_list=patients_list,
      doctors_list=doctors_list,
      appointments=appointments_list,
      today=str(date.today()),
  )

if __name__ == "__main__":
  app.run(debug=True)