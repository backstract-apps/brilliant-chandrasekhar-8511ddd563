from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ApiFeedSources(Base):
    __tablename__ = "api_feed_sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    feed_key = Column(String)
    display_name = Column(String)
    feed_url = Column(String)
    asset_type = Column(String, nullable=True)
    refresh_interval_seconds = Column(Integer)
    is_enabled = Column(Integer)
    requires_api_key = Column(Integer)
    attribution_text = Column(String, nullable=True)
    last_polled_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssetTelemetryHistory(Base):
    __tablename__ = "asset_telemetry_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tracked_asset_id = Column(Integer)
    latitude = Column(Float)
    longitude = Column(Float)
    altitude = Column(Float, nullable=True)
    heading = Column(Float, nullable=True)
    speed = Column(Float, nullable=True)
    recorded_at_dt = Column(DateTime, server_default=text_sql("now()"))


class CctvCameras(Base):
    __tablename__ = "cctv_cameras"

    id = Column(Integer, primary_key=True, autoincrement=True)
    camera_uid = Column(String)
    label = Column(String)
    country_code = Column(String)
    city = Column(String, nullable=True)
    latitude = Column(Float)
    longitude = Column(Float)
    stream_url = Column(String)
    stream_type = Column(String)
    is_active = Column(Integer)
    last_verified_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GlobeLayerConfigs(Base):
    __tablename__ = "globe_layer_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    layer_id = Column(String)
    display_name = Column(String)
    asset_type = Column(String, nullable=True)
    default_enabled = Column(Integer)
    z_index = Column(Integer)
    icon_color = Column(String, nullable=True)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NewsItems(Base):
    __tablename__ = "news_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    item_id = Column(String)
    headline = Column(String)
    summary = Column(String, nullable=True)
    source_name = Column(String)
    source_url = Column(String, nullable=True)
    category = Column(String)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    published_at_dt = Column(DateTime, server_default=text_sql("now()"))
    ingested_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OsintResults(Base):
    __tablename__ = "osint_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tool_type = Column(String)
    query_input = Column(String)
    raw_output = Column(String, nullable=True)
    parsed_records = Column(String, nullable=True)
    risk_score = Column(Integer, nullable=True)
    source_ip = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RateLimitLog(Base):
    __tablename__ = "rate_limit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    requester_ip = Column(String)
    tool_type = Column(String)
    request_count = Column(Integer)
    window_start_dt = Column(DateTime, server_default=text_sql("now()"))
    last_request_dt = Column(DateTime, server_default=text_sql("now()"))


class SessionBookmarks(Base):
    __tablename__ = "session_bookmarks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bookmark_token = Column(String)
    active_layers = Column(String)
    camera_lat = Column(Float)
    camera_lng = Column(Float)
    camera_zoom = Column(Float)
    camera_state = Column(String, nullable=True)
    selected_asset_id = Column(String, nullable=True)
    open_tool = Column(String, nullable=True)
    tool_query = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TrackedAssets(Base):
    __tablename__ = "tracked_assets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    asset_id = Column(String)
    asset_type = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    altitude = Column(Float, nullable=True)
    heading = Column(Float, nullable=True)
    speed = Column(Float, nullable=True)
    label = Column(String)
    severity = Column(String, nullable=True)
    metadata = Column(String, nullable=True)
    last_updated_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


