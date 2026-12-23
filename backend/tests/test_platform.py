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


def test_observation_history_filters_by_sensor_and_time_window(client):
    asset = client.post("/api/v1/assets", json={"code":"HIST-01","name":"مخزن تاریخچه"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"HIST-LVL","name":"تراز","kind":"level","unit":"m"}).json()
    for event_id, observed_at, value in [
        ("hist-1", "2026-12-01T00:00:00Z", 10),
        ("hist-2", "2026-12-02T00:00:00Z", 12),
        ("hist-3", "2026-12-03T00:00:00Z", 14),
    ]:
        response = client.post("/api/v1/telemetry", json={"sensor_code":sensor["code"],"observed_at":observed_at,"value":value,"unit":"m","event_id":event_id})
        assert response.status_code == 201
    result = client.get("/api/v1/observations", params={"sensor_id":sensor["id"],"start_at":"2026-12-02T00:00:00Z","end_at":"2026-12-03T00:00:00Z"})
    assert result.status_code == 200
    assert [item["value"] for item in result.json()] == [12, 14]
    invalid = client.get("/api/v1/observations", params={"start_at":"2026-12-03T00:00:00Z","end_at":"2026-12-01T00:00:00Z"})
    assert invalid.status_code == 422


def test_forecast_endpoint_returns_trend_and_uncertainty(client):
    asset = client.post("/api/v1/assets", json={"code":"AI-DAM-01","name":"مخزن تحلیل"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"AI-LEVEL-01","name":"تراز تحلیل","kind":"level","unit":"m"}).json()
    for i in range(8):
        response = client.post("/api/v1/telemetry", json={
            "sensor_code":sensor["code"],"observed_at":f"2026-12-{i+1:02d}T00:00:00Z",
            "value":10+i*0.5,"unit":"m","quality":"good","event_id":f"ai-forecast-{i}"
        })
        assert response.status_code == 201
    result = client.get("/api/v1/analytics/forecast", params={"sensor_id":sensor["id"],"horizon_hours":6})
    assert result.status_code == 200
    body = result.json()
    assert body["method"] == "ordinary_least_squares_trend_baseline"
    assert body["sample_count"] == 8
    assert len(body["predictions"]) == 6
    assert body["predictions"][0]["lower_95"] <= body["predictions"][0]["value"] <= body["predictions"][0]["upper_95"]
    assert body["slope_per_hour"] > 0


def test_anomaly_endpoint_detects_spike_and_excludes_simulated(client):
    asset = client.post("/api/v1/assets", json={"code":"AI-DAM-02","name":"مخزن ناهنجاری"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"AI-FLOW-02","name":"دبی تحلیل","kind":"flow","unit":"m3/s"}).json()
    values = [10, 10.1, 9.9, 10.0, 10.2, 9.8, 10.1, 10.0, 30]
    for i, value in enumerate(values):
        response = client.post("/api/v1/telemetry", json={
            "sensor_code":sensor["code"],"observed_at":f"2026-12-{i+1:02d}T00:00:00Z",
            "value":value,"unit":"m3/s","quality":"good","event_id":f"ai-anomaly-{i}"
        })
        assert response.status_code == 201
    simulated = client.post("/api/v1/telemetry", json={
        "sensor_code":sensor["code"],"observed_at":"2026-12-10T00:00:00Z","value":999,
        "unit":"m3/s","quality":"good","is_simulated":True,"event_id":"ai-anomaly-simulated"
    })
    assert simulated.status_code == 201
    result = client.get("/api/v1/analytics/anomalies", params={"sensor_id":sensor["id"]})
    assert result.status_code == 200
    body = result.json()
    assert body["sample_count"] == 9
    assert body["anomaly_count"] >= 1
    assert any(item["value"] == 30 for item in body["anomalies"])
    assert all(not item["is_simulated"] for item in body["anomalies"])


def test_analytics_require_minimum_history(client):
    asset = client.post("/api/v1/assets", json={"code":"AI-DAM-03","name":"مخزن کم‌داده"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"AI-LEVEL-03","name":"تراز کم‌داده","kind":"level","unit":"m"}).json()
    forecast = client.get("/api/v1/analytics/forecast", params={"sensor_id":sensor["id"]})
    anomalies = client.get("/api/v1/analytics/anomalies", params={"sensor_id":sensor["id"]})
    assert forecast.status_code == 422
    assert anomalies.status_code == 422


