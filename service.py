from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_globe_layer_configs(
    request: Request,
    db: Session,
):

    query = db.query(models.GlobeLayerConfigs)

    globe_layer_configs_all = query.all()
    globe_layer_configs_all = (
        [new_data.to_dict() for new_data in globe_layer_configs_all]
        if globe_layer_configs_all
        else globe_layer_configs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"globe_layer_configs_all": globe_layer_configs_all},
    }
    return res


async def get_news_items(
    request: Request,
    db: Session,
):

    query = db.query(models.NewsItems)

    news_items_all = query.all()
    news_items_all = (
        [new_data.to_dict() for new_data in news_items_all]
        if news_items_all
        else news_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_items_all": news_items_all},
    }
    return res


async def get_asset_telemetry_history(
    request: Request,
    db: Session,
):

    query = db.query(models.AssetTelemetryHistory)

    asset_telemetry_history_all = query.all()
    asset_telemetry_history_all = (
        [new_data.to_dict() for new_data in asset_telemetry_history_all]
        if asset_telemetry_history_all
        else asset_telemetry_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_telemetry_history_all": asset_telemetry_history_all},
    }
    return res


async def get_api_feed_sources(
    request: Request,
    db: Session,
):

    query = db.query(models.ApiFeedSources)

    api_feed_sources_all = query.all()
    api_feed_sources_all = (
        [new_data.to_dict() for new_data in api_feed_sources_all]
        if api_feed_sources_all
        else api_feed_sources_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_feed_sources_all": api_feed_sources_all},
    }
    return res


async def get_rate_limit_log(
    request: Request,
    db: Session,
):

    query = db.query(models.RateLimitLog)

    rate_limit_log_all = query.all()
    rate_limit_log_all = (
        [new_data.to_dict() for new_data in rate_limit_log_all]
        if rate_limit_log_all
        else rate_limit_log_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_limit_log_all": rate_limit_log_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """numRLDe8Hu6xFGAZjrjYUEz-T_Ieg2J26UOsRWBiaLw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_osint_results(
    request: Request,
    db: Session,
):

    query = db.query(models.OsintResults)

    osint_results_all = query.all()
    osint_results_all = (
        [new_data.to_dict() for new_data in osint_results_all]
        if osint_results_all
        else osint_results_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"osint_results_all": osint_results_all},
    }
    return res


async def get_tracked_assets(
    request: Request,
    db: Session,
):

    query = db.query(models.TrackedAssets)

    tracked_assets_all = query.all()
    tracked_assets_all = (
        [new_data.to_dict() for new_data in tracked_assets_all]
        if tracked_assets_all
        else tracked_assets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracked_assets_all": tracked_assets_all},
    }
    return res


async def get_session_bookmarks(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionBookmarks)

    session_bookmarks_all = query.all()
    session_bookmarks_all = (
        [new_data.to_dict() for new_data in session_bookmarks_all]
        if session_bookmarks_all
        else session_bookmarks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_bookmarks_all": session_bookmarks_all},
    }
    return res


async def get_osint_results_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OsintResults)
    query = query.filter(and_(models.OsintResults.id == id))

    osint_results_one = query.first()

    osint_results_one = (
        (
            osint_results_one.to_dict()
            if hasattr(osint_results_one, "to_dict")
            else vars(osint_results_one)
        )
        if osint_results_one
        else osint_results_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"osint_results_one": osint_results_one},
    }
    return res


async def post_osint_results(
    request: Request,
    db: Session,
    raw_data: schemas.PostOsintResults,
):
    tool_type: str = raw_data.tool_type
    query_input: str = raw_data.query_input
    raw_output: str = raw_data.raw_output
    parsed_records: str = raw_data.parsed_records
    risk_score: Union[int, float] = raw_data.risk_score
    source_ip: str = raw_data.source_ip
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "source_ip": source_ip,
        "tool_type": tool_type,
        "raw_output": raw_output,
        "risk_score": risk_score,
        "query_input": query_input,
        "created_at_dt": created_at_dt,
        "parsed_records": parsed_records,
    }
    new_osint_results = models.OsintResults(**record_to_be_added)
    db.add(new_osint_results)
    db.commit()
    db.refresh(new_osint_results)
    osint_results_inserted_record = new_osint_results.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"osint_results_inserted_record": osint_results_inserted_record},
    }
    return res


