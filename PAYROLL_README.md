# Payroll Calculator - User Guide

A Python Streamlit application for calculating employee hours and pay from biometric attendance device HTML reports.

## Features

- Upload HTML attendance reports from your biometric device
- Automatic parsing of employee ID, name, and punch times
- Calculate total worked hours, late time, and overtime
- Manage employee pay rates with Supabase database persistence
- Define official opening/closing hours
- View detailed payroll summaries

## Setup Instructions

### 1. Install Python Dependencies

**Option A: Using Virtual Environment (Recommended)**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Option B: System-wide Installation**
```bash
pip install -r requirements.txt
```

Note: If you get an "externally-managed-environment" error, use Option A (virtual environment).

### 2. Database Setup

The employee database is already configured and ready to use. Employee data (pay rates) will be automatically stored in Supabase.

### 3. Run the Application

**Quick Start (Recommended)**

On Linux/Mac:
```bash
./run_payroll.sh
```

On Windows:
```bash
run_payroll.bat
```

These scripts will automatically create a virtual environment, install dependencies, and start the application.

**Manual Start**

If you used a virtual environment, activate it first:
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Then run the application:
```bash
streamlit run payroll_app.py
```

The application will open in your browser at `http://localhost:8501`

## How to Use

### Step 1: Configure Official Hours

In the sidebar, set your business hours:
- **Opening Time**: When employees should start work (default: 08:00)
- **Closing Time**: When employees should finish work (default: 18:00)

### Step 2: Upload Attendance Report

1. Go to the "Calculate Payroll" tab
2. Click "Browse files" and select your `report.html` file
3. The app will automatically parse the attendance data

**Note:** A sample file `sample_report.html` is included for testing the application.

### Step 3: View Results

The app displays a table with:
- **Employee ID**: ID from the biometric system
- **Name**: Employee name
- **Days Worked**: Number of days in the report
- **Total Hours**: Sum of all worked hours
- **Late Time**: Total minutes arrived after opening time
- **Overtime**: Total minutes stayed after closing time
- **Pay Rate**: Hourly rate in IQD
- **Total Salary**: Calculated pay in IQD

Summary metrics show:
- Total number of employees
- Total hours worked by all employees
- Total payroll amount

### Step 4: Manage Pay Rates

1. Go to the "Manage Employees" tab
2. Expand any employee's section
3. Enter their hourly pay rate in IQD
4. Click "Update" to save

Pay rates are automatically saved to the database and will be used in future calculations.

## Understanding the Calculations

### Total Hours
Calculated from all IN/OUT punch pairs for each day. If an employee has multiple entries per day (e.g., lunch break), all work periods are summed.

### Late Time
Calculated when the first punch-in of the day is after the official opening time.
Example: If opening is 08:00 and employee arrives at 08:15, late time = 15 minutes.

### Overtime
Calculated when the last punch-out of the day is after the official closing time.
Example: If closing is 18:00 and employee leaves at 18:30, overtime = 30 minutes.

### Total Salary
Calculated as: `Total Hours × Pay Rate`

## HTML Report Format

The app expects HTML files with this structure:
- Table with columns: Date, ID Number, Name, IN, OUT, IN, OUT, IN, OUT...
- Multiple IN/OUT pairs per day are supported
- Times should be in HH:MM:SS format

## Tips

- Set pay rates for all employees before generating reports
- Re-upload the same report after updating pay rates to recalculate salaries
- Late time and overtime are informational only - no automatic deductions or bonuses are applied
- You can customize the calculations by editing `payroll_app.py`

## Troubleshooting

**Error: "No attendance data found"**
- Check that your HTML file has the correct table structure
- Ensure the file is actually an HTML file from your biometric device

**Pay rate shows as 0**
- Go to "Manage Employees" tab and set the pay rate for each employee

**Late/Overtime calculations seem wrong**
- Verify the official hours in the sidebar match your business hours
- Check that the times in your HTML report are formatted correctly
