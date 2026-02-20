"""
Career Consultant MCP Server - IMPROVED VERSION
Hard Task: Implements all 3 career tools as proper MCP servers
Run with: python mcp_server.py (stdio) or python mcp_server.py --http (HTTP)

IMPROVEMENTS:
- Fixed duplicate logging (removed file=sys.stderr)
- Better error messages
- Comprehensive documentation

Connect from VS Code / Cursor by adding to .vscode/mcp.json or .cursor/mcp.json:
{
  "servers": {
    "career-tools": {
      "command": "python",
      "args": ["mcp_server.py"]
    }
  }
}
"""

import json
import sys
import asyncio
import argparse
import logging
from datetime import datetime

# MCP SDK
from mcp.server import Server
from mcp.server.stdio import stdio_server
import mcp.types as types

# ⚠️ CRITICAL for stdio: ALL logs must go to stderr, NEVER stdout
logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("career-mcp-server")


# MCP Server Instance

server = Server("career-consultant-tools")


# Tool 1: Search Job Market Data

@server.list_tools()
async def list_tools() -> list[types.Tool]:
    """List all available career tools"""
    return [
        types.Tool(
            name="search_job_market_data",
            description=(
                "Search for real-time job market data and industry trends for specific "
                "roles or industries. Returns demand level, growth projections, median salary, "
                "top required skills, and hiring industries. Use this when the user asks about "
                "job availability, career outlook, or industry trends."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The job title or industry to search (e.g. 'data scientist', 'AI engineer')"
                    },
                    "location": {
                        "type": "string",
                        "description": "Geographic location for the search (default: 'United States')",
                        "default": "United States"
                    }
                },
                "required": ["query"]
            },
            annotations=types.ToolAnnotations(
                readOnlyHint=True,       # Does not modify any data
                openWorldHint=True,      # Interacts with open job market data
                idempotentHint=True      # Safe to call multiple times
            )
        ),

        types.Tool(
            name="calculate_salary_range",
            description=(
                "Calculate the expected salary range for a given job title based on years "
                "of experience and geographic location. Returns 25th percentile, median (50th), "
                "and 75th percentile salary estimates. Use this when the user asks about "
                "compensation, pay ranges, or how much they should earn."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "job_title": {
                        "type": "string",
                        "description": "The job position title (e.g. 'Senior Data Scientist')"
                    },
                    "years_experience": {
                        "type": "integer",
                        "description": "Years of relevant work experience (0-50)",
                        "minimum": 0,
                        "maximum": 50
                    },
                    "location": {
                        "type": "string",
                        "description": "Geographic location (default: 'United States')",
                        "default": "United States"
                    }
                },
                "required": ["job_title", "years_experience"]
            },
            annotations=types.ToolAnnotations(
                readOnlyHint=True,
                idempotentHint=True
            )
        ),

        types.Tool(
            name="analyze_skills_gap",
            description=(
                "Analyze the gap between a user's current skills and the requirements for "
                "their target role. Returns matched skills, critical skill gaps, learning "
                "recommendations, and estimated time to be job-ready. Use this when the user "
                "asks what skills they need, how to transition careers, or what to learn next."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "current_skills": {
                        "type": "string",
                        "description": "Comma-separated list of current skills (e.g. 'Python, SQL, Excel')"
                    },
                    "target_role": {
                        "type": "string",
                        "description": "The desired job role (e.g. 'data scientist', 'AI engineer')"
                    }
                },
                "required": ["current_skills", "target_role"]
            },
            annotations=types.ToolAnnotations(
                readOnlyHint=True,
                idempotentHint=True
            )
        )
    ]