async def put_osint_results_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOsintResultsId,
):
    id: str = raw_data.id
    tool_type: str = raw_data.tool_type
    query_input: str = raw_data.query_input
    raw_output: str = raw_data.raw_output
    parsed_records: str = raw_data.parsed_records
    risk_score: Union[int, float] = raw_data.risk_score
    source_ip: str = raw_data.source_ip
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OsintResults)
    query = query.filter(and_(models.OsintResults.id == id))
    osint_results_edited_record = query.first()

    if osint_results_edited_record:
        for key, value in {
            "id": id,
            "source_ip": source_ip,
            "tool_type": tool_type,
            "raw_output": raw_output,
            "risk_score": risk_score,
            "query_input": query_input,
            "created_at_dt": created_at_dt,
            "parsed_records": parsed_records,
        }.items():
            setattr(osint_results_edited_record, key, value)

        db.commit()

        db.refresh(osint_results_edited_record)

        osint_results_edited_record = (
            osint_results_edited_record.to_dict()
            if hasattr(osint_results_edited_record, "to_dict")
            else vars(osint_results_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"osint_results_edited_record": osint_results_edited_record},
    }
    return res


async def delete_osint_results_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OsintResults)
    query = query.filter(and_(models.OsintResults.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        osint_results_deleted = record_to_delete.to_dict()
    else:
        osint_results_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"osint_results_deleted": osint_results_deleted},
    }
    return res


async def get_tracked_assets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrackedAssets)
    query = query.filter(and_(models.TrackedAssets.id == id))

    tracked_assets_one = query.first()

    tracked_assets_one = (
        (
            tracked_assets_one.to_dict()
            if hasattr(tracked_assets_one, "to_dict")
            else vars(tracked_assets_one)
        )
        if tracked_assets_one
        else tracked_assets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracked_assets_one": tracked_assets_one},
    }
    return res


async def post_tracked_assets(
    request: Request,
    db: Session,
    raw_data: schemas.PostTrackedAssets,
):
    asset_id: str = raw_data.asset_id
    asset_type: str = raw_data.asset_type
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    altitude: float = raw_data.altitude
    heading: float = raw_data.heading
    speed: float = raw_data.speed
    label: str = raw_data.label
    severity: str = raw_data.severity
    metadata: str = raw_data.metadata
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "speed": speed,
        "heading": heading,
        "altitude": altitude,
        "asset_id": asset_id,
        "latitude": latitude,
        "metadata": metadata,
        "severity": severity,
        "longitude": longitude,
        "asset_type": asset_type,
        "created_at_dt": created_at_dt,
        "last_updated_dt": last_updated_dt,
    }
    new_tracked_assets = models.TrackedAssets(**record_to_be_added)
    db.add(new_tracked_assets)
    db.commit()
    db.refresh(new_tracked_assets)
    tracked_assets_inserted_record = new_tracked_assets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracked_assets_inserted_record": tracked_assets_inserted_record},
    }
    return res


