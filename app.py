import gradio as gr
import json
import os

DB_FILE = "Employee_List.txt"

def load_employees():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as file:
                return json.load(file)
        except json.JSONDecodeError:
            return []
    return []

def save_employees(employees):
    with open(DB_FILE, "w") as file:
        json.dump(employees, file, indent=4)

# LOG 1: Register Employee
def register_employee(name, id_num, dept, desig, working_days, present_days, sick, casual, personal, salary):
    if not name.strip() or not dept.strip() or not desig.strip():
        return "Error: Employee Name, Department, and Designation cannot be empty."

    employees = load_employees()
    new_emp = {
        "Employee_Name": name,
        "Employee_Id": int(id_num),
        "Departement": dept,
        "Designation": desig,
        "Working_Days": int(working_days),
        "Present_Days": int(present_days),
        "sick_Leave": int(sick),
        "Casual_Leave": int(casual),
        "Personal_Leave": int(personal),
        "Salary": int(salary)
    }
    employees.append(new_emp)
    save_employees(employees)
    return f"Successfully registered employee: {name} (ID: {id_num})!"

# LOG 2: Attendance and Salary Details
def view_attendance():
    employees = load_employees()
    if not employees:
        return "No employee records found. Please register an employee first."

    result = []
    for emp in employees:
        name = emp.get("Employee_Name", "Unknown")
        id_num = emp.get("Employee_Id", "N/A")
        working_days = emp.get("Working_Days", 0)
        sick = emp.get("sick_Leave", 0)
        casual = emp.get("Casual_Leave", 0)
        personal = emp.get("Personal_Leave", 0)
        salary = emp.get("Salary", 0)

        total_absent = sick + casual + personal
        total_present = working_days - total_absent

        emp_details = f"Employee: {name} (ID: {id_num})\n"
        if working_days > 0:
            attendance_percentage = (total_present / working_days) * 100
            emp_details += f"  - Total Present Days: {total_present} / {working_days}\n"
            emp_details += f"  - Attendance Percentage: {attendance_percentage:.2f}%\n"

            if attendance_percentage >= 90.00:
                take_home = salary - 2000
            elif attendance_percentage >= 80.00:
                take_home = salary - 1000
            else:
                take_home = salary - 4000

            emp_details += f"  - Estimated Take Home Salary: ₹{take_home}\n"
        else:
            emp_details += "  - Error: Working Days must be greater than 0 to evaluate.\n"
        result.append(emp_details)

    return "\n=========================================\n".join(result)

# LOG 3: Finance and Account Payable
def process_finance(selected_employee_name, account_number):
    employees = load_employees()
    if not employees:
        return "No employee records found."

    if not account_number.strip():
        return "Error: Please enter an Account Number."

    for emp in employees:
        if emp.get("Employee_Name") == selected_employee_name:
            name = emp.get("Employee_Name")
            salary = emp.get("Salary", 0)
            working_days = emp.get("Working_Days", 0)
            sick = emp.get("sick_Leave", 0)
            casual = emp.get("Casual_Leave", 0)
            personal = emp.get("Personal_Leave", 0)

            total_absent = sick + casual + personal
            total_present = working_days - total_absent

            if working_days > 0:
                attendance_percentage = (total_present / working_days) * 100
                if attendance_percentage >= 90.00:
                    take_home = salary - 2000
                elif attendance_percentage >= 80.00:
                    take_home = salary - 1000
                else:
                    take_home = salary - 4000
            else:
                take_home = salary

            gst = 5 if take_home <= 20000 else 8
            tax_deduction = (take_home * gst) / 100
            total_salary = take_home - tax_deduction

            return (f"Financial Statement for {name}:\n"
                    f"--------------------------------------\n"
                    f"Account Number: {account_number}\n"
                    f"Take Home Salary: ₹{take_home:.2f}\n"
                    f"GST Applied ({gst}%): ₹{tax_deduction:.2f}\n"
                    f"Final Deposited Salary: ₹{total_salary:.2f}")

    return "Employee not found."

def get_employee_names():
    return [emp.get("Employee_Name", "Unknown") for emp in load_employees()]

# Build Gradio Interface
with gr.Blocks(title="HR Management Portal") as demo:
    gr.Markdown("# Gradio HR Management System")

    with gr.Tab("Log 1: Register Employee"):
        gr.Markdown("### Add Employee Details")
        with gr.Row():
            name_input = gr.Textbox(label="Employee Name")
            id_input = gr.Number(label="Employee ID Number", precision=0, value=1)
        with gr.Row():
            dept_input = gr.Textbox(label="Department")
            desig_input = gr.Textbox(label="Designation")
        with gr.Row():
            working_days_input = gr.Number(label="Total Working Days", value=25, precision=0)
            present_days_input = gr.Number(label="Present Days", value=20, precision=0)
        with gr.Row():
            sick_input = gr.Number(label="Sick Leaves", value=0, precision=0)
            casual_input = gr.Number(label="Casual Leaves", value=0, precision=0)
            personal_input = gr.Number(label="Personal Leaves", value=0, precision=0)
        salary_input = gr.Number(label="Base Salary (INR)", value=25000, precision=0)

        register_btn = gr.Button("Register Employee")
        register_output = gr.Textbox(label="Status Output")

        register_btn.click(
            register_employee,
            inputs=[name_input, id_input, dept_input, desig_input, working_days_input, present_days_input, sick_input, casual_input, personal_input, salary_input],
            outputs=register_output
        )

    with gr.Tab("Log 2: Attendance & Salary Details"):
        gr.Markdown("### Attendance Reports")
        view_btn = gr.Button("Check Attendance and Estimated Take Home")
        attendance_output = gr.Textbox(label="Attendance Records", lines=15)
        view_btn.click(view_attendance, inputs=[], outputs=attendance_output)

    with gr.Tab("Log 3: Finance & Account Payable"):
        gr.Markdown("### Process Finance")
        refresh_btn = gr.Button("Refresh Employee List")
        emp_dropdown = gr.Dropdown(choices=get_employee_names(), label="Select Employee")

        refresh_btn.click(lambda: gr.update(choices=get_employee_names()), outputs=emp_dropdown)

        account_input = gr.Textbox(label="Enter Account Number")
        finance_btn = gr.Button("Process Pay")
        finance_output = gr.Textbox(label="Processed Statement Output", lines=6)

        finance_btn.click(process_finance, inputs=[emp_dropdown, account_input], outputs=finance_output)


if __name__ == "__main__":
    # Login is required: the app holds salary and account details.
    user = os.environ.get("APP_USERNAME")
    password = os.environ.get("APP_PASSWORD")
    if not user or not password:
        raise SystemExit("Set APP_USERNAME and APP_PASSWORD before starting the app.")
    demo.launch(auth=(user, password))
