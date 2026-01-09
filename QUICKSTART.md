# Payroll Calculator - Quick Start

## Run the Application

### Linux/Mac
```bash
./run_payroll.sh
```

### Windows
```bash
run_payroll.bat
```

The app will open in your browser at `http://localhost:8501`

## Quick Guide

1. **Set Business Hours** (Sidebar)
   - Opening Time: 08:00
   - Closing Time: 18:00

2. **Upload HTML Report**
   - Go to "Calculate Payroll" tab
   - Upload your `report.html` file
   - Or use `sample_report.html` for testing

3. **Set Pay Rates**
   - Go to "Manage Employees" tab
   - Enter hourly rate in IQD for each employee
   - Click "Update"

4. **View Results**
   - Return to "Calculate Payroll" tab
   - Upload report again to see updated salaries

## What Gets Calculated

- **Total Hours**: All time worked (handles multiple punch-ins/outs)
- **Late Time**: Minutes arrived after opening time
- **Overtime**: Minutes stayed after closing time
- **Total Salary**: Hours × Pay Rate (IQD)

## Files

- `payroll_app.py` - Main application
- `requirements.txt` - Python dependencies
- `PAYROLL_README.md` - Full documentation
- `sample_report.html` - Test data

## Need Help?

See `PAYROLL_README.md` for detailed instructions and troubleshooting.
