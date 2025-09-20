import streamlit as st
from Backend_pms import Backend
from datetime import date

# Database connection details (update with your credentials)
DB_NAME = "Performance_Management_System"
DB_USER = "postgres"
DB_PASS = "Jeni@2002"
DB_HOST = "localhost"
DB_PORT = "5432"

# Instantiate the backend class
try:
    db = Backend(DB_NAME, DB_USER, DB_PASS, DB_HOST, DB_PORT)
except Exception as e:
    st.error(f"Failed to connect to the database. Please check your credentials and ensure the database is running. Error: {e}")
    st.stop()

# --- Page Title and Login/User Selection ---
st.title("Performance Management System (PMS) 📊")
st.sidebar.header("User Access")
employees = db.read_employees()
employee_dict = {emp[1]: emp[0] for emp in employees}
employee_names = [emp[1] for emp in employees]
selected_employee_name = st.sidebar.selectbox("Select Your User", employee_names)

if selected_employee_name:
    selected_employee_id = employee_dict[selected_employee_name]
    is_manager = db.read_employee_by_id(selected_employee_id)[2]
    st.sidebar.markdown(f"**Logged in as:** {selected_employee_name}")
    st.sidebar.markdown(f"**Role:** {'Manager' if is_manager else 'Employee'}")

# --- Tabbed Interface for Functionality ---
tabs = ["Goals & Tasks", "Progress Tracking", "Feedback", "Reporting", "Business Insights"]
selected_tab = st.sidebar.radio("Navigation", tabs)

# --------------------------------------------------------------------------------------------------
#                                 1. GOALS & TASKS
# --------------------------------------------------------------------------------------------------
if selected_tab == "Goals & Tasks":
    st.header("Goal & Task Setting")
    if is_manager:
        st.subheader("Set a New Goal for an Employee")
        with st.form("new_goal_form"):
            target_employee_name = st.selectbox("Select Employee", [e[1] for e in employees if not e[2]])
            target_employee_id = employee_dict[target_employee_name]
            goal_description = st.text_area("Goal Description", "")
            goal_due_date = st.date_input("Due Date", date.today())
            submit_goal = st.form_submit_button("Set Goal")
            if submit_goal:
                if goal_description:
                    db.create_goal(target_employee_id, selected_employee_id, goal_description, goal_due_date, 'Draft')
                    st.success("Goal successfully created!")
                else:
                    st.error("Please provide a goal description.")
    
    st.subheader("Log a New Task for a Goal")
    my_goals = db.read_goals(employee_id=selected_employee_id)
    my_goals_dict = {f"Goal ID {g[0]}: {g[1]}": g[0] for g in my_goals}
    
    with st.form("new_task_form"):
        selected_goal_str = st.selectbox("Select a Goal to add a task to:", list(my_goals_dict.keys()))
        task_description = st.text_area("Task Description", "")
        submit_task = st.form_submit_button("Log Task")
        if submit_task:
            if task_description and selected_goal_str:
                goal_id_to_add_task = my_goals_dict[selected_goal_str]
                db.create_task(goal_id_to_add_task, task_description)
                st.success("Task successfully logged for manager approval.")
            else:
                st.error("Please provide a task description and select a goal.")

# --------------------------------------------------------------------------------------------------
#                                 2. PROGRESS TRACKING
# --------------------------------------------------------------------------------------------------
if selected_tab == "Progress Tracking":
    st.header("Goal & Task Progress Tracking")
    
    # Display goals for the logged-in user
    if is_manager:
        all_goals = db.read_goals(manager_id=selected_employee_id)
        st.subheader("Your Team's Goals")
    else:
        all_goals = db.read_goals(employee_id=selected_employee_id)
        st.subheader("Your Goals")
        
    if all_goals:
        for goal in all_goals:
            goal_id, description, due_date, status, employee_name = goal
            st.markdown(f"### Goal for {employee_name}")
            st.info(f"**Goal:** {description}")
            st.write(f"**Due Date:** {due_date.strftime('%Y-%m-%d')}")
            st.write(f"**Status:** {status}")
            
            # Only managers can update goal status
            if is_manager:
                new_status = st.selectbox(
                    "Update Goal Status:",
                    ['Draft', 'In Progress', 'Completed', 'Cancelled'],
                    index=['Draft', 'In Progress', 'Completed', 'Cancelled'].index(status),
                    key=f"status_{goal_id}"
                )
                if st.button("Update Status", key=f"update_btn_{goal_id}"):
                    if db.update_goal_status(goal_id, new_status):
                        st.success("Goal status updated successfully!")
                        st.experimental_rerun()
                    else:
                        st.error("Failed to update goal status.")

            # Display tasks for each goal
            st.write("---")
            st.markdown("#### Tasks for this Goal:")
            tasks = db.read_tasks_for_goal(goal_id)
            if tasks:
                for task in tasks:
                    task_id, task_desc, task_status = task
                    st.write(f"- {task_desc} (Status: {task_status})")
            else:
                st.write("No tasks logged yet for this goal.")
            
            st.write("---")
    else:
        st.write("No goals found.")

