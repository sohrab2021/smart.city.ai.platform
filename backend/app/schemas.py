from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

class AssetCreate(BaseModel):
    code: str = Field(min_length=2, max_length=80, pattern=r"^[A-Za-z0-9._-]+$")
    name: str = Field(min_length=2, max_length=160)
    asset_type: str = Field(default="reservoir", max_length=40)
    description: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

class AssetRead(AssetCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_at: datetime

class SensorCreate(BaseModel):
    asset_id: int
    code: str = Field(min_length=2, max_length=100, pattern=r"^[A-Za-z0-9._-]+$")
    name: str = Field(min_length=2, max_length=160)
    kind: str = Field(min_length=2, max_length=50)
    unit: str = Field(min_length=1, max_length=24)
    min_value: float | None = None
    max_value: float | None = None
    @model_validator(mode="after")
    def valid_range(self):
        if self.min_value is not None and self.max_value is not None and self.min_value >= self.max_value:
            raise ValueError("min_value must be lower than max_value")
        return self

class SensorRead(SensorCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    last_seen_at: datetime | None = None

class TelemetryIn(BaseModel):
    sensor_code: str = Field(min_length=2, max_length=100)
    observed_at: datetime
    value: float
    unit: str = Field(min_length=1, max_length=24)
    quality: str = Field(default="unverified", pattern=r"^(good|suspect|bad|unverified)$")
    source: str = Field(default="device", max_length=80)
    is_simulated: bool = False
    event_id: str | None = Field(default=None, max_length=160)

class OperatorObservationIn(BaseModel):
    sensor_code: str = Field(min_length=2, max_length=100)
    operator_name: str = Field(min_length=2, max_length=120)
    observed_at: datetime
    value: float
    unit: str = Field(min_length=1, max_length=24)
    quality: str = Field(default="unverified", pattern=r"^(good|suspect|bad|unverified)$")
    source_label: str = Field(default="operator_manual", min_length=2, max_length=80)
    event_id: str | None = Field(default=None, max_length=160)

    @field_validator("operator_name")
    @classmethod
    def non_blank_operator_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("operator_name must not be blank")
        return value

class TelemetryBatchIn(BaseModel):
    records: list[TelemetryIn] = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def require_idempotency_keys(self):
        if any(not (item.event_id and item.event_id.strip()) for item in self.records):
            raise ValueError("every imported record must include a stable event_id")
        return self

class ObservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sensor_id: int
    external_id: str | None
    observed_at: datetime
    received_at: datetime
    value: float
    unit: str
    quality: str
    source: str
    entered_by: str | None = None
    is_simulated: bool

class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    asset_id: int
    sensor_id: int | None
    severity: str
    title: str
    description: str
    state: str
    is_simulated: bool
    created_at: datetime

class AlertStateUpdate(BaseModel):
    state: str = Field(pattern=r"^(open|acknowledged|resolved)$")