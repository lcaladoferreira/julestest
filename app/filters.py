import re

# --- ROLE VALIDATION ---

STRICT_DE_ROLES = [
    r'Data Engineer',
    r'Analytics Engineer',
    r'Big Data Engineer',
    r'Cloud Data Engineer',
    r'Platform Data Engineer',
    r'Data Infrastructure Engineer',
    r'Staff Data Engineer',
    r'Lead Data Engineer',
    r'Principal Data Engineer',
    r'Senior Data Engineer'
]

BLACKLIST_ROLES = [
    r'AI Video Editor',
    r'Designer',
    r'Developer Advocate',
    r'Product Manager',
    r'Data Analyst',
    r'Data Scientist',
    r'Machine Learning Engineer',
    r'AI Engineer',
    r'Prompt Engineer',
    r'Software Engineer',
    r'Marketing',
    r'Sales',
    r'Customer Success',
    r'Frontend',
    r'Backend',
    r'Full Stack'
]

def validate_de_role(title: str):
    """
    Strict gate for Data Engineer roles.
    Returns (is_valid, reason)
    """
    # 1. Check Blacklist first (immediate rejection)
    for role in BLACKLIST_ROLES:
        if re.search(r'\b' + role + r'\b', title, re.IGNORECASE):
            return False, f"Matched blacklisted role: {role}"

    # 2. Check strict inclusion
    for role in STRICT_DE_ROLES:
        if re.search(role, title, re.IGNORECASE):
            return True, f"Matched valid role: {role}"

    return False, "Does not match Data Engineer role criteria"


# --- WORLDWIDE ELIGIBILITY ---

MANDATORY_WORLDWIDE_TERMS = [
    r'Worldwide',
    r'Global',
    r'Anywhere',
    r'Work from anywhere',
    r'Open to all countries',
    r'International applicants welcome'
]

STRICT_EXCLUSION_TERMS = [
    r'US only',
    r'EU only',
    r'UK only',
    r'Canada only',
    r'Brazil only', # Requirement specifies worldwide, not just Brazil
    r'Visa unavailable',
    r'Must reside in',
    r'Citizens only',
    r'Residents only',
    r'No Sponsorship',
    r'Authorized to work in the US'
]

def validate_worldwide_eligibility(description: str):
    """
    Strict gate for Worldwide eligibility.
    Returns (is_eligible, reason)
    """
    # 1. Check for strict exclusions
    for term in STRICT_EXCLUSION_TERMS:
        if re.search(term, description, re.IGNORECASE):
            return False, f"Matched exclusion term: {term}"

    # 2. Check for mandatory worldwide inclusion
    for term in MANDATORY_WORLDWIDE_TERMS:
        match = re.search(term, description, re.IGNORECASE)
        if match:
            # Extract phrase for proof
            start = max(0, match.start() - 30)
            end = min(len(description), match.end() + 30)
            phrase = description[start:end].strip().replace('\n', ' ')
            return True, f"Found evidence: ...{phrase}..."

    return False, "No explicit worldwide/global eligibility evidence found"

# --- TECH STACK ---

TECH_STACK_KEYWORDS = {
    'Cloud': [r'AWS', r'GCP', r'Azure', r'Google Cloud', r'Amazon Web Services'],
    'Big Data': [r'Spark', r'Databricks', r'Hadoop', r'Kafka', r'Flink'],
    'Core': [r'Python', r'SQL', r'dbt', r'Airflow', r'Snowflake']
}

def get_tech_stack_info(description: str):
    found_tech = []
    for category, keywords in TECH_STACK_KEYWORDS.items():
        for keyword in keywords:
            if re.search(r'\b' + keyword + r'\b', description, re.IGNORECASE):
                found_tech.append(keyword)

    unique_tech = []
    seen = set()
    for tech in found_tech:
        if tech.lower() not in seen:
            unique_tech.append(tech)
            seen.add(tech.lower())

    return ", ".join(unique_tech)
