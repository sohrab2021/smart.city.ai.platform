def test_asset_sensor_telemetry_and_dashboard(client):
    asset = client.post("/api/v1/assets", json={"code":"DAM-01","name":"سد آزمایشی","asset_type":"dam","latitude":35.7,"longitude":51.4})
    assert asset.status_code == 201
    asset_id = asset.json()["id"]
    geo = client.get("/api/v1/assets.geojson").json()
    assert geo["type"] == "FeatureCollection"
    assert geo["features"][0]["geometry"]["coordinates"] == [51.4, 35.7]
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset_id,"code":"LEVEL-01","name":"تراز مخزن","kind":"water_level","unit":"m","min_value":0,"max_value":100})
    assert sensor.status_code == 201
    reading = {"sensor_code":"LEVEL-01","observed_at":"2026-12-22T10:00:00Z","value":101.5,"unit":"m","quality":"good","source":"test-device","is_simulated":True,"event_id":"evt-001"}
    response = client.post("/api/v1/telemetry", json=reading)
    assert response.status_code == 201
    assert response.json()["is_simulated"] is True
    duplicate = client.post("/api/v1/telemetry", json=reading)
    assert duplicate.status_code == 201
    assert duplicate.json()["id"] == response.json()["id"]
    alerts = client.get("/api/v1/alerts?state=open")
    assert alerts.status_code == 200 and len(alerts.json()) == 1
    dashboard = client.get("/api/v1/dashboard").json()
    assert dashboard["counts"] == {"assets":1,"sensors":1,"observations":1,"open_alerts":1}
    assert dashboard["latest_observations"][0]["is_simulated"] is True

def test_telemetry_rejects_unknown_sensor_and_wrong_unit(client):
    missing = client.post("/api/v1/telemetry", json={"sensor_code":"missing","observed_at":"2026-12-22T10:00:00Z","value":1,"unit":"m"})
    assert missing.status_code == 404
    asset = client.post("/api/v1/assets", json={"code":"DAM-02","name":"سد دوم"}).json()
    client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"TEMP-01","name":"دما","kind":"temperature","unit":"C"})
    wrong_unit = client.post("/api/v1/telemetry", json={"sensor_code":"TEMP-01","observed_at":"2026-12-22T10:00:00Z","value":20,"unit":"m"})
    assert wrong_unit.status_code == 422

def test_alert_can_be_acknowledged_and_resolved(client):
    asset = client.post("/api/v1/assets", json={"code":"DAM-03","name":"سد سوم"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"FLOW-01","name":"دبی","kind":"flow","unit":"m3/s","max_value":10}).json()
    client.post("/api/v1/telemetry", json={"sensor_code":sensor["code"],"observed_at":"2026-12-22T10:00:00Z","value":12,"unit":"m3/s"})
    alert = client.get("/api/v1/alerts").json()[0]
    updated = client.patch(f"/api/v1/alerts/{alert['id']}", json={"state":"acknowledged"})
    assert updated.status_code == 200 and updated.json()["state"] == "acknowledged"

def test_event_id_cannot_be_reused_for_another_sensor(client):
    a = client.post("/api/v1/assets", json={"code":"DAM-04","name":"سد چهارم"}).json()
    for code in ("LEVEL-A", "LEVEL-B"):
        client.post("/api/v1/sensors", json={"asset_id":a["id"],"code":code,"name":code,"kind":"level","unit":"m"})
    body = {"sensor_code":"LEVEL-A","observed_at":"2026-12-22T10:00:00Z","value":4,"unit":"m","event_id":"same-id"}
    assert client.post("/api/v1/telemetry", json=body).status_code == 201
    body["sensor_code"] = "LEVEL-B"
    assert client.post("/api/v1/telemetry", json=body).status_code == 409

def test_admin_mutations_require_token_when_configured(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-secret")
    payload = {"code": "SECURE-01", "name": "دارایی امن"}
    assert client.post("/api/v1/assets", json=payload).status_code == 401
    assert client.post("/api/v1/assets", json=payload, headers={"X-Admin-Token": "wrong"}).status_code == 401
    response = client.post("/api/v1/assets", json=payload, headers={"X-Admin-Token": "test-admin-secret"})
    assert response.status_code == 201


def test_production_fails_closed_without_admin_token(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.delenv("ADMIN_API_TOKEN", raising=False)
    response = client.post("/api/v1/assets", json={"code": "LOCKED-01", "name": "قفل‌شده"})
    assert response.status_code == 503
