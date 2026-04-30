-- Interview Jitters Database Schema
-- Optimized for Supabase/PostgreSQL

-- 1. Users Table: Authentication and profile setup
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Questions Table: Knowledge Base categorised by difficulty and topic
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    category TEXT CHECK (category IN ('Python', 'OOP', 'SQL')),
    content TEXT NOT NULL,
    difficulty TEXT CHECK (difficulty IN ('Easy', 'Medium', 'Hard')),
    ideal_response TEXT, -- Technical keywords for the NLP engine
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 3. Sessions Table: Tracking individual interview attempts
CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    persona TEXT CHECK (persona IN ('Strict', 'Friendly')),
    status TEXT DEFAULT 'active' -- 'active', 'completed'
);

-- 4. Feedback_Logs Table: Granular data for the Machine Learning learning logic
CREATE TABLE IF NOT EXISTS feedback_logs (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
    question_id INTEGER REFERENCES questions(id),
    user_answer TEXT,
    ai_rating INTEGER CHECK (ai_rating BETWEEN 1 AND 10),
    was_successful BOOLEAN,
    detected_weakness BOOLEAN DEFAULT FALSE, -- Flag for ML adaptive logic
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ADAPTIVE LEARNING FUNCTION (RPC for Supabase)
-- This function identifies the category with the lowest average score for a user
CREATE OR REPLACE FUNCTION get_weak_category(p_user_id UUID)
RETURNS TABLE (category TEXT, avg_score NUMERIC) AS $$
BEGIN
    RETURN QUERY
    SELECT q.category, AVG(fl.ai_rating)::NUMERIC as avg_score
    FROM feedback_logs fl
    JOIN sessions s ON fl.session_id = s.id
    JOIN questions q ON fl.question_id = q.id
    WHERE s.user_id = p_user_id
    GROUP BY q.category
    ORDER BY avg_score ASC
    LIMIT 1;
END;
$$ LANGUAGE plpgsql;

-- SEED DATA: Broad Industry Question Bank
INSERT INTO questions (category, content, difficulty, ideal_response) VALUES
('General', 'How are you today? Tell me a bit about your professional background.', 'Easy', 'rapport, background, conversational'),
('Frontend', 'In a production React app, how do you handle state management for complex data?', 'Hard', 'Redux, Context API, Zustand, performance, re-rendering'),
('Backend', 'Explain the difference between horizontal and vertical scaling for a SQL database.', 'Medium', 'sharding, replica, CPU, RAM, distributed'),
('Data Engineer', 'What are the pros and cons of using a Star Schema vs a Snowflake Schema in data warehousing?', 'Hard', 'normalization, join performance, redundancy, BI tools'),
('DevOps', 'How would you implement a CI/CD pipeline for a containerized Microservices architecture?', 'Hard', 'Docker, Kubernetes, Jenkins, GitHub Actions, staging'),
('Cybersecurity', 'What is the principal of Least Privilege, and how do you enforce it in a cloud environment?', 'Medium', 'IAM, roles, policies, security, access control'),
('Product Manager', 'Talk me through how you prioritize a feature backlog when stakeholders have conflicting interests.', 'Medium', 'MoSCoW, RICE, value vs effort, roadmap');


