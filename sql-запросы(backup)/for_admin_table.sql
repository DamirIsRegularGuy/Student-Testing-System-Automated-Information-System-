CREATE TYPE admin_level_type AS ENUM ('superadmin', 'admin', 'moderator');

CREATE TABLE admin_profile (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES auth_user(id) ON DELETE CASCADE,
    admin_level admin_level_type NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    permissions JSONB,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Триггер для автоматического обновления updated_at
CREATE OR REPLACE FUNCTION update_admin_profile_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER admin_profile_updated_at_trigger
BEFORE UPDATE ON admin_profile
FOR EACH ROW
EXECUTE FUNCTION update_admin_profile_updated_at();