import pytest
from app.filters import is_geographically_eligible, get_tech_stack_info, validate_job_role

def test_is_geographically_eligible():
    # Positive case: Brazil
    desc1 = "We are looking for a Data Engineer. This is a Remote Worldwide role, and we love candidates from Brazil."
    eligible, phrase = is_geographically_eligible(desc1)
    assert eligible is True
    assert "Remote Worldwide" in phrase or "Brazil" in phrase

    # Positive case: LatAm
    desc2 = "Open to LatAm candidates with B2B Contractor agreement."
    eligible, phrase = is_geographically_eligible(desc2)
    assert eligible is True
    assert "LatAm" in phrase

    # Negative case: US Only
    desc3 = "This role is US Only. US Citizen required. No Sponsorship."
    eligible, phrase = is_geographically_eligible(desc3)
    assert eligible is False
    assert phrase is None

def test_get_tech_stack_info():
    desc = "Experience with AWS, Spark, Python, and SQL is required. Knowledge of dbt and Airflow is a plus."
    tech = get_tech_stack_info(desc)
    assert "AWS" in tech
    assert "Spark" in tech
    assert "Python" in tech
    assert "SQL" in tech
    assert "dbt" in tech
    assert "Airflow" in tech

def test_validate_job_role():
    assert validate_job_role("Senior Data Engineer") is True
    assert validate_job_role("Junior Data Analyst") is True
    assert validate_job_role("Lead Data Scientist") is True
    assert validate_job_role("Software Developer") is False