# Tool Execution Handler

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Route tool calls to the correct implementation"""

    logger.info(f"Tool called: {name} with args: {arguments}")

    try:
        if name == "search_job_market_data":
            result = _search_job_market_data(
                query=arguments.get("query", ""),
                location=arguments.get("location", "United States")
            )

        elif name == "calculate_salary_range":
            years = arguments.get("years_experience", 0)
            # Validate input
            if not isinstance(years, int) or not (0 <= years <= 50):
                return [types.TextContent(
                    type="text",
                    text=json.dumps({"error": "years_experience must be an integer between 0 and 50"})
                )]
            result = _calculate_salary_range(
                job_title=arguments.get("job_title", ""),
                years_experience=years,
                location=arguments.get("location", "United States")
            )

        elif name == "analyze_skills_gap":
            skills = arguments.get("current_skills", "")
            role = arguments.get("target_role", "")
            if not skills or not role:
                return [types.TextContent(
                    type="text",
                    text=json.dumps({"error": "Both current_skills and target_role are required"})
                )]
            result = _analyze_skills_gap(
                current_skills=skills,
                target_role=role
            )

        else:
            return [types.TextContent(
                type="text",
                text=json.dumps({"error": f"Unknown tool: {name}"})
            )]

        return [types.TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]

    except Exception as e:
        logger.error(f"Tool error in {name}: {e}")
        return [types.TextContent(
            type="text",
            text=json.dumps({"error": str(e), "tool": name})
        )]


# Tool Implementations

def _search_job_market_data(query: str, location: str = "United States") -> dict:
    """Implementation of job market search"""
    job_data = {
        "data scientist": {
            "demand": "Very High",
            "growth_rate": "36% (2021-2031)",
            "median_salary": "$100,910",
            "top_skills": ["Python", "Machine Learning", "SQL", "Statistics", "TensorFlow"],
            "industries": ["Technology", "Finance", "Healthcare", "E-commerce"]
        },
        "software engineer": {
            "demand": "High",
            "growth_rate": "25% (2021-2031)",
            "median_salary": "$109,020",
            "top_skills": ["JavaScript", "Python", "Java", "System Design", "Cloud"],
            "industries": ["Technology", "Finance", "Gaming", "Enterprise"]
        },
        "ai engineer": {
            "demand": "Very High",
            "growth_rate": "40%+ (2021-2031)",
            "median_salary": "$125,000+",
            "top_skills": ["Deep Learning", "PyTorch", "TensorFlow", "MLOps", "NLP"],
            "industries": ["Technology", "Autonomous Vehicles", "Healthcare AI", "Robotics"]
        },
        "product manager": {
            "demand": "High",
            "growth_rate": "10% (2021-2031)",
            "median_salary": "$120,000",
            "top_skills": ["Strategy", "Roadmapping", "SQL", "Communication", "Agile"],
            "industries": ["Technology", "Finance", "SaaS", "E-commerce"]
        },
        "ml engineer": {
            "demand": "Very High",
            "growth_rate": "35% (2021-2031)",
            "median_salary": "$115,000",
            "top_skills": ["Python", "MLOps", "Docker", "Kubernetes", "PyTorch"],
            "industries": ["Technology", "Finance", "Healthcare", "Autonomous Systems"]
        }
    }

    query_lower = query.lower()
    for job_title, data in job_data.items():
        if job_title in query_lower or query_lower in job_title:
            return {
                "job_title": job_title.title(),
                "location": location,
                "market_data": data,
                "timestamp": datetime.now().isoformat(),
                "source": "Career Consultant Knowledge Base"
            }

    return {
        "job_title": query,
        "location": location,
        "market_data": {
            "demand": "Moderate",
            "growth_rate": "Average (5-10% annually)",
            "median_salary": "Varies by experience and location",
            "top_skills": ["Domain Knowledge", "Communication", "Problem Solving", "Analytics"],
            "note": "Refine your query with a specific job title for better results"
        },
        "timestamp": datetime.now().isoformat()
    }


def _calculate_salary_range(job_title: str, years_experience: int, location: str = "United States") -> dict:
    """Implementation of salary calculator"""
    base_salaries = {
        "data scientist": 95000,
        "software engineer": 100000,
        "ai engineer": 115000,
        "ml engineer": 112000,
        "product manager": 110000,
        "devops engineer": 105000,
        "cloud architect": 130000,
        "default": 80000
    }

    location_multipliers = {
        "san francisco": 1.35,
        "new york": 1.25,
        "seattle": 1.20,
        "austin": 1.05,
        "remote": 1.10,
        "united states": 1.0,
        "europe": 0.80,
        "india": 0.35
    }

    base = base_salaries.get("default")
    for key, value in base_salaries.items():
        if key in job_title.lower():
            base = value
            break

    loc_mult = 1.0
    for loc_key, mult in location_multipliers.items():
        if loc_key in location.lower():
            loc_mult = mult
            break

    exp_mult = 1 + (years_experience * 0.08)
    adjusted = base * exp_mult * loc_mult

    return {
        "job_title": job_title,
        "years_experience": years_experience,
        "location": location,
        "salary_analysis": {
            "25th_percentile": f"${int(adjusted * 0.85):,}",
            "median_50th": f"${int(adjusted):,}",
            "75th_percentile": f"${int(adjusted * 1.20):,}",
            "90th_percentile": f"${int(adjusted * 1.40):,}",
            "typical_range": f"${int(adjusted * 0.85):,} - ${int(adjusted * 1.20):,}"
        },
        "experience_level": (
            "Entry Level" if years_experience <= 2 else
            "Mid Level" if years_experience <= 5 else
            "Senior Level" if years_experience <= 10 else
            "Staff/Principal Level"
        ),
        "notes": "Figures are estimates. Actual salaries vary by company size, industry, specific skills, and negotiation.",
        "timestamp": datetime.now().isoformat()
    }


def _analyze_skills_gap(current_skills: str, target_role: str) -> dict:
    """Implementation of skills gap analyzer"""
    role_requirements = {
        "data scientist": {
            "required": ["Python", "Statistics", "Machine Learning", "SQL", "Data Visualization"],
            "preferred": ["Deep Learning", "Big Data", "Cloud Platforms", "A/B Testing", "Spark"]
        },
        "ai engineer": {
            "required": ["Python", "Deep Learning", "PyTorch/TensorFlow", "MLOps", "Model Deployment"],
            "preferred": ["Distributed Computing", "CUDA", "NLP", "Computer Vision", "LLMs"]
        },
        "software engineer": {
            "required": ["Programming Language", "Data Structures", "Algorithms", "Git", "Testing"],
            "preferred": ["System Design", "Cloud Services", "CI/CD", "Docker", "APIs"]
        },
        "ml engineer": {
            "required": ["Python", "ML Frameworks", "Data Pipelines", "Docker", "Cloud Platforms"],
            "preferred": ["Kubernetes", "Feature Stores", "Model Monitoring", "Spark", "Airflow"]
        },
        "product manager": {
            "required": ["Product Strategy", "Roadmapping", "Stakeholder Communication", "SQL", "Agile"],
            "preferred": ["Data Analysis", "UX Research", "A/B Testing", "Technical Knowledge", "OKRs"]
        }
    }

    current = [s.strip().lower() for s in current_skills.split(",")]
    requirements = None

    for role_key, reqs in role_requirements.items():
        if role_key in target_role.lower():
            requirements = reqs
            break

    if not requirements:
        requirements = {
            "required": ["Domain Knowledge", "Communication", "Problem Solving", "Analytics"],
            "preferred": ["Leadership", "Project Management", "Technical Writing"]
        }

    matched, required_gaps, preferred_gaps = [], [], []

    for skill in requirements["required"]:
        if any(c in skill.lower() or skill.lower() in c for c in current):
            matched.append(skill)
        else:
            required_gaps.append(skill)

    for skill in requirements["preferred"]:
        if not any(c in skill.lower() or skill.lower() in c for c in current):
            preferred_gaps.append(skill)

    match_pct = int((len(matched) / len(requirements["required"])) * 100) if requirements["required"] else 0

    return {
        "target_role": target_role,
        "current_skills": current,
        "analysis": {
            "skills_match_percentage": match_pct,
            "readiness": (
                "Job Ready" if match_pct >= 80 else
                "Almost Ready" if match_pct >= 60 else
                "In Progress" if match_pct >= 40 else
                "Early Stage"
            ),
            "matched_skills": matched,
            "critical_gaps": required_gaps,
            "nice_to_have_gaps": preferred_gaps
        },
        "learning_path": [
            {"skill": skill, "priority": "High", "suggested_approach": "Online courses + projects"}
            for skill in required_gaps[:4]
        ],
        "estimated_time_to_ready": f"{len(required_gaps) * 2}-{len(required_gaps) * 3} months",
        "next_steps": [
            f"Learn {required_gaps[0]} first (highest priority)" if required_gaps else "Polish existing skills",
            "Build portfolio projects showcasing your skills",
            "Network with professionals in your target role",
            "Apply for junior roles while still learning"
        ],
        "timestamp": datetime.now().isoformat()
    }


# Server Entry Points

async def run_stdio():
    """Run as stdio server (for local IDE integration)"""
    print("Career Consultant MCP Server starting (stdio mode)...", file=sys.stderr)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


async def run_http():
    """Run as HTTP server (for remote access)"""
    try:
        from mcp.server.streamable_http import streamablehttp_server
        print("Career Consultant MCP Server starting (HTTP mode on port 8000)...", file=sys.stderr)
        async with streamablehttp_server("0.0.0.0", 8000) as (read_stream, write_stream, _):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
    except ImportError:
        print("HTTP transport not available. Install with: pip install mcp[http]", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Career Consultant MCP Server")
    parser.add_argument("--http", action="store_true", help="Run as HTTP server instead of stdio")
    args = parser.parse_args()

    if args.http:
        asyncio.run(run_http())
    else:
        asyncio.run(run_stdio())