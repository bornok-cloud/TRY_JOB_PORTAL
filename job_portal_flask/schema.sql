CREATE DATABASE IF NOT EXISTS job_portal_db;
USE job_portal_db;

-- Tables will also be auto-created by Flask SQLAlchemy on first run.
-- Optional admin seed:
INSERT INTO users (first_name, last_name, email, password_hash, role, created_at)
VALUES (
  'System',
  'Admin',
  'admin@careerbridge.com',
  'scrypt:32768:8:1$replace_this_with_generated_hash',
  'admin',
  NOW()
);
