-- Sample reference data for AI-Powered Resume Matcher (non-production example)
-- Replace password_hash or register through /api/auth/register to create verified users.

INSERT INTO users (full_name, email, auth_provider, is_verified, is_active, role, verified_at)
VALUES ('Demo Candidate', 'demo.candidate@gmail.com', 'google', TRUE, TRUE, 'candidate', CURRENT_TIMESTAMP)
ON CONFLICT (email) DO NOTHING;

INSERT INTO skills (user_id, name, normalized_name, category, proficiency, years_used, source)
SELECT id, 'Python', 'python', 'Programming', 'Expert', 4.0, 'manual' FROM users WHERE email = 'demo.candidate@gmail.com'
ON CONFLICT DO NOTHING;

INSERT INTO skills (user_id, name, normalized_name, category, proficiency, years_used, source)
SELECT id, 'FastAPI', 'fastapi', 'Backend', 'Advanced', 2.5, 'manual' FROM users WHERE email = 'demo.candidate@gmail.com'
ON CONFLICT DO NOTHING;

INSERT INTO skills (user_id, name, normalized_name, category, proficiency, years_used, source)
SELECT id, 'PostgreSQL', 'postgresql', 'Database', 'Advanced', 3.0, 'manual' FROM users WHERE email = 'demo.candidate@gmail.com'
ON CONFLICT DO NOTHING;

INSERT INTO skills (user_id, name, normalized_name, category, proficiency, years_used, source)
SELECT id, 'React', 'react', 'Frontend', 'Intermediate', 2.0, 'manual' FROM users WHERE email = 'demo.candidate@gmail.com'
ON CONFLICT DO NOTHING;

INSERT INTO experiences (user_id, job_role, company_name, years_of_experience, start_date, is_current, description)
SELECT id, 'Full Stack Engineer', 'CloudTech Systems', 3.5, '2023-06', TRUE,
       'Built REST APIs with FastAPI, PostgreSQL, Docker, and responsive React dashboards.'
FROM users WHERE email = 'demo.candidate@gmail.com';

INSERT INTO job_descriptions (user_id, title, company_name, description, required_skills_json, preferred_skills_json, min_years_experience)
SELECT id, 'Backend Python Developer', 'FinServe Global',
       'Develop scalable backend microservices using Python, FastAPI, PostgreSQL, Docker, and REST APIs.',
       '["Python", "FastAPI", "PostgreSQL", "Docker", "REST API"]',
       '["Kubernetes", "AWS"]',
       3.0
FROM users WHERE email = 'demo.candidate@gmail.com';
