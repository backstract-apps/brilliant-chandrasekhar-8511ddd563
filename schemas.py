from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ApiFeedSources(BaseModel):
    feed_key: str
    display_name: str
    feed_url: str
    asset_type: Optional[str]=None
    refresh_interval_seconds: int
    is_enabled: int
    requires_api_key: int
    attribution_text: Optional[str]=None
    last_polled_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadApiFeedSources(BaseModel):
    feed_key: str
    display_name: str
    feed_url: str
    asset_type: Optional[str]=None
    refresh_interval_seconds: int
    is_enabled: int
    requires_api_key: int
    attribution_text: Optional[str]=None
    last_polled_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssetTelemetryHistory(BaseModel):
    tracked_asset_id: int
    latitude: float
    longitude: float
    altitude: Optional[float]=None
    heading: Optional[float]=None
    speed: Optional[float]=None
    recorded_at_dt: Any


class ReadAssetTelemetryHistory(BaseModel):
    tracked_asset_id: int
    latitude: float
    longitude: float
    altitude: Optional[float]=None
    heading: Optional[float]=None
    speed: Optional[float]=None
    recorded_at_dt: Any
    class Config:
        from_attributes = True


class CctvCameras(BaseModel):
    camera_uid: str
    label: str
    country_code: str
    city: Optional[str]=None
    latitude: float
    longitude: float
    stream_url: str
    stream_type: str
    is_active: int
    last_verified_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCctvCameras(BaseModel):
    camera_uid: str
    label: str
    country_code: str
    city: Optional[str]=None
    latitude: float
    longitude: float
    stream_url: str
    stream_type: str
    is_active: int
    last_verified_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GlobeLayerConfigs(BaseModel):
    layer_id: str
    display_name: str
    asset_type: Optional[str]=None
    default_enabled: int
    z_index: int
    icon_color: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGlobeLayerConfigs(BaseModel):
    layer_id: str
    display_name: str
    asset_type: Optional[str]=None
    default_enabled: int
    z_index: int
    icon_color: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NewsItems(BaseModel):
    item_id: str
    headline: str
    summary: Optional[str]=None
    source_name: str
    source_url: Optional[str]=None
    category: str
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    published_at_dt: Any
    ingested_at_dt: Optional[Any]=None


class ReadNewsItems(BaseModel):
    item_id: str
    headline: str
    summary: Optional[str]=None
    source_name: str
    source_url: Optional[str]=None
    category: str
    latitude: Optional[float]=None
    longitude: Optional[float]=None
    published_at_dt: Any
    ingested_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OsintResults(BaseModel):
    tool_type: str
    query_input: str
    raw_output: Optional[str]=None
    parsed_records: Optional[str]=None
    risk_score: Optional[Union[int, float]]=None
    source_ip: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadOsintResults(BaseModel):
    tool_type: str
    query_input: str
    raw_output: Optional[str]=None
    parsed_records: Optional[str]=None
    risk_score: Optional[Union[int, float]]=None
    source_ip: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RateLimitLog(BaseModel):
    requester_ip: str
    tool_type: str
    request_count: int
    window_start_dt: Any
    last_request_dt: Any


class ReadRateLimitLog(BaseModel):
    requester_ip: str
    tool_type: str
    request_count: int
    window_start_dt: Any
    last_request_dt: Any
    class Config:
        from_attributes = True


