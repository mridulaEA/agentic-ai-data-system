"""API routes for job tracking."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from src.persistence import repositories as repo

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("")
def list_jobs():
    return {"jobs": repo.list_jobs()}


@router.get("/{job_id}")
def get_job(job_id: str):
    job = repo.get_job(job_id)
    if not job:
        raise HTTPException(404, f"Job '{job_id}' not found")
    return job
