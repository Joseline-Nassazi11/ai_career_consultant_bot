"""
Knowledge base management for career consulting
Handles document storage, vector store creation, and retrieval
"""

import streamlit as st
from typing import List, Optional, Tuple
import logging
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

from core.config import CHUNK_SIZE, CHUNK_OVERLAP

logger = logging.getLogger(__name__)

# CAREER KNOWLEDGE BASE DOCUMENTS

CAREER_DOCS = [
    """Career Transition Strategies for Tech Professionals
    Transitioning roles in tech requires careful planning. Key strategies:
    1. Identify transferable skills from your current role
    2. Research the target role's requirements thoroughly
    3. Build a portfolio of relevant projects
    4. Network with professionals in your target field
    5. Consider online courses and certifications
    Common successful transitions: Software Engineer → Data Scientist (needs statistics + ML),
    Data Analyst → Data Scientist (needs programming + ML),
    Software Engineer → AI Engineer (needs deep learning expertise).""",

    """In-Demand Tech Skills 2024-2025
    Programming: Python (AI/backend), JavaScript/TypeScript (web), Go (cloud-native), Rust (systems).
    Data & AI: Machine Learning, Deep Learning, LLMs, prompt engineering, MLOps.
    Cloud & DevOps: AWS, Azure, GCP, Kubernetes, CI/CD, Terraform.
    Soft Skills: Communication, problem-solving, adaptability, continuous learning.""",

    """Salary Negotiation Best Practices
    Research: Use Glassdoor, Levels.fyi, Payscale. Consider total comp (base + equity + bonus).
    Tactics: Wait for an offer, provide a range, emphasize your value, be ready to walk away.
    Mistakes to avoid: Accepting first offer, disclosing current salary too early, ignoring benefits.
    Non-salary benefits worth negotiating: remote work, learning budget, extra PTO, equity vesting.""",

    """Building an Effective Tech Portfolio
    Include 3-5 high-quality projects with clean, documented GitHub code.
    Data Scientists: End-to-end ML project with deployment, Kaggle competitions.
    Software Engineers: Full-stack app, API service, system design implementation.
    AI Engineers: LLM application, fine-tuned model, MLOps pipeline.""",

    """Remote Work and Modern Career Dynamics
    65% of tech companies offer remote/hybrid. Remote roles face global competition.
    High-salary hubs: San Francisco, New York, Seattle.
    Growing hubs: Austin, Denver, Miami, Lisbon, Warsaw.
    Future: AI augments rather than replaces most roles. Specialization + cross-functional skills = resilience."""
]


# VECTOR STORE CREATION
# Use Streamlit's caching to avoid re-creating the vector store on every run.
# skips hashing it — a plain list is unhashable and would raise a CacheError.
# The call site must pass a tuple (which IS hashable) instead of a list.
@st.cache_resource
def create_knowledge_base(_additional_docs: Optional[Tuple[str, ...]] = None):
    """
    Create and cache the vector store knowledge base.

    Args:
        _additional_docs: Optional tuple of additional document strings to include.
                          Uses underscore prefix so Streamlit skips hashing this arg.
                          Pass as tuple() at the call site, e.g.:
                              create_knowledge_base(tuple(my_list))

    Returns:
        FAISS vector store instance
    """
    logger.info("[knowledge_base] Creating vector store...")

    all_docs = CAREER_DOCS.copy()

    # Convert tuple back to list for processing
    if _additional_docs:
        extra = list(_additional_docs)
        all_docs.extend(extra)
        logger.info(f"[knowledge_base] Added {len(extra)} custom documents")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    chunks = splitter.create_documents(all_docs)

    logger.info(f"[knowledge_base] Created {len(chunks)} chunks from {len(all_docs)} documents")
    return FAISS.from_documents(chunks, OpenAIEmbeddings())