async def put_tracked_assets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTrackedAssetsId,
):
    id: str = raw_data.id
    asset_id: str = raw_data.asset_id
    asset_type: str = raw_data.asset_type
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    altitude: float = raw_data.altitude
    heading: float = raw_data.heading
    speed: float = raw_data.speed
    label: str = raw_data.label
    severity: str = raw_data.severity
    metadata: str = raw_data.metadata
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TrackedAssets)
    query = query.filter(and_(models.TrackedAssets.id == id))
    tracked_assets_edited_record = query.first()

    if tracked_assets_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "speed": speed,
            "heading": heading,
            "altitude": altitude,
            "asset_id": asset_id,
            "latitude": latitude,
            "metadata": metadata,
            "severity": severity,
            "longitude": longitude,
            "asset_type": asset_type,
            "created_at_dt": created_at_dt,
            "last_updated_dt": last_updated_dt,
        }.items():
            setattr(tracked_assets_edited_record, key, value)

        db.commit()

        db.refresh(tracked_assets_edited_record)

        tracked_assets_edited_record = (
            tracked_assets_edited_record.to_dict()
            if hasattr(tracked_assets_edited_record, "to_dict")
            else vars(tracked_assets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracked_assets_edited_record": tracked_assets_edited_record},
    }
    return res


async def delete_tracked_assets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TrackedAssets)
    query = query.filter(and_(models.TrackedAssets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tracked_assets_deleted = record_to_delete.to_dict()
    else:
        tracked_assets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracked_assets_deleted": tracked_assets_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJub19ob21vX21vbW9AeW9wbWFpbC5jb20iLCAidXNlcl9pZCI6ICI5OWM0YjgyYzk3OWE0YTM2OWRjYjc3NjY2NzZkZWEwNyIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICI5OWM0YjgyYzk3OWE0YTM2OWRjYjc3NjY2NzZkZWEwNyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDcyNjczOCwgImV4cGlyeV90aW1lIjogMTc4MDcyNjczOH02myFqlRYIgwxoADMPTaCV7pTKims3XQZ3Hd-XKo7dH_M62Sa7T_p5S_JhpKvnjsydl0rU9wOC8UIj1AtRfhEG",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_9317bdd869ed4e669d020331d635a132",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_cctv_cameras(
    request: Request,
    db: Session,
):

    query = db.query(models.CctvCameras)

    cctv_cameras_all = query.all()
    cctv_cameras_all = (
        [new_data.to_dict() for new_data in cctv_cameras_all]
        if cctv_cameras_all
        else cctv_cameras_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cctv_cameras_all": cctv_cameras_all},
    }
    return res


async def get_cctv_cameras_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CctvCameras)
    query = query.filter(and_(models.CctvCameras.id == id))

    cctv_cameras_one = query.first()

    cctv_cameras_one = (
        (
            cctv_cameras_one.to_dict()
            if hasattr(cctv_cameras_one, "to_dict")
            else vars(cctv_cameras_one)
        )
        if cctv_cameras_one
        else cctv_cameras_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cctv_cameras_one": cctv_cameras_one},
    }
    return res


async def post_cctv_cameras(
    request: Request,
    db: Session,
    raw_data: schemas.PostCctvCameras,
):
    camera_uid: str = raw_data.camera_uid
    label: str = raw_data.label
    country_code: str = raw_data.country_code
    city: str = raw_data.city
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    stream_url: str = raw_data.stream_url
    stream_type: str = raw_data.stream_type
    is_active: Union[int, float] = raw_data.is_active
    last_verified_dt: str = convert_to_datetime(raw_data.last_verified_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "city": city,
        "label": label,
        "latitude": latitude,
        "is_active": is_active,
        "longitude": longitude,
        "camera_uid": camera_uid,
        "stream_url": stream_url,
        "stream_type": stream_type,
        "country_code": country_code,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "last_verified_dt": last_verified_dt,
    }
    new_cctv_cameras = models.CctvCameras(**record_to_be_added)
    db.add(new_cctv_cameras)
    db.commit()
    db.refresh(new_cctv_cameras)
    cctv_cameras_inserted_record = new_cctv_cameras.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cctv_cameras_inserted_record": cctv_cameras_inserted_record},
    }
    return res


