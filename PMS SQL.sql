-- Create the database if it doesn't exist
-- Make sure to connect to a different database (e.g., 'postgres') first to run this command
-- CREATE DATABASE PMS;

-- Connect to the PMS database to run the rest of the script

-- Table for employees
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    is_manager BOOLEAN NOT NULL DEFAULT FALSE
);

-- Table for goals
CREATE TABLE goals (
    goal_id SERIAL PRIMARY KEY,
    employee_id INT NOT NULL,
    manager_id INT NOT NULL,
    description TEXT NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'Draft',
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id)
);

-- Table for tasks
CREATE TABLE tasks (
    task_id SERIAL PRIMARY KEY,
    goal_id INT NOT NULL,
    description TEXT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'In Progress',
    FOREIGN KEY (goal_id) REFERENCES goals(goal_id) ON DELETE CASCADE
);

-- Table for feedback
CREATE TABLE feedback (
    feedback_id SERIAL PRIMARY KEY,
    goal_id INT NOT NULL,
    manager_id INT NOT NULL,
    content TEXT NOT NULL,
    feedback_date TIMESTAMP NOT NULL DEFAULT NOW(),
    FOREIGN KEY (goal_id) REFERENCES goals(goal_id) ON DELETE CASCADE,
    FOREIGN KEY (manager_id) REFERENCES employees(employee_id)
);

-- Sample Data (for testing purposes)
INSERT INTO employees (employee_name, is_manager) VALUES
('Alice Johnson', TRUE),
('Bob Williams', FALSE),
('Charlie Brown', FALSE);

INSERT INTO goals (employee_id, manager_id, description, due_date, status) VALUES
(2, 1, 'Complete Q3 sales report', '2025-09-30', 'In Progress'),
(3, 1, 'Develop new client proposal', '2025-10-15', 'Draft'),
(2, 1, 'Attend sales training session', '2025-09-25', 'Completed');

-- Automated Feedback Trigger
-- A trigger function to insert automated feedback when a goal is completed.
CREATE OR REPLACE FUNCTION generate_automated_feedback()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status != 'Completed' AND NEW.status = 'Completed' THEN
        INSERT INTO feedback (goal_id, manager_id, content)
        VALUES (
            NEW.goal_id,
            NEW.manager_id,
            'Automated Feedback: Congratulations! The goal "' || NEW.description || '" has been successfully completed.'
        );
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create the trigger
CREATE TRIGGER goal_completion_trigger
AFTER UPDATE ON goals
FOR EACH ROW
EXECUTE FUNCTION generate_automated_feedback();