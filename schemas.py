from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class StridePersonalBests(BaseModel):
    user_id: int
    run_id: int
    pb_category: str
    pb_value: float
    pb_achieved_at_dt: Optional[Any]=None


class ReadStridePersonalBests(BaseModel):
    user_id: int
    run_id: int
    pb_category: str
    pb_value: float
    pb_achieved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StridePosterSeeds(BaseModel):
    run_id: int
    seed_art_type: str
    seed_hash_str: str
    seed_variant_idx: Optional[Union[int, float]]=None


class ReadStridePosterSeeds(BaseModel):
    run_id: int
    seed_art_type: str
    seed_hash_str: str
    seed_variant_idx: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class StrideRuns(BaseModel):
    user_id: int
    run_date_dt: Any
    run_distance_km: float
    run_duration_sec: int
    run_pace_min_km: Optional[str]=None
    run_notes: Optional[str]=None
    run_route_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadStrideRuns(BaseModel):
    user_id: int
    run_date_dt: Any
    run_distance_km: float
    run_duration_sec: int
    run_pace_min_km: Optional[str]=None
    run_notes: Optional[str]=None
    run_route_notes: Optional[str]=None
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




class PostStridePosterSeeds(BaseModel):
    run_id: Union[int, float] = Field(...)
    seed_art_type: str = Field(..., max_length=50)
    seed_hash_str: str = Field(..., max_length=255)
    seed_variant_idx: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutStridePosterSeedsId(BaseModel):
    id: str = Field(..., max_length=100)
    run_id: Union[int, float] = Field(...)
    seed_art_type: str = Field(..., max_length=50)
    seed_hash_str: str = Field(..., max_length=255)
    seed_variant_idx: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostStridePersonalBests(BaseModel):
    user_id: Union[int, float] = Field(...)
    run_id: Union[int, float] = Field(...)
    pb_category: str = Field(..., max_length=50)
    pb_value: Any = Field(...)
    pb_achieved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStridePersonalBestsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    run_id: Union[int, float] = Field(...)
    pb_category: str = Field(..., max_length=50)
    pb_value: Any = Field(...)
    pb_achieved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStrideRuns(BaseModel):
    user_id: Union[int, float] = Field(...)
    run_date_dt: str = Field(..., max_length=100)
    run_distance_km: Any = Field(...)
    run_duration_sec: Union[int, float] = Field(...)
    run_pace_min_km: Optional[str]=None
    run_notes: Optional[str]=None
    run_route_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStrideRunsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    run_date_dt: str = Field(..., max_length=100)
    run_distance_km: Any = Field(...)
    run_duration_sec: Union[int, float] = Field(...)
    run_pace_min_km: Optional[str]=None
    run_notes: Optional[str]=None
    run_route_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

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



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetStridePosterSeedsIdQueryParams(BaseModel):
    """Query parameter validation for get_stride_poster_seeds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStrideRunsIdQueryParams(BaseModel):
    """Query parameter validation for get_stride_runs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStridePersonalBestsIdQueryParams(BaseModel):
    """Query parameter validation for get_stride_personal_bests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStrideRunsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stride_runs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStridePosterSeedsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stride_poster_seeds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStridePersonalBestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stride_personal_bests_id"""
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
