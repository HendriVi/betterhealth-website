"""Precision-nutrition persistence. Reuses patients, meals, foods, observations, episodes, plans.

No table here duplicates a patient, food, meal or measurement. Response records are derived,
recomputable caches keyed to an existing meal and an explicit convention version.
"""

import uuid
from datetime import datetime

from app.database.session import Base, UTCDateTime
from app.models.entities import Identity, PatientOwned
from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column


class ChallengeProtocol(Identity, Base):
    """Organization-level standardized meal challenge definition (never auto-prescribed)."""

    __tablename__ = "meal_challenge_protocols"
    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    key: Mapped[str] = mapped_column(String(80))
    version: Mapped[int] = mapped_column(Integer, default=1)
    name: Mapped[str] = mapped_column(String(200))
    items: Mapped[list] = mapped_column(JSON)  # [{food_id, grams}]
    available_carbohydrate_g: Mapped[float | None] = mapped_column(Float)
    instructions: Mapped[str] = mapped_column(Text)
    eligibility: Mapped[dict] = mapped_column(JSON)
    recording_requirements: Mapped[dict] = mapped_column(JSON)
    target_repeats: Mapped[int] = mapped_column(Integer, default=2)
    repeatability_criteria: Mapped[dict] = mapped_column(JSON)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (
        UniqueConstraint("org_id", "key", "version"),
        CheckConstraint("target_repeats >= 1 AND target_repeats <= 6"),
    )


class MealChallenge(Identity, PatientOwned, Base):
    """A clinician-authorized challenge occasion for one patient, linked to a recorded meal."""

    __tablename__ = "meal_challenges"
    protocol_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("meal_challenge_protocols.id"))
    episode_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("care_episodes.id"))
    scheduled_for: Mapped[datetime] = mapped_column(UTCDateTime)
    status: Mapped[str] = mapped_column(String(30), default="scheduled")
    authorized_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    eligibility_review: Mapped[dict] = mapped_column(JSON)
    meal_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("meals.id"), unique=True)
    conditions: Mapped[dict] = mapped_column(JSON, default=dict)
    __table_args__ = (
        CheckConstraint("status IN ('scheduled','recorded','invalidated','cancelled','declined')"),
    )


class MealResponseRecord(Identity, PatientOwned, Base):
    """Derived measured response of a confirmed meal under one convention (recomputable)."""

    __tablename__ = "meal_response_records"
    meal_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("meals.id"), index=True)
    convention: Mapped[str] = mapped_column(String(100))
    engine_version: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(40))
    iauc_positive: Mapped[float | None] = mapped_column(Float)
    quality_grade: Mapped[str | None] = mapped_column(String(4))
    fingerprint: Mapped[str] = mapped_column(String(64))
    composition: Mapped[dict] = mapped_column(JSON)
    response: Mapped[dict] = mapped_column(JSON)
    context: Mapped[dict] = mapped_column(JSON)
    input_sha256: Mapped[str] = mapped_column(String(64))
    __table_args__ = (UniqueConstraint("meal_id", "convention"),)


class ProspectiveAnalysis(Identity, PatientOwned, Base):
    """A comparison of proposed (NOT consumed) meals. Never creates a Meal row."""

    __tablename__ = "prospective_meal_analyses"
    actor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    mode: Mapped[str] = mapped_column(String(30))
    request: Mapped[dict] = mapped_column(JSON)
    result: Mapped[dict] = mapped_column(JSON)
    consumed: Mapped[bool] = mapped_column(Boolean, default=False)
    __table_args__ = (CheckConstraint("consumed = false"),)


class IndividualCalibration(Identity, PatientOwned, Base):
    """Experimental individual response model state. Research-only until independently validated."""

    __tablename__ = "individual_calibrations"
    method: Mapped[str] = mapped_column(String(60))
    target_convention: Mapped[str] = mapped_column(String(100))
    feature_version: Mapped[str] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(30), default="experimental")
    n_meals: Mapped[int] = mapped_column(Integer)
    state: Mapped[dict] = mapped_column(JSON)
    evaluation: Mapped[dict] = mapped_column(JSON, default=dict)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    supersedes_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("individual_calibrations.id"), unique=True
    )
    __table_args__ = (CheckConstraint("status IN ('experimental','abstained','retired')"),)


class RecipeProfile(Base):
    """Planning attributes for an existing recipe (meal slots, preparation time, tags)."""

    __tablename__ = "recipe_profiles"
    recipe_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("recipes.id"), primary_key=True)
    meal_types: Mapped[list] = mapped_column(JSON)
    prep_minutes: Mapped[int | None] = mapped_column(Integer)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    cuisine: Mapped[str | None] = mapped_column(String(80))
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    __table_args__ = (CheckConstraint("prep_minutes IS NULL OR prep_minutes >= 0"),)
