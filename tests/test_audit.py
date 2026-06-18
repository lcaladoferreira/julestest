import pytest
from app.filters import validate_de_role, validate_worldwide_eligibility

def test_strict_role_gate():
    # Valid DE Roles
    assert validate_de_role("Senior Data Engineer")[0] is True
    assert validate_de_role("Analytics Engineer")[0] is True
    assert validate_de_role("Cloud Data Engineer")[0] is True
    assert validate_de_role("Lead Data Infrastructure Engineer")[0] is True

    # Invalid Roles (rejections)
    assert validate_de_role("Mid/Senior AI Cinematic Video Editor")[0] is False
    assert validate_de_role("Data Analyst")[0] is False
    assert validate_de_role("Data Scientist")[0] is False
    assert validate_de_role("Machine Learning Engineer")[0] is False
    assert validate_de_role("Software Engineer")[0] is False
    assert validate_de_role("Product Manager")[0] is False

def test_strict_geo_gate():
    # Valid Worldwide
    desc_ok = "This is a Global role. Remote Worldwide. Work from anywhere."
    assert validate_worldwide_eligibility(desc_ok)[0] is True

    # Invalid Geo (rejections)
    assert validate_worldwide_eligibility("US only - must reside in NYC")[0] is False
    assert validate_worldwide_eligibility("Brazil only")[0] is False
    assert validate_worldwide_eligibility("No Sponsorship available for international applicants")[0] is False
    assert validate_worldwide_eligibility("Authorized to work in the US")[0] is False
