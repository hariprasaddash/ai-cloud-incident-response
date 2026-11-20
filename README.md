# AI Cloud Incident Response Assistant

An evidence-driven incident response system for Kubernetes-hosted
microservices. The project aims to collect infrastructure evidence,
analyze incidents, identify potential causes, and recommend safe
remediation actions with human approval.

## Project Overview

The AI Cloud Incident Response Assistant is being developed to help
investigate incidents in cloud-native applications.

The current implementation includes:

- A FastAPI-based backend.
- Kubernetes evidence collection using the Kubernetes Python client.
- Pod status, readiness, and restart-count collection.
- Kubernetes Node health and resource-pressure condition collection.
- Kubernetes Event collection.
- Dedicated evidence collection for the Online Boutique application.
- Prometheus metrics endpoint.

## Current Project Status

**Development stage:** Local Kubernetes evidence collection.

**Deployment environment:** Kind Kubernetes cluster.

**Monitored application:** Google Online Boutique microservices demo.

**Remediation:** Not implemented yet. The current evidence collection
workflow is read-only.
