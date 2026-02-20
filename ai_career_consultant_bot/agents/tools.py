"""
Career consultant tools
Implements job market search, salary calculation, and skills gap analysis
"""

import json
import logging
from datetime import datetime
from langchain_core.tools import tool

logger = logging.getLogger(__name__)


# TOOL 1: JOB MARKET DATA

@tool
def search_job_market_data(query: str, location: str = "United States") -> str:
    """
    Search for job market data and trends for specific roles or industries.

    Args:
        query: The job title or industry to search for
        location: Geographic location for the search

    Returns:
        Job market insights including demand, growth projections, and key skills
    """
    logger.info(f"[tool] search_job_market_data: {query} / {location}")
    job_data = {
        "data scientist": {"demand": "Very High", "growth_rate": "36% (2021-2031)",
                           "median_salary": "$100,910",
                           "top_skills": ["Python", "ML", "SQL", "Statistics"],
                           "industries": ["Tech", "Finance", "Healthcare"]},
        "software engineer": {"demand": "High", "growth_rate": "25% (2021-2031)",
                               "median_salary": "$109,020",
                               "top_skills": ["JavaScript", "Python", "Java", "Cloud"],
                               "industries": ["Tech", "Finance", "Gaming"]},
        "ai engineer": {"demand": "Very High", "growth_rate": "40%+ (2021-2031)",
                        "median_salary": "$125,000+",
                        "top_skills": ["Deep Learning", "PyTorch", "MLOps", "NLP"],
                        "industries": ["Tech", "Autonomous Vehicles", "Healthcare AI"]},
        "ml engineer": {"demand": "Very High", "growth_rate": "35% (2021-2031)",
                        "median_salary": "$115,000",
                        "top_skills": ["Python", "MLOps", "Docker", "Kubernetes"],
                        "industries": ["Tech", "Finance", "Healthcare"]},
        "product manager": {"demand": "High", "growth_rate": "10% (2021-2031)",
                             "median_salary": "$120,000",
                             "top_skills": ["Strategy", "SQL", "Communication", "Agile"],
                             "industries": ["Tech", "SaaS", "E-commerce"]},
    }
    q = query.lower()
    for title, data in job_data.items():
        if title in q or q in title:
            return json.dumps({"job_title": title.title(), "location": location,
                               "data": data, "timestamp": datetime.now().isoformat()}, indent=2)
    return json.dumps({"job_title": query, "location": location,
                       "data": {"demand": "Moderate", "note": "Refine query for specific data"},
                       "timestamp": datetime.now().isoformat()}, indent=2)


# TOOL 2: SALARY CALCULATOR

@tool
def calculate_salary_range(job_title: str, years_experience: int,
                            location: str = "United States") -> str:
    """
    Calculate expected salary range based on job title, experience, and location.

    Args:
        job_title: The job position title
        years_experience: Years of relevant work experience
        location: Geographic location

    Returns:
        Salary range analysis with percentiles
    """
    logger.info(f"[tool] calculate_salary_range: {job_title} / {years_experience}yrs / {location}")
    bases = {"data scientist": 95000, "software engineer": 100000,
             "ai engineer": 115000, "ml engineer": 112000,
             "product manager": 110000, "default": 80000}
    loc_mult = {"san francisco": 1.35, "new york": 1.25, "seattle": 1.20,
                "austin": 1.05, "remote": 1.10, "united states": 1.0}.get(location.lower(), 1.0)
    base = next((v for k, v in bases.items() if k in job_title.lower()), bases["default"])
    adj = base * (1 + years_experience * 0.08) * loc_mult
    return json.dumps({
        "job_title": job_title, "years_experience": years_experience, "location": location,
        "salary_analysis": {
            "25th_percentile": f"${int(adj*0.85):,}",
            "median_50th":     f"${int(adj):,}",
            "75th_percentile": f"${int(adj*1.20):,}",
            "typical_range":   f"${int(adj*0.85):,} – ${int(adj*1.20):,}"
        },
        "experience_level": (
            "Entry Level" if years_experience <= 2 else
            "Mid Level"   if years_experience <= 5 else
            "Senior Level" if years_experience <= 10 else "Staff/Principal"
        ),
        "timestamp": datetime.now().isoformat()
    }, indent=2)


# TOOL 3: SKILLS GAP ANALYZER

@tool
def analyze_skills_gap(current_skills: str, target_role: str) -> str:
    """
    Analyze the gap between current skills and requirements for a target role.

    Args:
        current_skills: Comma-separated list of current skills
        target_role: The desired job role

    Returns:
        Skills gap analysis with learning recommendations
    """
    logger.info(f"[tool] analyze_skills_gap: target={target_role}")
    role_reqs = {
        "data scientist": {
            "required": ["Python", "Statistics", "Machine Learning", "SQL", "Data Visualization"],
            "preferred": ["Deep Learning", "Big Data", "Cloud", "A/B Testing"]},
        "ai engineer": {
            "required": ["Python", "Deep Learning", "PyTorch/TensorFlow", "MLOps", "Deployment"],
            "preferred": ["CUDA", "NLP", "Computer Vision", "LLMs", "Distributed Computing"]},
        "software engineer": {
            "required": ["Programming", "Data Structures", "Algorithms", "Git", "Testing"],
            "preferred": ["System Design", "Cloud", "CI/CD", "Docker"]},
        "ml engineer": {
            "required": ["Python", "ML Frameworks", "Data Pipelines", "Docker", "Cloud"],
            "preferred": ["Kubernetes", "Feature Stores", "Monitoring", "Spark"]},
    }
    current = [s.strip().lower() for s in current_skills.split(",")]
    reqs = next((v for k, v in role_reqs.items() if k in target_role.lower()),
                {"required": ["Domain Knowledge", "Communication"], "preferred": []})
    matched = [s for s in reqs["required"] if any(c in s.lower() or s.lower() in c for c in current)]
    gaps    = [s for s in reqs["required"] if s not in matched]
    pct     = int(len(matched) / len(reqs["required"]) * 100) if reqs["required"] else 0
    return json.dumps({
        "target_role": target_role, "current_skills": current,
        "analysis": {
            "skills_match_percentage": pct,
            "readiness": "Job Ready" if pct >= 80 else "Almost Ready" if pct >= 60 else "In Progress",
            "matched_skills": matched, "critical_gaps": gaps
        },
        "learning_path": [{"skill": s, "priority": "High"} for s in gaps[:3]],
        "estimated_months": f"{len(gaps)*2}–{len(gaps)*3}",
        "timestamp": datetime.now().isoformat()
    }, indent=2)


# TOOLS LIST

TOOLS = [search_job_market_data, calculate_salary_range, analyze_skills_gap]