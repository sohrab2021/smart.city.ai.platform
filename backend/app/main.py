import os
import secrets
from datetime import date, datetime, timedelta, timezone
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import get_db
from . import models, schemas
from .analytics import detect_anomalies, linear_forecast
from . import weather as weather_provider
from .weather import WeatherProviderError

app = FastAPI(title="Smart City AI Platform API", description="Human-reviewed decision support for smart water infrastructure.", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","), allow_credentials=False, allow_methods=["GET", "POST", "PATCH"], allow_headers=["Content-Type", "X-Ingest-Token", "X-Admin-Token"])

def require_admin(x_admin_token: str | None = Header(default=None)) -> None:
    """Shared-token guard for operator mutations; production fails closed."""
    expected = os.getenv("ADMIN_API_TOKEN")
    production = os.getenv("ENVIRONMENT", "development").lower() == "production"
    if not expected:
        if production:
            raise HTTPException(503, "admin access is not configured")
        return
    if not x_admin_token or not secrets.compare_digest(x_admin_token, expected):
        raise HTTPException(401, "invalid admin token")


@app.get("/", tags=["system"])
def root():
    return {"name": "Smart City AI Platform", "focus": "Smart Water & Dams", "version": app.version, "docs": "/docs"}

@app.get("/health/live", tags=["health"])
def liveness():
    return {"status": "alive"}

@app.get("/health/ready", tags=["health"])
def readiness(db: Session = Depends(get_db)):
    try:
        db.execute(select(1))
        return {"status": "ready", "database": "reachable"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="database unavailable") from exc

@app.post("/api/v1/assets", response_model=schemas.AssetRead, status_code=201, tags=["assets"])
def create_asset(payload: schemas.AssetCreate, db: Session = Depends(get_db), _admin: None = Depends(require_admin)):
    item = models.Asset(**payload.model_dump())
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "asset code already exists") from exc
    return item

@app.get("/api/v1/assets.geojson", tags=["assets"])
def assets_geojson(db: Session = Depends(get_db)):
    assets = db.scalars(select(models.Asset).where(models.Asset.latitude.is_not(None), models.Asset.longitude.is_not(None))).all()
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [asset.longitude, asset.latitude]},
                "properties": {"id": asset.id, "code": asset.code, "name": asset.name, "asset_type": asset.asset_type, "status": asset.status},
            }
            for asset in assets
        ],
    }

@app.get("/api/v1/assets", response_model=list[schemas.AssetRead], tags=["assets"])
def list_assets(limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    return db.scalars(select(models.Asset).order_by(models.Asset.name).limit(limit)).all()

@app.post("/api/v1/sensors", response_model=schemas.SensorRead, status_code=201, tags=["sensors"])
def create_sensor(payload: schemas.SensorCreate, db: Session = Depends(get_db), _admin: None = Depends(require_admin)):
    if not db.get(models.Asset, payload.asset_id):
        raise HTTPException(404, "asset not found")
    item = models.Sensor(**payload.model_dump())
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "sensor code already exists") from exc
    return item

@app.get("/api/v1/sensors", response_model=list[schemas.SensorRead], tags=["sensors"])
def list_sensors(asset_id: int | None = None, limit: int = Query(200, ge=1, le=1000), db: Session = Depends(get_db)):
    query = select(models.Sensor).order_by(models.Sensor.name).limit(limit)
    if asset_id is not None:
        query = query.where(models.Sensor.asset_id == asset_id)
    return db.scalars(query).all()