async def put_cctv_cameras_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCctvCamerasId,
):
    id: str = raw_data.id
    camera_uid: str = raw_data.camera_uid
    label: str = raw_data.label
    country_code: str = raw_data.country_code
    city: str = raw_data.city
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    stream_url: str = raw_data.stream_url
    stream_type: str = raw_data.stream_type
    is_active: Union[int, float] = raw_data.is_active
    last_verified_dt: str = convert_to_datetime(raw_data.last_verified_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CctvCameras)
    query = query.filter(and_(models.CctvCameras.id == id))
    cctv_cameras_edited_record = query.first()

    if cctv_cameras_edited_record:
        for key, value in {
            "id": id,
            "city": city,
            "label": label,
            "latitude": latitude,
            "is_active": is_active,
            "longitude": longitude,
            "camera_uid": camera_uid,
            "stream_url": stream_url,
            "stream_type": stream_type,
            "country_code": country_code,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "last_verified_dt": last_verified_dt,
        }.items():
            setattr(cctv_cameras_edited_record, key, value)

        db.commit()

        db.refresh(cctv_cameras_edited_record)

        cctv_cameras_edited_record = (
            cctv_cameras_edited_record.to_dict()
            if hasattr(cctv_cameras_edited_record, "to_dict")
            else vars(cctv_cameras_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cctv_cameras_edited_record": cctv_cameras_edited_record},
    }
    return res


async def delete_cctv_cameras_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CctvCameras)
    query = query.filter(and_(models.CctvCameras.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cctv_cameras_deleted = record_to_delete.to_dict()
    else:
        cctv_cameras_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cctv_cameras_deleted": cctv_cameras_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """numRLDe8Hu6xFGAZjrjYUEz-T_Ieg2J26UOsRWBiaLw=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_session_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionBookmarks)
    query = query.filter(and_(models.SessionBookmarks.id == id))

    session_bookmarks_one = query.first()

    session_bookmarks_one = (
        (
            session_bookmarks_one.to_dict()
            if hasattr(session_bookmarks_one, "to_dict")
            else vars(session_bookmarks_one)
        )
        if session_bookmarks_one
        else session_bookmarks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_bookmarks_one": session_bookmarks_one},
    }
    return res


async def post_session_bookmarks(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionBookmarks,
):
    bookmark_token: str = raw_data.bookmark_token
    active_layers: str = raw_data.active_layers
    camera_lat: float = raw_data.camera_lat
    camera_lng: float = raw_data.camera_lng
    camera_zoom: float = raw_data.camera_zoom
    camera_state: str = raw_data.camera_state
    selected_asset_id: str = raw_data.selected_asset_id
    open_tool: str = raw_data.open_tool
    tool_query: str = raw_data.tool_query
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "open_tool": open_tool,
        "camera_lat": camera_lat,
        "camera_lng": camera_lng,
        "tool_query": tool_query,
        "camera_zoom": camera_zoom,
        "camera_state": camera_state,
        "active_layers": active_layers,
        "created_at_dt": created_at_dt,
        "bookmark_token": bookmark_token,
        "selected_asset_id": selected_asset_id,
    }
    new_session_bookmarks = models.SessionBookmarks(**record_to_be_added)
    db.add(new_session_bookmarks)
    db.commit()
    db.refresh(new_session_bookmarks)
    session_bookmarks_inserted_record = new_session_bookmarks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "session_bookmarks_inserted_record": session_bookmarks_inserted_record
        },
    }
    return res


async def put_session_bookmarks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionBookmarksId,
):
    id: str = raw_data.id
    bookmark_token: str = raw_data.bookmark_token
    active_layers: str = raw_data.active_layers
    camera_lat: float = raw_data.camera_lat
    camera_lng: float = raw_data.camera_lng
    camera_zoom: float = raw_data.camera_zoom
    camera_state: str = raw_data.camera_state
    selected_asset_id: str = raw_data.selected_asset_id
    open_tool: str = raw_data.open_tool
    tool_query: str = raw_data.tool_query
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SessionBookmarks)
    query = query.filter(and_(models.SessionBookmarks.id == id))
    session_bookmarks_edited_record = query.first()

    if session_bookmarks_edited_record:
        for key, value in {
            "id": id,
            "open_tool": open_tool,
            "camera_lat": camera_lat,
            "camera_lng": camera_lng,
            "tool_query": tool_query,
            "camera_zoom": camera_zoom,
            "camera_state": camera_state,
            "active_layers": active_layers,
            "created_at_dt": created_at_dt,
            "bookmark_token": bookmark_token,
            "selected_asset_id": selected_asset_id,
        }.items():
            setattr(session_bookmarks_edited_record, key, value)

        db.commit()

        db.refresh(session_bookmarks_edited_record)

        session_bookmarks_edited_record = (
            session_bookmarks_edited_record.to_dict()
            if hasattr(session_bookmarks_edited_record, "to_dict")
            else vars(session_bookmarks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_bookmarks_edited_record": session_bookmarks_edited_record},
    }
    return res


async def delete_session_bookmarks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionBookmarks)
    query = query.filter(and_(models.SessionBookmarks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_bookmarks_deleted = record_to_delete.to_dict()
    else:
        session_bookmarks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_bookmarks_deleted": session_bookmarks_deleted},
    }
    return res


async def get_globe_layer_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GlobeLayerConfigs)
    query = query.filter(and_(models.GlobeLayerConfigs.id == id))

    globe_layer_configs_one = query.first()

    globe_layer_configs_one = (
        (
            globe_layer_configs_one.to_dict()
            if hasattr(globe_layer_configs_one, "to_dict")
            else vars(globe_layer_configs_one)
        )
        if globe_layer_configs_one
        else globe_layer_configs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"globe_layer_configs_one": globe_layer_configs_one},
    }
    return res


