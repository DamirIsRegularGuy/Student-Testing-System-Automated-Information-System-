CREATE TABLE teacher_profile (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    teacher_id INTEGER NOT NULL UNIQUE,
    department TEXT,
    position TEXT,
    degree TEXT,
    birth_dt DATE,
    foto_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);