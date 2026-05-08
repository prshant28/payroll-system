"""
Payroll Management System — Streamlit Web App
OOP Concepts: Encapsulation, Inheritance, Polymorphism
Author: Prashant Maurya | B24BS1274
"""

import streamlit as st
import pandas as pd
import io
from datetime import date

# ─────────────────────────────────────────────
# OOP CLASSES (same as CLI version)
# ─────────────────────────────────────────────
class Employee:
    def __init__(self, emp_id, name, department="General"):
        self.emp_id = emp_id
        self.name = name
        self.department = department
        self.__salary = 0

    def get_salary(self): return self.__salary
    def set_salary(self, amt):
        if amt < 0: raise ValueError("Negative salary")
        self.__salary = amt

    def calculate_salary(self): return 0
    def get_type(self): return "Employee"

    def to_dict(self):
        return {
            "ID": self.emp_id,
            "Name": self.name,
            "Department": self.department,
            "Type": self.get_type(),
            "Salary (₹)": self.calculate_salary()
        }

class FullTimeEmployee(Employee):
    def __init__(self, emp_id, name, monthly_salary, department="General"):
        super().__init__(emp_id, name, department)
        self.monthly_salary = monthly_salary
    def calculate_salary(self): return self.monthly_salary
    def get_type(self): return "Full-Time"

class Intern(Employee):
    def __init__(self, emp_id, name, stipend, department="General"):
        super().__init__(emp_id, name, department)
        self.stipend = stipend
    def calculate_salary(self): return self.stipend
    def get_type(self): return "Intern"

class Contractor(Employee):
    def __init__(self, emp_id, name, hourly_rate, hours_worked, department="General"):
        super().__init__(emp_id, name, department)
        self.hourly_rate = hourly_rate
        self.hours_worked = hours_worked
    def calculate_salary(self): return self.hourly_rate * self.hours_worked
    def get_type(self): return "Contractor"

class Manager(FullTimeEmployee):
    def __init__(self, emp_id, name, monthly_salary, bonus, department="General"):
        super().__init__(emp_id, name, monthly_salary, department)
        self.bonus = bonus
    def calculate_salary(self): return self.monthly_salary + self.bonus
    def get_type(self): return "Manager"

# ─────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────
if "employees" not in st.session_state:
    st.session_state.employees = [
        FullTimeEmployee("E01", "Prashant Maurya", 45000, "Engineering"),
        Intern("I01", "Aman Gupta", 12000, "Design"),
        Contractor("C01", "Neha Singh", 500, 80, "Marketing"),
        Manager("M01", "Ravi Kumar", 80000, 15000, "Engineering"),
    ]

emps = st.session_state.employees

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(page_title="Payroll System", page_icon="🏢", layout="wide")

st.markdown("""
<style>
    .main { background-color: #0f0f0f; }
    .stApp { background: linear-gradient(135deg, #0f0f0f 0%, #1a1a2e 100%); }
    h1, h2, h3 { color: #00d4ff; }
    .metric-card {
        background: linear-gradient(135deg, #1e1e2e, #2a2a3e);
        border: 1px solid #00d4ff33;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.title("🏢 Payroll Management System")
st.caption("OOP Mini Project | B24BS1274 — Prashant Maurya")

# ─────────────────────────────────────────────
# TOP METRICS
# ─────────────────────────────────────────────
total = sum(e.calculate_salary() for e in emps)
col1, col2, col3, col4 = st.columns(4)
col1.metric("👥 Total Employees", len(emps))
col2.metric("💰 Total Payroll", f"₹{total:,.0f}")
col3.metric("📊 Avg Salary", f"₹{(total/len(emps)):,.0f}" if emps else "₹0")
col4.metric("🏷️ Departments", len(set(e.department for e in emps)))

st.divider()

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📋 Payroll Report", "➕ Add Employee", "🗑️ Remove Employee"])

# ── TAB 1: REPORT ──
with tab1:
    if emps:
        df = pd.DataFrame([e.to_dict() for e in emps])
        
        # Filter by department
        depts = ["All"] + sorted(set(e.department for e in emps))
        sel_dept = st.selectbox("Filter by Department", depts)
        if sel_dept != "All":
            df = df[df["Department"] == sel_dept]

        st.dataframe(df, use_container_width=True, hide_index=True)

        # Type-wise chart
        st.subheader("💹 Salary by Employee Type")
        type_df = pd.DataFrame([e.to_dict() for e in emps])
        chart_data = type_df.groupby("Type")["Salary (₹)"].sum().reset_index()
        st.bar_chart(chart_data.set_index("Type"))

        # CSV Export
        csv_buf = io.StringIO()
        pd.DataFrame([e.to_dict() for e in emps]).to_csv(csv_buf, index=False)
        st.download_button(
            "📥 Export CSV",
            data=csv_buf.getvalue(),
            file_name=f"payroll_{date.today()}.csv",
            mime="text/csv"
        )
    else:
        st.info("No employees added yet.")

# ── TAB 2: ADD EMPLOYEE ──
with tab2:
    st.subheader("➕ Add New Employee")

    emp_type = st.selectbox("Employee Type", ["Full-Time", "Intern", "Contractor", "Manager"])
    c1, c2 = st.columns(2)
    emp_id   = c1.text_input("Employee ID")
    name     = c2.text_input("Name")
    dept     = st.text_input("Department", value="General")

    # Dynamic fields
    if emp_type == "Full-Time":
        sal = st.number_input("Monthly Salary (₹)", min_value=0.0, step=1000.0)
    elif emp_type == "Intern":
        stip = st.number_input("Monthly Stipend (₹)", min_value=0.0, step=500.0)
    elif emp_type == "Contractor":
        r1, r2 = st.columns(2)
        rate  = r1.number_input("Hourly Rate (₹)", min_value=0.0, step=50.0)
        hours = r2.number_input("Hours Worked", min_value=0.0, step=1.0)
    elif emp_type == "Manager":
        m1, m2 = st.columns(2)
        sal   = m1.number_input("Monthly Salary (₹)", min_value=0.0, step=1000.0)
        bonus = m2.number_input("Bonus (₹)", min_value=0.0, step=500.0)

    if st.button("✅ Add Employee", type="primary"):
        if not emp_id or not name:
            st.error("ID and Name are required!")
        elif any(e.emp_id == emp_id for e in emps):
            st.error(f"ID '{emp_id}' already exists!")
        else:
            if emp_type == "Full-Time":
                emps.append(FullTimeEmployee(emp_id, name, sal, dept))
            elif emp_type == "Intern":
                emps.append(Intern(emp_id, name, stip, dept))
            elif emp_type == "Contractor":
                emps.append(Contractor(emp_id, name, rate, hours, dept))
            elif emp_type == "Manager":
                emps.append(Manager(emp_id, name, sal, bonus, dept))
            st.success(f"✅ {name} added as {emp_type}!")
            st.rerun()

# ── TAB 3: REMOVE EMPLOYEE ──
with tab3:
    st.subheader("🗑️ Remove Employee")
    if emps:
        options = {f"{e.emp_id} — {e.name} ({e.get_type()})": e.emp_id for e in emps}
        sel = st.selectbox("Select Employee", list(options.keys()))
        if st.button("🗑️ Remove", type="primary"):
            eid = options[sel]
            st.session_state.employees = [e for e in emps if e.emp_id != eid]
            st.success(f"Removed {sel.split('—')[1].strip()}")
            st.rerun()
    else:
        st.info("No employees to remove.")
