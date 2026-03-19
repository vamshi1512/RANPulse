from __future__ import annotations


async def test_policy_update_incident_ack_and_scenario_launch(client, auth_headers):
    policy_response = await client.put(
        "/api/v1/policies",
        headers=auth_headers,
        json={
            "scale_up_utilization_pct": 80,
            "scale_down_utilization_pct": 38,
            "latency_threshold_ms": 34,
            "packet_loss_threshold_pct": 1.2,
            "congestion_threshold": 72,
            "unhealthy_health_score": 56,
            "min_scale": 1,
            "max_scale": 4,
            "max_scale_step": 1,
            "cooldown_ticks": 3,
            "routing_bias": 0.2,
        },
    )
    assert policy_response.status_code == 200
    assert policy_response.json()["congestion_threshold"] == 72

    incidents = await client.get("/api/v1/incidents", headers=auth_headers)
    incident_id = incidents.json()["items"][0]["id"]
    ack = await client.post(
        f"/api/v1/incidents/{incident_id}/acknowledge",
        headers=auth_headers,
        json={"note": "Operator triage started from pytest"},
    )
    assert ack.status_code == 200
    assert ack.json()["status"] == "acknowledged"

    launch = await client.post(
        "/api/v1/scenarios/metro-evening-peak/launch",
        headers=auth_headers,
        json={"notes": "pytest launch"},
    )
    assert launch.status_code == 200
    assert launch.json()["scenario_slug"] == "metro-evening-peak"


async def test_policy_update_rejects_invalid_threshold_order(client, auth_headers):
    response = await client.put(
        "/api/v1/policies",
        headers=auth_headers,
        json={
            "scale_up_utilization_pct": 68,
            "scale_down_utilization_pct": 72,
            "latency_threshold_ms": 34,
            "packet_loss_threshold_pct": 1.2,
            "congestion_threshold": 72,
            "unhealthy_health_score": 56,
            "min_scale": 1,
            "max_scale": 4,
            "max_scale_step": 1,
            "cooldown_ticks": 3,
            "routing_bias": 0.2,
        },
    )
    assert response.status_code == 422
    assert "scale_down_utilization_pct" in response.text


async def test_simulation_update_rejects_history_beyond_retention(client, auth_headers):
    response = await client.put(
        "/api/v1/policies/simulation",
        headers=auth_headers,
        json={
            "tick_interval_seconds": 2,
            "retention_hours": 2,
            "history_seed_points": 40,
            "global_noise": 0.12,
        },
    )
    assert response.status_code == 422
    assert "history_seed_points" in response.text
