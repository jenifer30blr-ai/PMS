import psycopg2

class Backend:
    def __init__(self, dbname, user, password, host, port):
        self.conn = psycopg2.connect(
            dbname='Performance_Management_sysytem',
            user= 'postgres',
            password= 'Jeni@2002',
            host='localhost',
            port='5432'
        )
        self.cursor = self.conn.cursor()

    def __del__(self):
        self.cursor.close()
        self.conn.close()

    # ------------------ CRUD Functions for Employees ------------------
    def create_employee(self, name, is_manager):
        try:
            self.cursor.execute(
                "INSERT INTO employees (employee_name, is_manager) VALUES (%s, %s) RETURNING employee_id;",
                (name, is_manager)
            )
            self.conn.commit()
            return self.cursor.fetchone()[0]
        except Exception as e:
            print(f"Error creating employee: {e}")
            return None

    def read_employees(self):
        self.cursor.execute("SELECT employee_id, employee_name, is_manager FROM employees;")
        return self.cursor.fetchall()

    def read_employee_by_id(self, employee_id):
        self.cursor.execute(
            "SELECT employee_id, employee_name, is_manager FROM employees WHERE employee_id = %s;",
            (employee_id,)
        )
        return self.cursor.fetchone()

    # ------------------ CRUD Functions for Goals ------------------
    def create_goal(self, employee_id, manager_id, description, due_date, status):
        try:
            self.cursor.execute(
                "INSERT INTO goals (employee_id, manager_id, description, due_date, status) VALUES (%s, %s, %s, %s, %s) RETURNING goal_id;",
                (employee_id, manager_id, description, due_date, status)
            )
            self.conn.commit()
            return self.cursor.fetchone()[0]
        except Exception as e:
            print(f"Error creating goal: {e}")
            return None

    def read_goals(self, employee_id=None, manager_id=None):
        query = "SELECT g.goal_id, g.description, g.due_date, g.status, e.employee_name FROM goals g JOIN employees e ON g.employee_id = e.employee_id"
        params = []
        if employee_id:
            query += " WHERE g.employee_id = %s"
            params.append(employee_id)
        if manager_id:
            query += " WHERE g.manager_id = %s" if not params else " AND g.manager_id = %s"
            params.append(manager_id)
        
        self.cursor.execute(query, tuple(params))
        return self.cursor.fetchall()

    def update_goal_status(self, goal_id, new_status):
        try:
            self.cursor.execute(
                "UPDATE goals SET status = %s WHERE goal_id = %s;",
                (new_status, goal_id)
            )
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error updating goal status: {e}")
            return False

    def delete_goal(self, goal_id):
        try:
            self.cursor.execute("DELETE FROM goals WHERE goal_id = %s;", (goal_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting goal: {e}")
            return False

    # ------------------ CRUD Functions for Tasks ------------------
    def create_task(self, goal_id, description):
        try:
            self.cursor.execute(
                "INSERT INTO tasks (goal_id, description) VALUES (%s, %s) RETURNING task_id;",
                (goal_id, description)
            )
            self.conn.commit()
            return self.cursor.fetchone()[0]
        except Exception as e:
            print(f"Error creating task: {e}")
            return None

    def read_tasks_for_goal(self, goal_id):
        self.cursor.execute(
            "SELECT task_id, description, status FROM tasks WHERE goal_id = %s;",
            (goal_id,)
        )
        return self.cursor.fetchall()

    def update_task_status(self, task_id, new_status):
        try:
            self.cursor.execute(
                "UPDATE tasks SET status = %s WHERE task_id = %s;",
                (new_status, task_id)
            )
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error updating task status: {e}")
            return False

    def delete_task(self, task_id):
        try:
            self.cursor.execute("DELETE FROM tasks WHERE task_id = %s;", (task_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting task: {e}")
            return False

    # ------------------ CRUD Functions for Feedback ------------------
    def create_feedback(self, goal_id, manager_id, content):
        try:
            self.cursor.execute(
                "INSERT INTO feedback (goal_id, manager_id, content) VALUES (%s, %s, %s) RETURNING feedback_id;",
                (goal_id, manager_id, content)
            )
            self.conn.commit()
            return self.cursor.fetchone()[0]
        except Exception as e:
            print(f"Error creating feedback: {e}")
            return None

    def read_feedback_for_goal(self, goal_id):
        self.cursor.execute(
            "SELECT feedback_id, content, feedback_date FROM feedback WHERE goal_id = %s ORDER BY feedback_date DESC;",
            (goal_id,)
        )
        return self.cursor.fetchall()

    # ------------------ Business Insights Functions ------------------
    def get_business_insights(self):
        insights = {}
        try:
            self.cursor.execute("SELECT COUNT(*) FROM goals;")
            insights['total_goals'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT AVG(EXTRACT(DAY FROM due_date - NOW())) FROM goals WHERE status != 'Completed';")
            insights['avg_days_until_due'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT COUNT(*) FROM goals WHERE status = 'Completed';")
            insights['completed_goals'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT COUNT(DISTINCT employee_id) FROM goals;")
            insights['employees_with_goals'] = self.cursor.fetchone()[0]
            
            # Additional insight
            self.cursor.execute("SELECT COUNT(*) FROM feedback;")
            insights['total_feedback_count'] = self.cursor.fetchone()[0]

        except Exception as e:
            print(f"Error getting insights: {e}")
            return None
        return insights

    def get_employee_performance_history(self, employee_id):
        history = {}
        try:
            self.cursor.execute(
                "SELECT goal_id, description, due_date, status FROM goals WHERE employee_id = %s ORDER BY due_date DESC;",
                (employee_id,)
            )
            goals = self.cursor.fetchall()
            history['goals'] = goals

            feedback_list = []
            for goal in goals:
                goal_id = goal[0]
                self.cursor.execute(
                    "SELECT content, feedback_date FROM feedback WHERE goal_id = %s ORDER BY feedback_date DESC;",
                    (goal_id,)
                )
                feedback_for_goal = self.cursor.fetchall()
                feedback_list.append({
                    'goal_id': goal_id,
                    'goal_description': goal[1],
                    'feedback': feedback_for_goal
                })
            history['feedback'] = feedback_list
            
        except Exception as e:
            print(f"Error getting employee history: {e}")
            return None
        return history