async def post_globe_layer_configs(
    request: Request,
    db: Session,
    raw_data: schemas.PostGlobeLayerConfigs,
):
    layer_id: str = raw_data.layer_id
    display_name: str = raw_data.display_name
    asset_type: str = raw_data.asset_type
    default_enabled: Union[int, float] = raw_data.default_enabled
    z_index: Union[int, float] = raw_data.z_index
    icon_color: str = raw_data.icon_color
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "z_index": z_index,
        "layer_id": layer_id,
        "asset_type": asset_type,
        "icon_color": icon_color,
        "description": description,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "default_enabled": default_enabled,
    }
    new_globe_layer_configs = models.GlobeLayerConfigs(**record_to_be_added)
    db.add(new_globe_layer_configs)
    db.commit()
    db.refresh(new_globe_layer_configs)
    globe_layer_configs_inserted_record = new_globe_layer_configs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "globe_layer_configs_inserted_record": globe_layer_configs_inserted_record
        },
    }
    return res


async def put_globe_layer_configs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGlobeLayerConfigsId,
):
    id: str = raw_data.id
    layer_id: str = raw_data.layer_id
    display_name: str = raw_data.display_name
    asset_type: str = raw_data.asset_type
    default_enabled: Union[int, float] = raw_data.default_enabled
    z_index: Union[int, float] = raw_data.z_index
    icon_color: str = raw_data.icon_color
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.GlobeLayerConfigs)
    query = query.filter(and_(models.GlobeLayerConfigs.id == id))
    globe_layer_configs_edited_record = query.first()

    if globe_layer_configs_edited_record:
        for key, value in {
            "id": id,
            "z_index": z_index,
            "layer_id": layer_id,
            "asset_type": asset_type,
            "icon_color": icon_color,
            "description": description,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "default_enabled": default_enabled,
        }.items():
            setattr(globe_layer_configs_edited_record, key, value)

        db.commit()

        db.refresh(globe_layer_configs_edited_record)

        globe_layer_configs_edited_record = (
            globe_layer_configs_edited_record.to_dict()
            if hasattr(globe_layer_configs_edited_record, "to_dict")
            else vars(globe_layer_configs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "globe_layer_configs_edited_record": globe_layer_configs_edited_record
        },
    }
    return res


async def delete_globe_layer_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GlobeLayerConfigs)
    query = query.filter(and_(models.GlobeLayerConfigs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        globe_layer_configs_deleted = record_to_delete.to_dict()
    else:
        globe_layer_configs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"globe_layer_configs_deleted": globe_layer_configs_deleted},
    }
    return res


async def get_news_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsItems)
    query = query.filter(and_(models.NewsItems.id == id))

    news_items_one = query.first()

    news_items_one = (
        (
            news_items_one.to_dict()
            if hasattr(news_items_one, "to_dict")
            else vars(news_items_one)
        )
        if news_items_one
        else news_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_items_one": news_items_one},
    }
    return res