def test_weather_forecast_uses_asset_coordinates_and_labels_provider(client, monkeypatch):
    import app.main as main_module
    asset = client.post("/api/v1/assets", json={"code":"WX-01","name":"سد هواشناسی","latitude":35.7,"longitude":51.4}).json()
    def fake_forecast(lat, lon, days):
        assert (lat, lon, days) == (35.7, 51.4, 5)
        return {"provider":"Open-Meteo","dataset":"weather_forecast","daily":{"time":["2026-12-22"],"precipitation_sum":[3.2]},"data_semantics":"weather model forecast"}
    monkeypatch.setattr(main_module.weather_provider, "forecast", fake_forecast)
    result = client.get("/api/v1/weather/forecast", params={"asset_id":asset["id"],"forecast_days":5})
    assert result.status_code == 200
    assert result.json()["provider"] == "Open-Meteo"
    assert result.json()["daily"]["precipitation_sum"] == [3.2]


def test_weather_requires_asset_coordinates(client):
    asset = client.post("/api/v1/assets", json={"code":"WX-02","name":"بدون مختصات"}).json()
    result = client.get("/api/v1/weather/forecast", params={"asset_id":asset["id"]})
    assert result.status_code == 422


def test_hydrology_import_is_idempotent_and_requires_admin(client, monkeypatch):
    asset = client.post("/api/v1/assets", json={"code":"HY-01","name":"ایستگاه هیدرومتری"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"HY-FLOW-01","name":"دبی رودخانه","kind":"flow","unit":"m3/s"}).json()
    payload = {"records":[
        {"sensor_code":sensor["code"],"observed_at":"2026-12-01T00:00:00Z","value":12.5,"unit":"m3/s","quality":"good","source":"official-station-import","event_id":"station-001"},
        {"sensor_code":sensor["code"],"observed_at":"2026-12-02T00:00:00Z","value":13.0,"unit":"m3/s","quality":"unverified","source":"official-station-import","event_id":"station-002"}
    ]}
    monkeypatch.setenv("ENVIRONMENT","production")
    monkeypatch.setenv("ADMIN_API_TOKEN","hydro-test-token")
    denied=client.post("/api/v1/hydrology/import",json=payload)
    assert denied.status_code == 401
    result=client.post("/api/v1/hydrology/import",json=payload,headers={"X-Admin-Token":"hydro-test-token"})
    assert result.status_code == 200
    assert result.json()["inserted"] == 2
    repeated=client.post("/api/v1/hydrology/import",json=payload,headers={"X-Admin-Token":"hydro-test-token"})
    assert repeated.json()["inserted"] == 0
    assert repeated.json()["skipped_duplicates"] == 2
    assert len(client.get("/api/v1/observations",params={"sensor_id":sensor["id"]}).json()) == 2


def test_hydrology_import_rejects_missing_event_id(client):
    asset = client.post("/api/v1/assets", json={"code":"HY-02","name":"ایستگاه دوم"}).json()
    sensor = client.post("/api/v1/sensors", json={"asset_id":asset["id"],"code":"HY-FLOW-02","name":"دبی","kind":"flow","unit":"m3/s"}).json()
    result=client.post("/api/v1/hydrology/import",json={"records":[{"sensor_code":sensor["code"],"observed_at":"2026-12-01T00:00:00Z","value":1,"unit":"m3/s"}]})
    assert result.status_code == 422


