from __future__ import annotations


async def test_dashboard_overview_requires_auth(client):
    response = await client.get("/api/v1/dashboard/overview")
    assert response.status_code == 401


async def test_dashboard_overview_returns_live_shape(client, auth_headers):
    response = await client.get("/api/v1/dashboard/overview", headers=auth_headers)
    assert response.status_code == 200
    payload = response.json()
    assert len(payload["overview_cards"]) >= 6
    assert len(payload["region_summary"]) >= 3
    assert "active_scenario" in payload