async def post_news_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostNewsItems,
):
    item_id: str = raw_data.item_id
    headline: str = raw_data.headline
    summary: str = raw_data.summary
    source_name: str = raw_data.source_name
    source_url: str = raw_data.source_url
    category: str = raw_data.category
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    ingested_at_dt: str = convert_to_datetime(raw_data.ingested_at_dt)

    record_to_be_added = {
        "item_id": item_id,
        "summary": summary,
        "category": category,
        "headline": headline,
        "latitude": latitude,
        "longitude": longitude,
        "source_url": source_url,
        "source_name": source_name,
        "ingested_at_dt": ingested_at_dt,
        "published_at_dt": published_at_dt,
    }
    new_news_items = models.NewsItems(**record_to_be_added)
    db.add(new_news_items)
    db.commit()
    db.refresh(new_news_items)
    news_items_inserted_record = new_news_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_items_inserted_record": news_items_inserted_record},
    }
    return res


async def put_news_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNewsItemsId,
):
    id: str = raw_data.id
    item_id: str = raw_data.item_id
    headline: str = raw_data.headline
    summary: str = raw_data.summary
    source_name: str = raw_data.source_name
    source_url: str = raw_data.source_url
    category: str = raw_data.category
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    ingested_at_dt: str = convert_to_datetime(raw_data.ingested_at_dt)

    query = db.query(models.NewsItems)
    query = query.filter(and_(models.NewsItems.id == id))
    news_items_edited_record = query.first()

    if news_items_edited_record:
        for key, value in {
            "id": id,
            "item_id": item_id,
            "summary": summary,
            "category": category,
            "headline": headline,
            "latitude": latitude,
            "longitude": longitude,
            "source_url": source_url,
            "source_name": source_name,
            "ingested_at_dt": ingested_at_dt,
            "published_at_dt": published_at_dt,
        }.items():
            setattr(news_items_edited_record, key, value)

        db.commit()

        db.refresh(news_items_edited_record)

        news_items_edited_record = (
            news_items_edited_record.to_dict()
            if hasattr(news_items_edited_record, "to_dict")
            else vars(news_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_items_edited_record": news_items_edited_record},
    }
    return res


async def delete_news_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NewsItems)
    query = query.filter(and_(models.NewsItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        news_items_deleted = record_to_delete.to_dict()
    else:
        news_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"news_items_deleted": news_items_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_asset_telemetry_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetTelemetryHistory)
    query = query.filter(and_(models.AssetTelemetryHistory.id == id))

    asset_telemetry_history_one = query.first()

    asset_telemetry_history_one = (
        (
            asset_telemetry_history_one.to_dict()
            if hasattr(asset_telemetry_history_one, "to_dict")
            else vars(asset_telemetry_history_one)
        )
        if asset_telemetry_history_one
        else asset_telemetry_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_telemetry_history_one": asset_telemetry_history_one},
    }
    return res


async def post_asset_telemetry_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssetTelemetryHistory,
):
    tracked_asset_id: Union[int, float] = raw_data.tracked_asset_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    altitude: float = raw_data.altitude
    heading: float = raw_data.heading
    speed: float = raw_data.speed
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "speed": speed,
        "heading": heading,
        "altitude": altitude,
        "latitude": latitude,
        "longitude": longitude,
        "recorded_at_dt": recorded_at_dt,
        "tracked_asset_id": tracked_asset_id,
    }
    new_asset_telemetry_history = models.AssetTelemetryHistory(**record_to_be_added)
    db.add(new_asset_telemetry_history)
    db.commit()
    db.refresh(new_asset_telemetry_history)
    asset_telemetry_history_inserted_record = new_asset_telemetry_history.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "asset_telemetry_history_inserted_record": asset_telemetry_history_inserted_record
        },
    }
    return res


