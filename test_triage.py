from app.agents.triage import classify_ticket

def test_database_ticket():
    assert classify_ticket("PostgreSQL connection refused")[0] == "Database connectivity"

def test_login_ticket():
    assert classify_ticket("My account is locked and login fails")[0] == "Login/authentication"

def test_application_ticket():
    assert classify_ticket("Website returns HTTP 500")[0] == "Application error"
