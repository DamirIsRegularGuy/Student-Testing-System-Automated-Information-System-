CREATE TABLE student_profile (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES auth_user(id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL,
    group_id INTEGER NOT NULL,
    birth_dt TIMESTAMP NOT NULL,
    update_dt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    foto_url VARCHAR(255),
    year INTEGER NOT NULL,
    status VARCHAR(50) NOT NULL CHECK (status IN ('active', 'inactive', 'graduated')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);