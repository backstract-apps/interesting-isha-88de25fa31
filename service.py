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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_stride_poster_seeds(
    request: Request,
    db: Session,
):

    query = db.query(models.StridePosterSeeds)

    stride_poster_seeds_all = query.all()
    stride_poster_seeds_all = (
        [new_data.to_dict() for new_data in stride_poster_seeds_all]
        if stride_poster_seeds_all
        else stride_poster_seeds_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_poster_seeds_all": stride_poster_seeds_all},
    }
    return res


async def get_stride_runs(
    request: Request,
    db: Session,
):

    query = db.query(models.StrideRuns)

    stride_runs_all = query.all()
    stride_runs_all = (
        [new_data.to_dict() for new_data in stride_runs_all]
        if stride_runs_all
        else stride_runs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_runs_all": stride_runs_all},
    }
    return res


async def get_stride_personal_bests(
    request: Request,
    db: Session,
):

    query = db.query(models.StridePersonalBests)

    stride_personal_bests_all = query.all()
    stride_personal_bests_all = (
        [new_data.to_dict() for new_data in stride_personal_bests_all]
        if stride_personal_bests_all
        else stride_personal_bests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_personal_bests_all": stride_personal_bests_all},
    }
    return res


async def get_stride_poster_seeds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StridePosterSeeds)
    query = query.filter(and_(models.StridePosterSeeds.id == id))

    stride_poster_seeds_one = query.first()

    stride_poster_seeds_one = (
        (
            stride_poster_seeds_one.to_dict()
            if hasattr(stride_poster_seeds_one, "to_dict")
            else vars(stride_poster_seeds_one)
        )
        if stride_poster_seeds_one
        else stride_poster_seeds_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_poster_seeds_one": stride_poster_seeds_one},
    }
    return res


async def post_stride_poster_seeds(
    request: Request,
    db: Session,
    raw_data: schemas.PostStridePosterSeeds,
):
    run_id: Union[int, float] = raw_data.run_id
    seed_art_type: str = raw_data.seed_art_type
    seed_hash_str: str = raw_data.seed_hash_str
    seed_variant_idx: Union[int, float] = raw_data.seed_variant_idx

    record_to_be_added = {
        "run_id": run_id,
        "seed_art_type": seed_art_type,
        "seed_hash_str": seed_hash_str,
        "seed_variant_idx": seed_variant_idx,
    }
    new_stride_poster_seeds = models.StridePosterSeeds(**record_to_be_added)
    db.add(new_stride_poster_seeds)
    db.commit()
    db.refresh(new_stride_poster_seeds)
    stride_poster_seeds_inserted_record = new_stride_poster_seeds.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stride_poster_seeds_inserted_record": stride_poster_seeds_inserted_record
        },
    }
    return res


async def put_stride_poster_seeds_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStridePosterSeedsId,
):
    id: str = raw_data.id
    run_id: Union[int, float] = raw_data.run_id
    seed_art_type: str = raw_data.seed_art_type
    seed_hash_str: str = raw_data.seed_hash_str
    seed_variant_idx: Union[int, float] = raw_data.seed_variant_idx

    query = db.query(models.StridePosterSeeds)
    query = query.filter(and_(models.StridePosterSeeds.id == id))
    stride_poster_seeds_edited_record = query.first()

    if stride_poster_seeds_edited_record:
        for key, value in {
            "id": id,
            "run_id": run_id,
            "seed_art_type": seed_art_type,
            "seed_hash_str": seed_hash_str,
            "seed_variant_idx": seed_variant_idx,
        }.items():
            setattr(stride_poster_seeds_edited_record, key, value)

        db.commit()

        db.refresh(stride_poster_seeds_edited_record)

        stride_poster_seeds_edited_record = (
            stride_poster_seeds_edited_record.to_dict()
            if hasattr(stride_poster_seeds_edited_record, "to_dict")
            else vars(stride_poster_seeds_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stride_poster_seeds_edited_record": stride_poster_seeds_edited_record
        },
    }
    return res


async def get_stride_runs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StrideRuns)
    query = query.filter(and_(models.StrideRuns.id == id))

    stride_runs_one = query.first()

    stride_runs_one = (
        (
            stride_runs_one.to_dict()
            if hasattr(stride_runs_one, "to_dict")
            else vars(stride_runs_one)
        )
        if stride_runs_one
        else stride_runs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_runs_one": stride_runs_one},
    }
    return res


async def get_stride_personal_bests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StridePersonalBests)
    query = query.filter(and_(models.StridePersonalBests.id == id))

    stride_personal_bests_one = query.first()

    stride_personal_bests_one = (
        (
            stride_personal_bests_one.to_dict()
            if hasattr(stride_personal_bests_one, "to_dict")
            else vars(stride_personal_bests_one)
        )
        if stride_personal_bests_one
        else stride_personal_bests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_personal_bests_one": stride_personal_bests_one},
    }
    return res


async def post_stride_personal_bests(
    request: Request,
    db: Session,
    raw_data: schemas.PostStridePersonalBests,
):
    user_id: Union[int, float] = raw_data.user_id
    run_id: Union[int, float] = raw_data.run_id
    pb_category: str = raw_data.pb_category
    pb_value: float = raw_data.pb_value
    pb_achieved_at_dt: str = convert_to_datetime(raw_data.pb_achieved_at_dt)

    record_to_be_added = {
        "run_id": run_id,
        "user_id": user_id,
        "pb_value": pb_value,
        "pb_category": pb_category,
        "pb_achieved_at_dt": pb_achieved_at_dt,
    }
    new_stride_personal_bests = models.StridePersonalBests(**record_to_be_added)
    db.add(new_stride_personal_bests)
    db.commit()
    db.refresh(new_stride_personal_bests)
    stride_personal_bests_inserted_record = new_stride_personal_bests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stride_personal_bests_inserted_record": stride_personal_bests_inserted_record
        },
    }
    return res


