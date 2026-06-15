import re

# Geographic Eligibility Terms
INCLUSION_TERMS = [
    r'Remote Worldwide',
    r'Anywhere in the world',
    r'LatAm',
    r'South America',
    r'Visa Sponsorship',
    r'B2B Contractor',
    r'Remote - Americas',
    r'Brazil',
    r'Global'
]

EXCLUSION_TERMS = [
    r'US Citizen',
    r'US Only',
    r'EU Only',
    r'No Sponsorship',
    r'Must reside in the US',
    r'Must reside in the UK',
    r'Authorized to work in the US',
    r'Green Card'
]

# Tech Stack Terms
TECH_STACK_KEYWORDS = {
    'Cloud': [r'AWS', r'GCP', r'Azure', r'Google Cloud', r'Amazon Web Services'],
    'Big Data': [r'Spark', r'Databricks', r'Hadoop', r'Kafka', r'Flink'],
    'Core': [r'Python', r'SQL', r'dbt', r'Airflow', r'Pandas']
}

def is_geographically_eligible(description: str):
    """
    Checks if the job description meets geographic eligibility criteria.
    """
    # Check for silent exclusions first
    for term in EXCLUSION_TERMS:
        if re.search(term, description, re.IGNORECASE):
            return False, None

    # Check for mandatory inclusions
    for term in INCLUSION_TERMS:
        match = re.search(term, description, re.IGNORECASE)
        if match:
            # Return True and the exact phrase found
            start = max(0, match.start() - 20)
            end = min(len(description), match.end() + 20)
            phrase = description[start:end].strip()
            return True, phrase

    return False, None

def get_tech_stack_info(description: str):
    """
    Evaluates the tech stack and returns a comma-separated string of found technologies.
    """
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

def validate_job_role(title: str):
    """
    Strictly target Data Engineer, Data Analyst, and Data Scientist roles.
    """
    target_roles = [r'Data Engineer', r'Data Analyst', r'Data Scientist', r'Analytics Engineer']
    for role in target_roles:
        if re.search(role, title, re.IGNORECASE):
            return True
    return False