async def put_asset_telemetry_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssetTelemetryHistoryId,
):
    id: str = raw_data.id
    tracked_asset_id: Union[int, float] = raw_data.tracked_asset_id
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    altitude: float = raw_data.altitude
    heading: float = raw_data.heading
    speed: float = raw_data.speed
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.AssetTelemetryHistory)
    query = query.filter(and_(models.AssetTelemetryHistory.id == id))
    asset_telemetry_history_edited_record = query.first()

    if asset_telemetry_history_edited_record:
        for key, value in {
            "id": id,
            "speed": speed,
            "heading": heading,
            "altitude": altitude,
            "latitude": latitude,
            "longitude": longitude,
            "recorded_at_dt": recorded_at_dt,
            "tracked_asset_id": tracked_asset_id,
        }.items():
            setattr(asset_telemetry_history_edited_record, key, value)

        db.commit()

        db.refresh(asset_telemetry_history_edited_record)

        asset_telemetry_history_edited_record = (
            asset_telemetry_history_edited_record.to_dict()
            if hasattr(asset_telemetry_history_edited_record, "to_dict")
            else vars(asset_telemetry_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "asset_telemetry_history_edited_record": asset_telemetry_history_edited_record
        },
    }
    return res


async def delete_asset_telemetry_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssetTelemetryHistory)
    query = query.filter(and_(models.AssetTelemetryHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        asset_telemetry_history_deleted = record_to_delete.to_dict()
    else:
        asset_telemetry_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"asset_telemetry_history_deleted": asset_telemetry_history_deleted},
    }
    return res


async def get_rate_limit_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RateLimitLog)
    query = query.filter(and_(models.RateLimitLog.id == id))

    rate_limit_log_one = query.first()

    rate_limit_log_one = (
        (
            rate_limit_log_one.to_dict()
            if hasattr(rate_limit_log_one, "to_dict")
            else vars(rate_limit_log_one)
        )
        if rate_limit_log_one
        else rate_limit_log_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_limit_log_one": rate_limit_log_one},
    }
    return res


async def post_rate_limit_log(
    request: Request,
    db: Session,
    raw_data: schemas.PostRateLimitLog,
):
    requester_ip: str = raw_data.requester_ip
    tool_type: str = raw_data.tool_type
    request_count: Union[int, float] = raw_data.request_count
    window_start_dt: str = convert_to_datetime(raw_data.window_start_dt)
    last_request_dt: str = convert_to_datetime(raw_data.last_request_dt)

    record_to_be_added = {
        "tool_type": tool_type,
        "requester_ip": requester_ip,
        "request_count": request_count,
        "last_request_dt": last_request_dt,
        "window_start_dt": window_start_dt,
    }
    new_rate_limit_log = models.RateLimitLog(**record_to_be_added)
    db.add(new_rate_limit_log)
    db.commit()
    db.refresh(new_rate_limit_log)
    rate_limit_log_inserted_record = new_rate_limit_log.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_limit_log_inserted_record": rate_limit_log_inserted_record},
    }
    return res


async def put_rate_limit_log_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRateLimitLogId,
):
    id: str = raw_data.id
    requester_ip: str = raw_data.requester_ip
    tool_type: str = raw_data.tool_type
    request_count: Union[int, float] = raw_data.request_count
    window_start_dt: str = convert_to_datetime(raw_data.window_start_dt)
    last_request_dt: str = convert_to_datetime(raw_data.last_request_dt)

    query = db.query(models.RateLimitLog)
    query = query.filter(and_(models.RateLimitLog.id == id))
    rate_limit_log_edited_record = query.first()

    if rate_limit_log_edited_record:
        for key, value in {
            "id": id,
            "tool_type": tool_type,
            "requester_ip": requester_ip,
            "request_count": request_count,
            "last_request_dt": last_request_dt,
            "window_start_dt": window_start_dt,
        }.items():
            setattr(rate_limit_log_edited_record, key, value)

        db.commit()

        db.refresh(rate_limit_log_edited_record)

        rate_limit_log_edited_record = (
            rate_limit_log_edited_record.to_dict()
            if hasattr(rate_limit_log_edited_record, "to_dict")
            else vars(rate_limit_log_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_limit_log_edited_record": rate_limit_log_edited_record},
    }
    return res


async def delete_rate_limit_log_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RateLimitLog)
    query = query.filter(and_(models.RateLimitLog.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rate_limit_log_deleted = record_to_delete.to_dict()
    else:
        rate_limit_log_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rate_limit_log_deleted": rate_limit_log_deleted},
    }
    return res


async def get_api_feed_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ApiFeedSources)
    query = query.filter(and_(models.ApiFeedSources.id == id))

    api_feed_sources_one = query.first()

    api_feed_sources_one = (
        (
            api_feed_sources_one.to_dict()
            if hasattr(api_feed_sources_one, "to_dict")
            else vars(api_feed_sources_one)
        )
        if api_feed_sources_one
        else api_feed_sources_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_feed_sources_one": api_feed_sources_one},
    }
    return res


