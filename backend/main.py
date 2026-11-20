from fastapi.responses import Response
from prometheus_client import Counter, CONTENT_TYPE_LATEST, generate_latest
from fastapi import FastAPI, HTTPException
from datetime import datetime, timezone
from uuid import uuid4
from k8s_collector import (
    collect_cluster_evidence,
    collect_online_boutique_evidence
)
import time
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Cloud Incident Response API",
    description="Backend service for detecting and analyzing cloud incidents",
    version="0.1.0"
)

simulated_failures = Counter(
    "simulated_failures_total",
    "Number of simulated application failures"
)
simulated_incidents = Counter(
    "simulated_incidents_total",
    "Number of random incidents by outcome",
    ["outcome"]
)

incidents = []
def record_incident(source: str, outcome: str, detail: str):
    if outcome == "failure":
        severity = "high"
        suspected_cause = (
            "A simulated application failure occurred. "
            "The underlying infrastructure cause is unknown."
        )
        recommendation = (
            "Review application logs, recent deployments, and dependent-service health. "
            "Require human approval before taking remediation action."
        )

    elif outcome == "slow":
        severity = "medium"
        suspected_cause = (
            "A simulated delay occurred. "
            "The underlying performance cause is unknown."
        )
        recommendation = (
            "Review latency, CPU, memory, and dependency metrics before choosing an action."
        )

    else:
        severity = "low"
        suspected_cause = "The simulated request completed successfully."
        recommendation = "No remediation is recommended; continue monitoring."

    incident = {
        "id": str(uuid4()),
        "source": source,
        "outcome": outcome,
        "detail": detail,
        "severity": severity,
        "suspected_cause": suspected_cause,
        "outcome_classification_confidence": "high",
        "root_cause_confidence": "unknown",
        "recommendation": recommendation,
        "analysis_method": "basic outcome rules",
        "detected_at": datetime.now(timezone.utc).isoformat(),
    }

    incidents.append(incident)
    logger.info("Incident recorded: %s", incident["id"])
    return incident

@app.get("/")
def root():
    logger.info("Root endpoint accessed")

    return {
        "message": "AI Cloud Incident Response API is running"
    }


@app.get("/health")
def health_check():
    logger.info("Health check successful")

    return {
        "status": "healthy"
    }



@app.get("/api/failure")
def simulate_failure():
    logger.error("SIMULATED INCIDENT: Application failure occurred")
    simulated_failures.inc()
    simulated_incidents.labels(outcome="failure").inc()
    record_incident(
        source="/api/failure",
        outcome="failure",
        detail="Simulated internal server error"
    )
    raise HTTPException(
        status_code=500,
        detail="Simulated internal server error"
    )


@app.get("/api/slow")
def simulate_slow_response():
    logger.warning("SIMULATED INCIDENT: Slow response detected")

    time.sleep(5)

    return {
        "message": "Slow response completed",
        "response_time": "5 seconds"
    }


@app.get("/api/random")
def random_incident():
    incident = random.choice(["success", "failure", "slow"])
    simulated_incidents.labels(outcome=incident).inc()
    record_incident(
        source="/api/random",
        outcome=incident,
        detail=f"Random {incident} outcome"
    )
    logger.info(f"Random incident type selected: {incident}")
    if incident == "failure":
        logger.error("SIMULATED INCIDENT: Random failure")

        raise HTTPException(
            status_code=500,
            detail="Random simulated failure"
        )

    elif incident == "slow":
        logger.warning("SIMULATED INCIDENT: Random slow response")

        time.sleep(5)

        return {
            "status": "slow",
            "message": "Random slow response"
        }

    return {
        "status": "success",
        "message": "Application working normally"
    }
@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
@app.get("/api/incidents")
def list_incident():
    return {"incidents": incidents}


@app.get("/api/cluster/evidence")
def get_cluster_evidence():

    evidence = collect_cluster_evidence()

    return evidence


@app.get("/api/cluster/online-boutique")
def get_online_boutique_evidence():

    evidence = collect_online_boutique_evidence()

    return {
        "application": "Online Boutique",
        "namespace": "default",
        "total_pods": len(evidence),
        "pods": evidence
    }
