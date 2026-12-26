"""Simulated incident routes for testing and demo purposes."""

import asyncio
import logging
import random
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from prometheus_client import Counter, CONTENT_TYPE_LATEST, generate_latest
from datetime import datetime, timezone

router = APIRouter(prefix="", tags=["simulation"])

logger = logging.getLogger(__name__)

simulated_failures = Counter(
    "simulated_failures_total",
    "Number of simulated application failures",
)
simulated_incidents = Counter(
    "simulated_incidents_total",
    "Number of random incidents by outcome",
    ["outcome"],
)


@router.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {"message": "AI Cloud Incident Response API is running"}


@router.get("/health")
def health_check():
    logger.info("Health check successful")
    return {"status": "healthy"}


@router.get("/api/failure")
def simulate_failure():
    logger.error("SIMULATED INCIDENT: Application failure occurred")
    simulated_failures.inc()
    simulated_incidents.labels(outcome="failure").inc()
    raise HTTPException(
        status_code=500,
        detail="Simulated internal server error",
    )


@router.get("/api/slow")
async def simulate_slow_response():
    logger.warning("SIMULATED INCIDENT: Slow response detected")
    await asyncio.sleep(5)
    return {
        "message": "Slow response completed",
        "response_time": "5 seconds",
    }


@router.get("/api/random")
async def random_incident():
    incident = random.choice(["success", "failure", "slow"])
    simulated_incidents.labels(outcome=incident).inc()
    logger.info("Random incident type selected: %s", incident)

    if incident == "failure":
        logger.error("SIMULATED INCIDENT: Random failure")
        raise HTTPException(
            status_code=500,
            detail="Random simulated failure",
        )

    if incident == "slow":
        logger.warning("SIMULATED INCIDENT: Random slow response")
        await asyncio.sleep(5)
        return {"status": "slow", "message": "Random slow response"}

    return {"status": "success", "message": "Application working normally"}


@router.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
