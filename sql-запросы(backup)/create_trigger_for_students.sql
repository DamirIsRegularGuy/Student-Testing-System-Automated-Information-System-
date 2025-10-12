CREATE OR REPLACE FUNCTION update_student_profile_update_dt()
RETURNS TRIGGER AS $$
BEGIN
    NEW.update_dt = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER student_profile_update_dt_trigger
BEFORE UPDATE ON student_profile
FOR EACH ROW
EXECUTE FUNCTION update_student_profile_update_dt();