async def post_api_feed_sources(
    request: Request,
    db: Session,
    raw_data: schemas.PostApiFeedSources,
):
    feed_key: str = raw_data.feed_key
    display_name: str = raw_data.display_name
    feed_url: str = raw_data.feed_url
    asset_type: str = raw_data.asset_type
    refresh_interval_seconds: Union[int, float] = raw_data.refresh_interval_seconds
    is_enabled: Union[int, float] = raw_data.is_enabled
    requires_api_key: Union[int, float] = raw_data.requires_api_key
    attribution_text: str = raw_data.attribution_text
    last_polled_dt: str = convert_to_datetime(raw_data.last_polled_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "feed_key": feed_key,
        "feed_url": feed_url,
        "asset_type": asset_type,
        "is_enabled": is_enabled,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "last_polled_dt": last_polled_dt,
        "attribution_text": attribution_text,
        "requires_api_key": requires_api_key,
        "refresh_interval_seconds": refresh_interval_seconds,
    }
    new_api_feed_sources = models.ApiFeedSources(**record_to_be_added)
    db.add(new_api_feed_sources)
    db.commit()
    db.refresh(new_api_feed_sources)
    api_feed_sources_inserted_record = new_api_feed_sources.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_feed_sources_inserted_record": api_feed_sources_inserted_record},
    }
    return res


async def put_api_feed_sources_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutApiFeedSourcesId,
):
    id: str = raw_data.id
    feed_key: str = raw_data.feed_key
    display_name: str = raw_data.display_name
    feed_url: str = raw_data.feed_url
    asset_type: str = raw_data.asset_type
    refresh_interval_seconds: Union[int, float] = raw_data.refresh_interval_seconds
    is_enabled: Union[int, float] = raw_data.is_enabled
    requires_api_key: Union[int, float] = raw_data.requires_api_key
    attribution_text: str = raw_data.attribution_text
    last_polled_dt: str = convert_to_datetime(raw_data.last_polled_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ApiFeedSources)
    query = query.filter(and_(models.ApiFeedSources.id == id))
    api_feed_sources_edited_record = query.first()

    if api_feed_sources_edited_record:
        for key, value in {
            "id": id,
            "feed_key": feed_key,
            "feed_url": feed_url,
            "asset_type": asset_type,
            "is_enabled": is_enabled,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "last_polled_dt": last_polled_dt,
            "attribution_text": attribution_text,
            "requires_api_key": requires_api_key,
            "refresh_interval_seconds": refresh_interval_seconds,
        }.items():
            setattr(api_feed_sources_edited_record, key, value)

        db.commit()

        db.refresh(api_feed_sources_edited_record)

        api_feed_sources_edited_record = (
            api_feed_sources_edited_record.to_dict()
            if hasattr(api_feed_sources_edited_record, "to_dict")
            else vars(api_feed_sources_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_feed_sources_edited_record": api_feed_sources_edited_record},
    }
    return res


async def delete_api_feed_sources_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ApiFeedSources)
    query = query.filter(and_(models.ApiFeedSources.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        api_feed_sources_deleted = record_to_delete.to_dict()
    else:
        api_feed_sources_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"api_feed_sources_deleted": api_feed_sources_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """numRLDe8Hu6xFGAZjrjYUEz-T_Ieg2J26UOsRWBiaLw="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
