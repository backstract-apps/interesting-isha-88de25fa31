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




class StridePersonalBests(Base):
    __tablename__ = "stride_personal_bests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    run_id = Column(Integer)
    pb_category = Column(String)
    pb_value = Column(Float)
    pb_achieved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StridePosterSeeds(Base):
    __tablename__ = "stride_poster_seeds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    run_id = Column(Integer)
    seed_art_type = Column(String)
    seed_hash_str = Column(String)
    seed_variant_idx = Column(Integer, nullable=True)


class StrideRuns(Base):
    __tablename__ = "stride_runs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    run_date_dt = Column(DateTime, server_default=text_sql("now()"))
    run_distance_km = Column(Float)
    run_duration_sec = Column(Integer)
    run_pace_min_km = Column(String, nullable=True)
    run_notes = Column(String, nullable=True)
    run_route_notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