@app.post("/api/v1/telemetry", response_model=schemas.ObservationRead, status_code=201, tags=["telemetry"])
def ingest_telemetry(payload: schemas.TelemetryIn, x_ingest_token: str | None = Header(default=None), db: Session = Depends(get_db)):
    expected = os.getenv("INGEST_API_TOKEN")
    environment = os.getenv("ENVIRONMENT", "development").lower()
    if not expected and environment != "test":
        raise HTTPException(503, "device ingestion is disabled; configure INGEST_API_TOKEN explicitly")
    if expected and (not x_ingest_token or not secrets.compare_digest(x_ingest_token, expected)):
        raise HTTPException(401, "invalid ingestion token")
    sensor = db.scalar(select(models.Sensor).where(models.Sensor.code == payload.sensor_code))
    if not sensor:
        raise HTTPException(404, "sensor not found")
    if sensor.status != "active":
        raise HTTPException(409, "sensor is not active")
    if sensor.unit != payload.unit:
        raise HTTPException(422, f"unit mismatch; expected {sensor.unit}")
    if payload.event_id:
        existing = db.scalar(select(models.Observation).where(models.Observation.external_id == payload.event_id))
        if existing:
            if existing.sensor_id != sensor.id:
                raise HTTPException(409, "event_id already belongs to another sensor")
            return existing
    observed_at = payload.observed_at
    if observed_at.tzinfo is None:
        observed_at = observed_at.replace(tzinfo=timezone.utc)
    item = models.Observation(sensor_id=sensor.id, external_id=payload.event_id, observed_at=observed_at, value=payload.value, unit=payload.unit, quality=payload.quality, source=payload.source, is_simulated=payload.is_simulated)
    db.add(item)
    sensor.last_seen_at = datetime.now(timezone.utc)
    try:
        db.flush()
        out_of_range = (sensor.min_value is not None and payload.value < sensor.min_value) or (sensor.max_value is not None and payload.value > sensor.max_value)
        if out_of_range:
            db.add(models.Alert(asset_id=sensor.asset_id, sensor_id=sensor.id, severity="warning", title=f"مقدار خارج از محدوده: {sensor.name}", description=f"دریافت {payload.value} {payload.unit}؛ محدوده مجاز {sensor.min_value} تا {sensor.max_value}.", is_simulated=payload.is_simulated))
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "duplicate telemetry event") from exc
    return item

@app.post("/api/v1/observations/manual", response_model=schemas.ObservationRead, status_code=201, tags=["telemetry"])
def create_manual_observation(
    payload: schemas.OperatorObservationIn,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    """Record a reading explicitly entered by an authenticated operator."""
    sensor = db.scalar(select(models.Sensor).where(models.Sensor.code == payload.sensor_code))
    if not sensor:
        raise HTTPException(404, "sensor not found")
    if sensor.status != "active":
        raise HTTPException(409, "sensor is not active")
    if sensor.unit != payload.unit:
        raise HTTPException(422, f"unit mismatch; expected {sensor.unit}")
    if payload.event_id:
        existing = db.scalar(select(models.Observation).where(models.Observation.external_id == payload.event_id))
        if existing:
            if existing.sensor_id != sensor.id:
                raise HTTPException(409, "event_id already belongs to another sensor")
            return existing
    observed_at = payload.observed_at
    if observed_at.tzinfo is None:
        observed_at = observed_at.replace(tzinfo=timezone.utc)
    item = models.Observation(
        sensor_id=sensor.id,
        external_id=payload.event_id,
        observed_at=observed_at,
        value=payload.value,
        unit=payload.unit,
        quality=payload.quality,
        source=payload.source_label,
        entered_by=payload.operator_name.strip(),
        is_simulated=False,
    )
    db.add(item)
    try:
        db.flush()
        out_of_range = (sensor.min_value is not None and payload.value < sensor.min_value) or (sensor.max_value is not None and payload.value > sensor.max_value)
        if out_of_range:
            db.add(models.Alert(
                asset_id=sensor.asset_id,
                sensor_id=sensor.id,
                severity="warning",
                title=f"مقدار خارج از محدوده: {sensor.name}",
                description=f"ثبت اپراتور: {payload.value} {payload.unit}؛ محدوده تعریف‌شده {sensor.min_value} تا {sensor.max_value}.",
                is_simulated=False,
            ))
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "duplicate observation event") from exc
    return item


@app.get("/api/v1/weather/forecast", tags=["weather"])
def asset_weather_forecast(
    asset_id: int,
    forecast_days: int = Query(7, ge=1, le=16),
    db: Session = Depends(get_db),
):
    """Read-only Open-Meteo weather forecast for the coordinates of an asset."""
    asset = db.get(models.Asset, asset_id)
    if not asset:
        raise HTTPException(404, "asset not found")
    if asset.latitude is None or asset.longitude is None:
        raise HTTPException(422, "asset needs WGS84 latitude and longitude")
    try:
        result = weather_provider.forecast(asset.latitude, asset.longitude, forecast_days)
    except WeatherProviderError as exc:
        raise HTTPException(502, str(exc)) from exc
    result.update({"asset_id": asset.id, "asset_code": asset.code, "asset_name": asset.name})
    return result