async def put_stride_personal_bests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStridePersonalBestsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    run_id: Union[int, float] = raw_data.run_id
    pb_category: str = raw_data.pb_category
    pb_value: float = raw_data.pb_value
    pb_achieved_at_dt: str = convert_to_datetime(raw_data.pb_achieved_at_dt)

    query = db.query(models.StridePersonalBests)
    query = query.filter(and_(models.StridePersonalBests.id == id))
    stride_personal_bests_edited_record = query.first()

    if stride_personal_bests_edited_record:
        for key, value in {
            "id": id,
            "run_id": run_id,
            "user_id": user_id,
            "pb_value": pb_value,
            "pb_category": pb_category,
            "pb_achieved_at_dt": pb_achieved_at_dt,
        }.items():
            setattr(stride_personal_bests_edited_record, key, value)

        db.commit()

        db.refresh(stride_personal_bests_edited_record)

        stride_personal_bests_edited_record = (
            stride_personal_bests_edited_record.to_dict()
            if hasattr(stride_personal_bests_edited_record, "to_dict")
            else vars(stride_personal_bests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stride_personal_bests_edited_record": stride_personal_bests_edited_record
        },
    }
    return res


async def post_stride_runs(
    request: Request,
    db: Session,
    raw_data: schemas.PostStrideRuns,
):
    user_id: Union[int, float] = raw_data.user_id
    run_date_dt: str = convert_to_datetime(raw_data.run_date_dt)
    run_distance_km: float = raw_data.run_distance_km
    run_duration_sec: Union[int, float] = raw_data.run_duration_sec
    run_pace_min_km: str = raw_data.run_pace_min_km
    run_notes: str = raw_data.run_notes
    run_route_notes: str = raw_data.run_route_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "run_notes": run_notes,
        "run_date_dt": run_date_dt,
        "created_at_dt": created_at_dt,
        "run_distance_km": run_distance_km,
        "run_pace_min_km": run_pace_min_km,
        "run_route_notes": run_route_notes,
        "run_duration_sec": run_duration_sec,
    }
    new_stride_runs = models.StrideRuns(**record_to_be_added)
    db.add(new_stride_runs)
    db.commit()
    db.refresh(new_stride_runs)
    stride_runs_inserted_record = new_stride_runs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_runs_inserted_record": stride_runs_inserted_record},
    }
    return res


async def put_stride_runs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStrideRunsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    run_date_dt: str = convert_to_datetime(raw_data.run_date_dt)
    run_distance_km: float = raw_data.run_distance_km
    run_duration_sec: Union[int, float] = raw_data.run_duration_sec
    run_pace_min_km: str = raw_data.run_pace_min_km
    run_notes: str = raw_data.run_notes
    run_route_notes: str = raw_data.run_route_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StrideRuns)
    query = query.filter(and_(models.StrideRuns.id == id))
    stride_runs_edited_record = query.first()

    if stride_runs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "run_notes": run_notes,
            "run_date_dt": run_date_dt,
            "created_at_dt": created_at_dt,
            "run_distance_km": run_distance_km,
            "run_pace_min_km": run_pace_min_km,
            "run_route_notes": run_route_notes,
            "run_duration_sec": run_duration_sec,
        }.items():
            setattr(stride_runs_edited_record, key, value)

        db.commit()

        db.refresh(stride_runs_edited_record)

        stride_runs_edited_record = (
            stride_runs_edited_record.to_dict()
            if hasattr(stride_runs_edited_record, "to_dict")
            else vars(stride_runs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_runs_edited_record": stride_runs_edited_record},
    }
    return res


async def delete_stride_runs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StrideRuns)
    query = query.filter(and_(models.StrideRuns.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stride_runs_deleted = record_to_delete.to_dict()
    else:
        stride_runs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_runs_deleted": stride_runs_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJtYXlzb25mZXRjaGVyQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjBhNjI3MTBmZTBjMDQ1MjZiMWZiN2ZkYjA4YTljMzE0IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTIiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIk1heXNvbkZldGNoZXIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODQxOTI5MDEsICJleHBpcnlfdGltZSI6IDE3ODQxOTI5MDF9HU5eMvMJhRdufiJoy_HiozilpRwlerJBMj_9WEgUC4UaFOLjE2sJCs2U5NjU3Zqlnh5JhCcEFZE_AZ-yEeIiDQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_bc8d52e008164ca2af3b31a4ddf0f237",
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


async def delete_stride_poster_seeds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StridePosterSeeds)
    query = query.filter(and_(models.StridePosterSeeds.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stride_poster_seeds_deleted = record_to_delete.to_dict()
    else:
        stride_poster_seeds_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_poster_seeds_deleted": stride_poster_seeds_deleted},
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

    secret_key = """wUG6l7vz68npyqTcnsOkAQiejIK8vOGips0MFIdNQIY="""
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


async def delete_stride_personal_bests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StridePersonalBests)
    query = query.filter(and_(models.StridePersonalBests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stride_personal_bests_deleted = record_to_delete.to_dict()
    else:
        stride_personal_bests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stride_personal_bests_deleted": stride_personal_bests_deleted},
    }
    return res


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

    secret_key = """wUG6l7vz68npyqTcnsOkAQiejIK8vOGips0MFIdNQIY="""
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
            """wUG6l7vz68npyqTcnsOkAQiejIK8vOGips0MFIdNQIY=""",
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