class SessionBookmarks(BaseModel):
    bookmark_token: str
    active_layers: str
    camera_lat: float
    camera_lng: float
    camera_zoom: float
    camera_state: Optional[str]=None
    selected_asset_id: Optional[str]=None
    open_tool: Optional[str]=None
    tool_query: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSessionBookmarks(BaseModel):
    bookmark_token: str
    active_layers: str
    camera_lat: float
    camera_lng: float
    camera_zoom: float
    camera_state: Optional[str]=None
    selected_asset_id: Optional[str]=None
    open_tool: Optional[str]=None
    tool_query: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TrackedAssets(BaseModel):
    asset_id: str
    asset_type: str
    latitude: float
    longitude: float
    altitude: Optional[float]=None
    heading: Optional[float]=None
    speed: Optional[float]=None
    label: str
    severity: Optional[str]=None
    metadata: Optional[str]=None
    last_updated_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadTrackedAssets(BaseModel):
    asset_id: str
    asset_type: str
    latitude: float
    longitude: float
    altitude: Optional[float]=None
    heading: Optional[float]=None
    speed: Optional[float]=None
    label: str
    severity: Optional[str]=None
    metadata: Optional[str]=None
    last_updated_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostOsintResults(BaseModel):
    tool_type: str = Field(..., max_length=50)
    query_input: str = Field(..., max_length=255)
    raw_output: Optional[str]=None
    parsed_records: Optional[str]=None
    risk_score: Optional[int]=None
    source_ip: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOsintResultsId(BaseModel):
    id: str = Field(..., max_length=100)
    tool_type: str = Field(..., max_length=50)
    query_input: str = Field(..., max_length=255)
    raw_output: Optional[str]=None
    parsed_records: Optional[str]=None
    risk_score: Optional[int]=None
    source_ip: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTrackedAssets(BaseModel):
    asset_id: str = Field(..., max_length=100)
    asset_type: str = Field(..., max_length=50)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    altitude: Optional[Any]=None
    heading: Optional[Any]=None
    speed: Optional[Any]=None
    label: str = Field(..., max_length=255)
    severity: Optional[str]=None
    metadata: Optional[str]=None
    last_updated_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTrackedAssetsId(BaseModel):
    id: str = Field(..., max_length=100)
    asset_id: str = Field(..., max_length=100)
    asset_type: str = Field(..., max_length=50)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    altitude: Optional[Any]=None
    heading: Optional[Any]=None
    speed: Optional[Any]=None
    label: str = Field(..., max_length=255)
    severity: Optional[str]=None
    metadata: Optional[str]=None
    last_updated_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCctvCameras(BaseModel):
    camera_uid: str = Field(..., max_length=100)
    label: str = Field(..., max_length=255)
    country_code: str = Field(..., max_length=3)
    city: Optional[str]=None
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    stream_url: str = Field(..., max_length=2048)
    stream_type: str = Field(..., max_length=30)
    is_active: Union[int, float] = Field(...)
    last_verified_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCctvCamerasId(BaseModel):
    id: str = Field(..., max_length=100)
    camera_uid: str = Field(..., max_length=100)
    label: str = Field(..., max_length=255)
    country_code: str = Field(..., max_length=3)
    city: Optional[str]=None
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    stream_url: str = Field(..., max_length=2048)
    stream_type: str = Field(..., max_length=30)
    is_active: Union[int, float] = Field(...)
    last_verified_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionBookmarks(BaseModel):
    bookmark_token: str = Field(..., max_length=255)
    active_layers: str = Field(..., max_length=100)
    camera_lat: Any = Field(...)
    camera_lng: Any = Field(...)
    camera_zoom: Any = Field(...)
    camera_state: Optional[str]=None
    selected_asset_id: Optional[str]=None
    open_tool: Optional[str]=None
    tool_query: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionBookmarksId(BaseModel):
    id: str = Field(..., max_length=100)
    bookmark_token: str = Field(..., max_length=255)
    active_layers: str = Field(..., max_length=100)
    camera_lat: Any = Field(...)
    camera_lng: Any = Field(...)
    camera_zoom: Any = Field(...)
    camera_state: Optional[str]=None
    selected_asset_id: Optional[str]=None
    open_tool: Optional[str]=None
    tool_query: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGlobeLayerConfigs(BaseModel):
    layer_id: str = Field(..., max_length=100)
    display_name: str = Field(..., max_length=255)
    asset_type: Optional[str]=None
    default_enabled: Union[int, float] = Field(...)
    z_index: Union[int, float] = Field(...)
    icon_color: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGlobeLayerConfigsId(BaseModel):
    id: str = Field(..., max_length=100)
    layer_id: str = Field(..., max_length=100)
    display_name: str = Field(..., max_length=255)
    asset_type: Optional[str]=None
    default_enabled: Union[int, float] = Field(...)
    z_index: Union[int, float] = Field(...)
    icon_color: Optional[str]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNewsItems(BaseModel):
    item_id: str = Field(..., max_length=100)
    headline: str = Field(..., max_length=500)
    summary: Optional[str]=None
    source_name: str = Field(..., max_length=100)
    source_url: Optional[str]=None
    category: str = Field(..., max_length=50)
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    published_at_dt: str = Field(..., max_length=100)
    ingested_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNewsItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    item_id: str = Field(..., max_length=100)
    headline: str = Field(..., max_length=500)
    summary: Optional[str]=None
    source_name: str = Field(..., max_length=100)
    source_url: Optional[str]=None
    category: str = Field(..., max_length=50)
    latitude: Optional[Any]=None
    longitude: Optional[Any]=None
    published_at_dt: str = Field(..., max_length=100)
    ingested_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssetTelemetryHistory(BaseModel):
    tracked_asset_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    altitude: Optional[Any]=None
    heading: Optional[Any]=None
    speed: Optional[Any]=None
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutAssetTelemetryHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    tracked_asset_id: Union[int, float] = Field(...)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    altitude: Optional[Any]=None
    heading: Optional[Any]=None
    speed: Optional[Any]=None
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostRateLimitLog(BaseModel):
    requester_ip: str = Field(..., max_length=45)
    tool_type: str = Field(..., max_length=50)
    request_count: Union[int, float] = Field(...)
    window_start_dt: str = Field(..., max_length=100)
    last_request_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutRateLimitLogId(BaseModel):
    id: str = Field(..., max_length=100)
    requester_ip: str = Field(..., max_length=45)
    tool_type: str = Field(..., max_length=50)
    request_count: Union[int, float] = Field(...)
    window_start_dt: str = Field(..., max_length=100)
    last_request_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostApiFeedSources(BaseModel):
    feed_key: str = Field(..., max_length=100)
    display_name: str = Field(..., max_length=255)
    feed_url: str = Field(..., max_length=2048)
    asset_type: Optional[str]=None
    refresh_interval_seconds: Union[int, float] = Field(...)
    is_enabled: Union[int, float] = Field(...)
    requires_api_key: Union[int, float] = Field(...)
    attribution_text: Optional[str]=None
    last_polled_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutApiFeedSourcesId(BaseModel):
    id: str = Field(..., max_length=100)
    feed_key: str = Field(..., max_length=100)
    display_name: str = Field(..., max_length=255)
    feed_url: str = Field(..., max_length=2048)
    asset_type: Optional[str]=None
    refresh_interval_seconds: Union[int, float] = Field(...)
    is_enabled: Union[int, float] = Field(...)
    requires_api_key: Union[int, float] = Field(...)
    attribution_text: Optional[str]=None
    last_polled_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetOsintResultsIdQueryParams(BaseModel):
    """Query parameter validation for get_osint_results_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOsintResultsIdQueryParams(BaseModel):
    """Query parameter validation for delete_osint_results_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTrackedAssetsIdQueryParams(BaseModel):
    """Query parameter validation for get_tracked_assets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTrackedAssetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tracked_assets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCctvCamerasIdQueryParams(BaseModel):
    """Query parameter validation for get_cctv_cameras_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCctvCamerasIdQueryParams(BaseModel):
    """Query parameter validation for delete_cctv_cameras_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for get_session_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionBookmarksIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_bookmarks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGlobeLayerConfigsIdQueryParams(BaseModel):
    """Query parameter validation for get_globe_layer_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGlobeLayerConfigsIdQueryParams(BaseModel):
    """Query parameter validation for delete_globe_layer_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNewsItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_news_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNewsItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_news_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssetTelemetryHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_asset_telemetry_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssetTelemetryHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_asset_telemetry_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRateLimitLogIdQueryParams(BaseModel):
    """Query parameter validation for get_rate_limit_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRateLimitLogIdQueryParams(BaseModel):
    """Query parameter validation for delete_rate_limit_log_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetApiFeedSourcesIdQueryParams(BaseModel):
    """Query parameter validation for get_api_feed_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteApiFeedSourcesIdQueryParams(BaseModel):
    """Query parameter validation for delete_api_feed_sources_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