@app.get("/api/v1/weather/archive", tags=["weather"])
def asset_weather_archive(
    asset_id: int,
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
):
    """Read-only ERA5/ERA5-Land historical reanalysis for an asset location."""
    asset = db.get(models.Asset, asset_id)
    if not asset:
        raise HTTPException(404, "asset not found")
    if asset.latitude is None or asset.longitude is None:
        raise HTTPException(422, "asset needs WGS84 latitude and longitude")
    today = date.today()
    if start_date > end_date or end_date > today or (end_date - start_date).days > 365:
        raise HTTPException(422, "date range must be ordered, not in the future, and no longer than 366 days")
    try:
        result = weather_provider.archive(asset.latitude, asset.longitude, start_date, end_date)
    except WeatherProviderError as exc:
        raise HTTPException(502, str(exc)) from exc
    result.update({"asset_id": asset.id, "asset_code": asset.code, "asset_name": asset.name})
    return result


@app.post("/api/v1/hydrology/import", tags=["hydrology"])
def import_hydrology_observations(
    payload: schemas.TelemetryBatchIn,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    """Import operator-reviewed historical station observations with stable IDs."""
    inserted = 0
    skipped = 0
    pending_ids: dict[str, int] = {}
    new_items = []
    for record in payload.records:
        sensor = db.scalar(select(models.Sensor).where(models.Sensor.code == record.sensor_code))
        if not sensor:
            raise HTTPException(404, f"sensor not found: {record.sensor_code}")
        if sensor.status != "active":
            raise HTTPException(409, f"sensor is not active: {record.sensor_code}")
        if sensor.unit != record.unit:
            raise HTTPException(422, f"unit mismatch for {record.sensor_code}; expected {sensor.unit}")
        event_id = record.event_id
        existing_sensor_id = pending_ids.get(event_id)
        if existing_sensor_id is not None:
            if existing_sensor_id != sensor.id:
                raise HTTPException(409, "event_id reused across sensors in this batch")
            skipped += 1
            continue
        existing = db.scalar(select(models.Observation).where(models.Observation.external_id == event_id))
        if existing:
            if existing.sensor_id != sensor.id:
                raise HTTPException(409, "event_id already belongs to another sensor")
            pending_ids[event_id] = sensor.id
            skipped += 1
            continue
        observed_at = record.observed_at
        if observed_at.tzinfo is None:
            observed_at = observed_at.replace(tzinfo=timezone.utc)
        new_items.append(models.Observation(
            sensor_id=sensor.id,
            external_id=event_id,
            observed_at=observed_at,
            value=record.value,
            unit=record.unit,
            quality=record.quality,
            source=record.source,
            is_simulated=record.is_simulated,
        ))
        pending_ids[event_id] = sensor.id
    try:
        db.add_all(new_items)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "one or more event IDs conflict with existing telemetry") from exc
    inserted = len(new_items)
    return {"inserted": inserted, "skipped_duplicates": skipped, "total_received": len(payload.records), "source_policy": "caller-provided source and quality are preserved; imported values are not automatically verified"}


@app.get("/api/v1/observations", response_model=list[schemas.ObservationRead], tags=["telemetry"])
def list_observations(
    sensor_id: int | None = None,
    start_at: datetime | None = None,
    end_at: datetime | None = None,
    limit: int = Query(100, ge=1, le=2000),
    db: Session = Depends(get_db),
):
    """Read observations in a time window; timestamps without offsets are UTC."""
    if start_at and start_at.tzinfo is None:
        start_at = start_at.replace(tzinfo=timezone.utc)
    if end_at and end_at.tzinfo is None:
        end_at = end_at.replace(tzinfo=timezone.utc)
    if start_at and end_at and start_at > end_at:
        raise HTTPException(422, "start_at must be earlier than or equal to end_at")
    query = select(models.Observation)
    if sensor_id is not None:
        query = query.where(models.Observation.sensor_id == sensor_id)
    if start_at is not None:
        query = query.where(models.Observation.observed_at >= start_at)
    if end_at is not None:
        query = query.where(models.Observation.observed_at <= end_at)
    ordering = models.Observation.observed_at.asc() if start_at or end_at else models.Observation.observed_at.desc()
    return db.scalars(query.order_by(ordering).limit(limit)).all()

