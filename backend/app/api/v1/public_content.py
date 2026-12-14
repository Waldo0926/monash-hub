"""Public read-only content endpoints consumed by the mainland site and mini program."""
from __future__ import annotations

from fastapi import APIRouter, Response

from app.knowledge.public_content import (
    COMPANY_PUBLIC_DATA,
    CONSULTING_PUBLIC_DATA,
    MAMO_PUBLIC_DATA,
    PARENTS_PUBLIC_DATA,
    TOOLS_PUBLIC_DATA,
)

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/mamo")
def get_public_mamo(response: Response) -> dict:
    """Return curated 马莫百科 account info and article directory."""
    response.headers["Cache-Control"] = "public, max-age=1800"
    return MAMO_PUBLIC_DATA


@router.get("/parents")
def get_public_parents(response: Response) -> dict:
    """Return curated parents overview snapshot (rankings, entry, costs, links)."""
    response.headers["Cache-Control"] = "public, max-age=1800"
    return PARENTS_PUBLIC_DATA


@router.get("/tools")
def get_public_tools(response: Response) -> dict:
    """Return curated public open-source student tools from docs.secureview.tech."""
    response.headers["Cache-Control"] = "public, max-age=1800"
    return TOOLS_PUBLIC_DATA


@router.get("/consulting")
def get_public_consulting(response: Response) -> dict:
    """Return mainland operating company details and consulting service showcase."""
    response.headers["Cache-Control"] = "public, max-age=1800"
    return {
        "updated": CONSULTING_PUBLIC_DATA["updated"],
        "company": COMPANY_PUBLIC_DATA,
        "consulting": CONSULTING_PUBLIC_DATA,
    }