# --------------------------------------------------------------------------------------------------
#                                 3. FEEDBACK
# --------------------------------------------------------------------------------------------------
if selected_tab == "Feedback":
    st.header("Provide Feedback")
    if is_manager:
        st.subheader("Give Written Feedback")
        team_goals = db.read_goals(manager_id=selected_employee_id)
        if team_goals:
            goal_list_for_feedback = [f"Goal ID {g[0]}: {g[1]} for {g[4]}" for g in team_goals]
            selected_goal_str_fb = st.selectbox("Select a goal to provide feedback on:", goal_list_for_feedback)
            
            goal_id_to_give_fb = int(selected_goal_str_fb.split(":")[0].replace("Goal ID ", "").strip())
            
            feedback_content = st.text_area("Your Feedback", "")
            if st.button("Submit Feedback"):
                if feedback_content:
                    if db.create_feedback(goal_id_to_give_fb, selected_employee_id, feedback_content):
                        st.success("Feedback submitted successfully!")
                    else:
                        st.error("Failed to submit feedback.")
                else:
                    st.error("Feedback cannot be empty.")
        else:
            st.write("You have no goals assigned to your team to provide feedback on.")
    else:
        st.info("Only managers can provide feedback.")

# --------------------------------------------------------------------------------------------------
#                                 4. REPORTING
# --------------------------------------------------------------------------------------------------
if selected_tab == "Reporting":
    st.header("Performance History")
    
    employee_to_report_id = selected_employee_id
    if is_manager:
        employee_list = [e for e in employees if not e[2]]
        employee_report_name = st.selectbox("Select an employee for performance history:", [e[1] for e in employee_list])
        employee_to_report_id = employee_dict[employee_report_name]
    else:
        st.subheader(f"History for {selected_employee_name}")
    
    if employee_to_report_id:
        history = db.get_employee_performance_history(employee_to_report_id)
        if history and history['goals']:
            st.markdown("### Goal History")
            for goal in history['goals']:
                st.info(f"**Goal:** {goal[1]}")
                st.write(f"**Due Date:** {goal[2].strftime('%Y-%m-%d')}")
                st.write(f"**Status:** {goal[3]}")
                
                st.markdown("#### Feedback Received:")
                goal_feedback = [f for f in history['feedback'] if f['goal_id'] == goal[0]]
                if goal_feedback and goal_feedback[0]['feedback']:
                    for fb in goal_feedback[0]['feedback']:
                        st.write(f"- _{fb[0]}_ (on {fb[1].strftime('%Y-%m-%d')})")
                else:
                    st.write("No feedback for this goal.")
                st.write("---")
        else:
            st.write("No performance history found for this employee.")

# --------------------------------------------------------------------------------------------------
#                                 5. BUSINESS INSIGHTS
# --------------------------------------------------------------------------------------------------
if selected_tab == "Business Insights":
    st.header("Business Insights")
    st.write("Quick insights and analytics based on the system data.")
    
    insights = db.get_business_insights()
    if insights:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Total Goals", value=insights.get('total_goals', 0))
        with col2:
            st.metric(label="Completed Goals", value=insights.get('completed_goals', 0))
        with col3:
            st.metric(label="Employees with Goals", value=insights.get('employees_with_goals', 0))
        
        col4, col5 = st.columns(2)
        with col4:
            st.metric(
                label="Average Days to Due Date",
                value=f"{insights.get('avg_days_until_due', 0):.2f}" if insights.get('avg_days_until_due') is not None else "N/A"
            )
        with col5:
            st.metric(label="Total Feedback Count", value=insights.get('total_feedback_count', 0))