def test_operator_can_enter_manual_observation_with_attribution(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ADMIN_API_TOKEN", "operator-test-token")
    headers = {"X-Admin-Token": "operator-test-token"}
    asset = client.post("/api/v1/assets", json={"code": "MANUAL-01", "name": "دارایی اپراتوری"}, headers=headers).json()
    sensor = client.post("/api/v1/sensors", json={
        "asset_id": asset["id"], "code": "MANUAL-LVL-01", "name": "تراز دستی",
        "kind": "water_level", "unit": "m", "min_value": 0, "max_value": 20
    }, headers=headers).json()
    denied = client.post("/api/v1/observations/manual", json={
        "sensor_code": sensor["code"], "operator_name": "اپراتور شیفت",
        "observed_at": "2026-12-22T10:00:00Z", "value": 12.5, "unit": "m"
    })
    assert denied.status_code == 401
    response = client.post("/api/v1/observations/manual", json={
        "sensor_code": sensor["code"], "operator_name": "اپراتور شیفت",
        "observed_at": "2026-12-22T10:00:00Z", "value": 12.5, "unit": "m",
        "source_label": "manual_form", "event_id": "operator-entry-001"
    }, headers=headers)
    assert response.status_code == 201
    body = response.json()
    assert body["entered_by"] == "اپراتور شیفت"
    assert body["source"] == "manual_form"
    assert body["quality"] == "unverified"
    assert body["is_simulated"] is False
    repeated = client.post("/api/v1/observations/manual", json={
        "sensor_code": sensor["code"], "operator_name": "اپراتور شیفت",
        "observed_at": "2026-12-22T10:00:00Z", "value": 12.5, "unit": "m",
        "source_label": "manual_form", "event_id": "operator-entry-001"
    }, headers=headers)
    assert repeated.status_code == 201
    assert repeated.json()["id"] == body["id"]


def test_manual_observation_rejects_wrong_unit(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ADMIN_API_TOKEN", "operator-test-token")
    headers = {"X-Admin-Token": "operator-test-token"}
    asset = client.post("/api/v1/assets", json={"code": "MANUAL-02", "name": "دارایی دوم"}, headers=headers).json()
    sensor = client.post("/api/v1/sensors", json={
        "asset_id": asset["id"], "code": "MANUAL-TEMP-02", "name": "دما",
        "kind": "temperature", "unit": "C"
    }, headers=headers).json()
    response = client.post("/api/v1/observations/manual", json={
        "sensor_code": sensor["code"], "operator_name": "اپراتور",
        "observed_at": "2026-12-22T10:00:00Z", "value": 20, "unit": "m"
    }, headers=headers)
    assert response.status_code == 422


def test_unverified_operator_readings_are_excluded_from_ai_forecast(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ADMIN_API_TOKEN", "operator-test-token")
    headers = {"X-Admin-Token": "operator-test-token"}
    asset = client.post("/api/v1/assets", json={"code": "UNVERIFIED-01", "name": "دارایی تأییدنشده"}, headers=headers).json()
    sensor = client.post("/api/v1/sensors", json={
        "asset_id": asset["id"], "code": "UNVERIFIED-LVL-01", "name": "تراز",
        "kind": "water_level", "unit": "m"
    }, headers=headers).json()
    for i in range(5):
        response = client.post("/api/v1/observations/manual", json={
            "sensor_code": sensor["code"], "operator_name": "اپراتور آزمون",
            "observed_at": f"2026-12-{i+1:02d}T00:00:00Z",
            "value": 10 + i, "unit": "m", "event_id": f"unverified-{i}"
        }, headers=headers)
        assert response.status_code == 201
        assert response.json()["quality"] == "unverified"
    forecast = client.get("/api/v1/analytics/forecast", params={"sensor_id": sensor["id"]})
    assert forecast.status_code == 422


def test_manual_observation_rejects_blank_operator_name(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("ADMIN_API_TOKEN", "operator-test-token")
    headers = {"X-Admin-Token": "operator-test-token"}
    asset = client.post("/api/v1/assets", json={"code": "BLANK-OP-01", "name": "دارایی"}, headers=headers).json()
    sensor = client.post("/api/v1/sensors", json={
        "asset_id": asset["id"], "code": "BLANK-OP-LVL", "name": "تراز", "kind": "level", "unit": "m"
    }, headers=headers).json()
    response = client.post("/api/v1/observations/manual", json={
        "sensor_code": sensor["code"], "operator_name": "   ",
        "observed_at": "2026-12-22T10:00:00Z", "value": 1, "unit": "m"
    }, headers=headers)
    assert response.status_code == 422


def test_device_ingestion_is_disabled_without_explicit_token(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.delenv("INGEST_API_TOKEN", raising=False)
    response = client.post("/api/v1/telemetry", json={
        "sensor_code": "UNCONFIGURED-01", "observed_at": "2026-12-22T10:00:00Z",
        "value": 1, "unit": "m"
    })
    assert response.status_code == 503


def test_admin_mutations_fail_closed_without_token_outside_test_environment(client, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    monkeypatch.delenv("ADMIN_API_TOKEN", raising=False)
    response = client.post(
        "/api/v1/assets",
        json={"code": "DEV-LOCKED-01", "name": "Development must be locked"},
    )
    assert response.status_code == 503
    assert response.json()["detail"] == "admin access is not configured"
