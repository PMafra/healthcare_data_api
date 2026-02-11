"""Tests for Prometheus metrics endpoint."""

from fastapi import status


def test_metrics_endpoint_exists(client):
    """Test that metrics endpoint exists and returns Prometheus format."""
    response = client.get("/metrics")

    assert response.status_code == status.HTTP_200_OK
    assert "text/plain" in response.headers["content-type"]


def test_metrics_contains_python_info(client):
    """Test that metrics contain Python runtime information."""
    response = client.get("/metrics")

    content = response.text
    assert "python_info" in content
    assert "python_gc_objects_collected_total" in content


def test_metrics_track_http_requests(client):
    """Test that HTTP requests are tracked in metrics."""
    # Make a request to health endpoint
    client.get("/health")

    # Check metrics
    response = client.get("/metrics")
    content = response.text

    # Should contain HTTP request metrics
    assert "http_requests_total" in content
    assert "http_request_duration_seconds" in content


def test_metrics_track_request_by_endpoint(client):
    """Test that metrics track requests by endpoint."""
    # Make multiple requests
    client.get("/health")
    client.get("/health")
    client.get("/docs")

    # Check metrics
    response = client.get("/metrics")
    content = response.text

    # Should track health endpoint
    assert 'endpoint="/health"' in content
    # Should track docs endpoint
    assert 'endpoint="/docs"' in content


def test_metrics_track_status_codes(client):
    """Test that metrics track HTTP status codes."""
    # Make a successful request
    client.get("/health")

    # Make a request that returns 404
    client.get("/nonexistent")

    # Check metrics
    response = client.get("/metrics")
    content = response.text

    # Should track 200 status
    assert 'status="200"' in content
    # Should track 404 status
    assert 'status="404"' in content


def test_metrics_endpoint_not_tracked(client):
    """Test that /metrics endpoint itself is not tracked in metrics."""
    # Make multiple requests to metrics
    client.get("/metrics")
    client.get("/metrics")
    client.get("/metrics")

    # Make a request to health for comparison
    client.get("/health")

    # Check metrics
    response = client.get("/metrics")
    content = response.text

    # Health endpoint should be tracked
    assert 'endpoint="/health"' in content

    # Metrics endpoint should NOT be tracked (to avoid infinite recursion)
    assert 'endpoint="/metrics"' not in content
