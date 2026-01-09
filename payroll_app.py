import streamlit as st
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Please set SUPABASE_URL and SUPABASE_KEY in your .env file")
    st.stop()

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Payroll Calculator", layout="wide")

def parse_time(time_str):
    if not time_str or time_str.strip() == "":
        return None
    try:
        return datetime.strptime(time_str.strip(), "%H:%M:%S").time()
    except:
        return None

def parse_html_report(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    table = soup.find('table')

    if not table:
        return []

    rows = table.find_all('tr')[1:]
    attendance_data = []

    for row in rows:
        cols = row.find_all('td')
        if len(cols) < 4:
            continue

        date_str = cols[0].text.strip()
        emp_id = cols[1].text.strip()
        emp_name = cols[2].text.strip()

        punch_times = []
        for i in range(3, min(9, len(cols))):
            time_val = parse_time(cols[i].text)
            if time_val:
                punch_times.append(time_val)

        if punch_times:
            attendance_data.append({
                'date': date_str,
                'emp_id': emp_id,
                'name': emp_name,
                'punch_times': punch_times
            })

    return attendance_data

def calculate_worked_hours(punch_times):
    if not punch_times or len(punch_times) < 2:
        return 0

    total_minutes = 0
    for i in range(0, len(punch_times) - 1, 2):
        if i + 1 < len(punch_times):
            in_time = datetime.combine(datetime.today(), punch_times[i])
            out_time = datetime.combine(datetime.today(), punch_times[i + 1])
            delta = (out_time - in_time).total_seconds() / 60
            total_minutes += delta

    return total_minutes / 60

def calculate_late_minutes(first_punch, opening_time):
    if not first_punch or not opening_time:
        return 0

    opening_dt = datetime.combine(datetime.today(), opening_time)
    first_punch_dt = datetime.combine(datetime.today(), first_punch)

    if first_punch_dt > opening_dt:
        return (first_punch_dt - opening_dt).total_seconds() / 60
    return 0

def calculate_overtime_minutes(last_punch, closing_time):
    if not last_punch or not closing_time:
        return 0

    closing_dt = datetime.combine(datetime.today(), closing_time)
    last_punch_dt = datetime.combine(datetime.today(), last_punch)

    if last_punch_dt > closing_dt:
        return (last_punch_dt - closing_dt).total_seconds() / 60
    return 0

def get_or_create_employee(emp_id, emp_name):
    result = supabase.table('employees').select('*').eq('id', emp_id).maybeSingle().execute()

    if result.data:
        return result.data
    else:
        new_employee = {
            'id': emp_id,
            'name': emp_name,
            'pay_rate': 0
        }
        result = supabase.table('employees').insert(new_employee).execute()
        return result.data[0] if result.data else new_employee

def update_employee_pay_rate(emp_id, pay_rate):
    supabase.table('employees').update({
        'pay_rate': pay_rate,
        'updated_at': datetime.now().isoformat()
    }).eq('id', emp_id).execute()

st.title("Payroll Calculator")

with st.sidebar:
    st.header("Official Hours")
    opening_hour = st.time_input("Opening Time", value=datetime.strptime("08:00", "%H:%M").time())
    closing_hour = st.time_input("Closing Time", value=datetime.strptime("18:00", "%H:%M").time())

    st.divider()
    st.header("About")
    st.info("Upload your attendance HTML report to calculate employee hours and pay.")

tab1, tab2 = st.tabs(["Calculate Payroll", "Manage Employees"])

with tab1:
    st.header("Upload Attendance Report")

    uploaded_file = st.file_uploader("Choose HTML file", type=['html', 'htm'])

    if uploaded_file is not None:
        html_content = uploaded_file.read().decode('utf-8')
        attendance_data = parse_html_report(html_content)

        if not attendance_data:
            st.error("No attendance data found in the uploaded file.")
        else:
            st.success(f"Loaded {len(attendance_data)} attendance records")

            employee_summaries = {}

            for record in attendance_data:
                emp_id = record['emp_id']
                emp_name = record['name']
                punch_times = record['punch_times']

                if emp_id not in employee_summaries:
                    employee_summaries[emp_id] = {
                        'name': emp_name,
                        'total_hours': 0,
                        'late_minutes': 0,
                        'overtime_minutes': 0,
                        'days_worked': 0
                    }

                worked_hours = calculate_worked_hours(punch_times)
                employee_summaries[emp_id]['total_hours'] += worked_hours
                employee_summaries[emp_id]['days_worked'] += 1

                if punch_times:
                    late_mins = calculate_late_minutes(punch_times[0], opening_hour)
                    employee_summaries[emp_id]['late_minutes'] += late_mins

                    overtime_mins = calculate_overtime_minutes(punch_times[-1], closing_hour)
                    employee_summaries[emp_id]['overtime_minutes'] += overtime_mins

            results = []
            for emp_id, summary in employee_summaries.items():
                employee = get_or_create_employee(emp_id, summary['name'])
                pay_rate = float(employee.get('pay_rate', 0))

                total_salary = summary['total_hours'] * pay_rate

                results.append({
                    'Employee ID': emp_id,
                    'Name': summary['name'],
                    'Days Worked': summary['days_worked'],
                    'Total Hours': f"{summary['total_hours']:.2f}",
                    'Late Time (min)': f"{summary['late_minutes']:.0f}",
                    'Overtime (min)': f"{summary['overtime_minutes']:.0f}",
                    'Pay Rate (IQD/hr)': f"{pay_rate:,.0f}",
                    'Total Salary (IQD)': f"{total_salary:,.0f}"
                })

            df = pd.DataFrame(results)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.divider()
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Employees", len(results))
            with col2:
                total_hours = sum([float(r['Total Hours']) for r in results])
                st.metric("Total Hours Worked", f"{total_hours:.1f}")
            with col3:
                total_payroll = sum([float(r['Total Salary (IQD)'].replace(',', '')) for r in results])
                st.metric("Total Payroll (IQD)", f"{total_payroll:,.0f}")

with tab2:
    st.header("Employee Pay Rates")

    employees_result = supabase.table('employees').select('*').order('name').execute()
    employees = employees_result.data

    if not employees:
        st.info("No employees found. Upload an attendance report first to add employees.")
    else:
        st.write(f"Managing {len(employees)} employee(s)")

        for emp in employees:
            with st.expander(f"{emp['name']} (ID: {emp['id']})"):
                col1, col2 = st.columns([3, 1])

                with col1:
                    new_pay_rate = st.number_input(
                        "Pay Rate (IQD per hour)",
                        min_value=0.0,
                        value=float(emp.get('pay_rate', 0)),
                        step=1000.0,
                        key=f"pay_{emp['id']}"
                    )

                with col2:
                    if st.button("Update", key=f"btn_{emp['id']}"):
                        update_employee_pay_rate(emp['id'], new_pay_rate)
                        st.success("Updated!")
                        st.rerun()
