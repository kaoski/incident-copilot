from pydantic import BaseModel
from datetime import datetime

class ServiceHealth(BaseModel):
    service: str
    status: str
    p50_latency_ms: int
    p99_latency_ms: int
    error_rate: float
    cpu_percent: float
    memory_percent: float


def get_service_health(service: str) -> ServiceHealth:

    """
    Get current health metrics for a production service.
    
    Args:
        service: Name of the production service.

    Returns:
        Current health metrics for the requested service.
    """

    service = service.strip().lower().replace("_","-")


    fake_services = {
            "payment-service": ServiceHealth(
                service="payment_service",
                status="degraded",
                p50_latency_ms=850,
                p99_latency_ms=4200,
                error_rate=0.12,
                cpu_percent=44.0,
                memory_percent=61.0,
            ),
            "checkout-service": ServiceHealth(
                service="checkout_service",
                status="healthy",
                p50_latency_ms=110,
                p99_latency_ms=280,
                error_rate=0.002,
                cpu_percent=31.0,
                memory_percent=52.0,
            ),
    }

    if service not in fake_services:
        raise ValueError(f"Unknown Service: {service}")

    return fake_services[service]


class Deployment(BaseModel):
    service: str
    version: str
    deployed_at: str
    status: str
    description: str


def get_recent_deployments(service: str, limit: int = 5,) -> list[Deployment]:
    """
    Get Recent deployments for a production service.

    Args:
        service: Name of the production service
        limit: Maximum number of deployments to return
    
    Returns:
        Recent deployments ordered from newest to oldest
    """

    service = service.strip().lower().replace("_","-")
    fake_deployments = {
            "payment-service": [
                Deployment(
                    service="payment-service",
                    version="v2.4.1",
                    deployed_at="2026-08-15T17:45:00+05:30",
                    status="successful",
                    description=(
                        "Updated database query batching and "
                        "payment retry logic."
                    ),
                ),
                Deployment(
                    service="payment-service",
                    version="v2.4.0",
                    deployed_at="2026-08-12T10:30:00+05:30",
                    status="successful",
                    description="Previous stable release",
                )
            ],
            "checkout-service": []
    }

    deployments = fake_deployments.get(service, [])
    return deployments[:limit]


class LogEntry(BaseModel):
    timestamp: str
    level: str
    service: str
    message: str

def get_recent_logs(service: str, limit: int = 20) -> list[LogEntry]:
    """
    Get recent application logs for production service.
    """