@app.get("/api/v1/analytics/forecast", tags=["analytics"])
def forecast_sensor(
    sensor_id: int,
    horizon_hours: int = Query(24, ge=1, le=168),
    limit: int = Query(200, ge=5, le=1000),
    include_simulated: bool = False,
    db: Session = Depends(get_db),
):
    """Explainable linear trend baseline; excludes simulated and suspect/bad data by default."""
    sensor = db.get(models.Sensor, sensor_id)
    if not sensor:
        raise HTTPException(404, "sensor not found")
    query = select(models.Observation).where(
        models.Observation.sensor_id == sensor_id,
        models.Observation.quality == "good",
    )
    if not include_simulated:
        query = query.where(models.Observation.is_simulated.is_(False))
    rows = db.scalars(query.order_by(models.Observation.observed_at.desc()).limit(limit)).all()
    rows = list(reversed(rows))
    try:
        result = linear_forecast(rows, horizon_hours=horizon_hours)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    result.update({
        "sensor_id": sensor.id,
        "sensor_code": sensor.code,
        "sensor_name": sensor.name,
        "simulated_data_included": include_simulated,
        "quality_filter": ["good", "unverified"],
    })
    return result


@app.get("/api/v1/analytics/anomalies", tags=["analytics"])
def sensor_anomalies(
    sensor_id: int,
    limit: int = Query(200, ge=8, le=1000),
    threshold: float = Query(3.5, ge=1.5, le=8.0),
    include_simulated: bool = False,
    db: Session = Depends(get_db),
):
    """Robust statistical outlier screening; excludes simulated and suspect/bad data by default."""
    sensor = db.get(models.Sensor, sensor_id)
    if not sensor:
        raise HTTPException(404, "sensor not found")
    query = select(models.Observation).where(
        models.Observation.sensor_id == sensor_id,
        models.Observation.quality == "good",
    )
    if not include_simulated:
        query = query.where(models.Observation.is_simulated.is_(False))
    rows = db.scalars(query.order_by(models.Observation.observed_at.desc()).limit(limit)).all()
    rows = list(reversed(rows))
    try:
        result = detect_anomalies(rows, threshold=threshold)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    result.update({
        "sensor_id": sensor.id,
        "sensor_code": sensor.code,
        "sensor_name": sensor.name,
        "simulated_data_included": include_simulated,
        "quality_filter": ["good", "unverified"],
    })
    return result


@app.get("/api/v1/alerts", response_model=list[schemas.AlertRead], tags=["alerts"])
def list_alerts(state: str | None = Query(None, pattern="^(open|acknowledged|resolved)$"), limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    query = select(models.Alert).order_by(models.Alert.created_at.desc()).limit(limit)
    if state:
        query = query.where(models.Alert.state == state)
    return db.scalars(query).all()

@app.patch("/api/v1/alerts/{alert_id}", response_model=schemas.AlertRead, tags=["alerts"])
def update_alert(alert_id: int, payload: schemas.AlertStateUpdate, db: Session = Depends(get_db), _admin: None = Depends(require_admin)):
    item = db.get(models.Alert, alert_id)
    if not item:
        raise HTTPException(404, "alert not found")
    item.state = payload.state
    db.commit()
    db.refresh(item)
    return item

@app.get("/api/v1/dashboard", tags=["dashboard"])
def dashboard(db: Session = Depends(get_db)):
    assets = db.scalar(select(func.count()).select_from(models.Asset)) or 0
    sensors = db.scalar(select(func.count()).select_from(models.Sensor)) or 0
    observations = db.scalar(select(func.count()).select_from(models.Observation)) or 0
    open_alerts = db.scalar(select(func.count()).select_from(models.Alert).where(models.Alert.state == "open")) or 0
    latest = db.execute(select(models.Observation, models.Sensor.name.label("sensor_name"), models.Sensor.code.label("sensor_code"), models.Asset.name.label("asset_name")).join(models.Sensor, models.Observation.sensor_id == models.Sensor.id).join(models.Asset, models.Sensor.asset_id == models.Asset.id).order_by(models.Observation.observed_at.desc()).limit(8)).all()
    simulated_count = db.scalar(select(func.count()).select_from(models.Observation).where(models.Observation.is_simulated.is_(True))) or 0
    live_count = observations - simulated_count
    data_mode = "mixed" if simulated_count and live_count else ("simulated" if simulated_count else ("live" if live_count else "empty"))
    return {"counts": {"assets": assets, "sensors": sensors, "observations": observations, "open_alerts": open_alerts}, "latest_observations": [{"id": row.Observation.id, "asset_name": row.asset_name, "sensor_name": row.sensor_name, "sensor_code": row.sensor_code, "value": row.Observation.value, "unit": row.Observation.unit, "observed_at": row.Observation.observed_at.isoformat(), "quality": row.Observation.quality, "source": row.Observation.source, "entered_by": row.Observation.entered_by, "is_simulated": row.Observation.is_simulated} for row in latest], "data_mode": data_mode}
