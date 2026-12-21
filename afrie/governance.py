from datetime import UTC, datetime
from enum import StrEnum
from typing import Literal

import numpy as np
import pandas as pd
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


class Permission(StrEnum):
    ALLOW = "allowed"
    DENY = "denied"
    UNKNOWN = "unknown"


class Manifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    dataset_id: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    source_name: str
    source_url: str
    retrieved_at: AwareDatetime
    checksum_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    coverage_start: int | str
    coverage_end: int | str
    schema_version: int = 2
    license_reference: str
    research_permission: Permission = Permission.UNKNOWN
    ml_permission: Permission = Permission.UNKNOWN
    redistribution_permission: Permission = Permission.UNKNOWN
    model_export_permission: Permission = Permission.UNKNOWN
    public_output_permission: Permission = Permission.UNKNOWN
    limitations: str
    validation_status: Literal["passed", "failed", "pending"]
    mode: Literal["synthetic", "retrospective", "point-in-time"]
    evidence: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check(self):
        if (
            type(self.coverage_start) is not type(self.coverage_end)
            or self.coverage_start > self.coverage_end
        ):
            raise ValueError("invalid coverage")
        for k, v in self:
            if v is Permission.ALLOW and not self.evidence.get(k, "").strip():
                raise ValueError("missing rights evidence")
        return self

    def require(self, *uses):
        if self.validation_status != "passed" or not uses:
            raise PermissionError("unverified")
        for use in uses:
            key = use + "_permission"
            if (
                getattr(self, key, None) is not Permission.ALLOW
                or not self.evidence.get(key, "").strip()
            ):
                raise PermissionError(use)


def generated(key, n):
    proof = "AFRIE internal seeded generator, local use"
    return Manifest(
        dataset_id="synthetic",
        dataset_version=key,
        source_name="AFRIE",
        source_url="local://simulation",
        retrieved_at=datetime.now(UTC),
        checksum_sha256=key,
        coverage_start=0,
        coverage_end=n - 1,
        license_reference=proof,
        research_permission="allowed",
        ml_permission="allowed",
        redistribution_permission="denied",
        model_export_permission="denied",
        public_output_permission="denied",
        limitations="No market observations. Local simulation only.",
        validation_status="passed",
        mode="synthetic",
        evidence={"research_permission": proof, "ml_permission": proof},
    )


def vintage_panel(rows, cutoffs, manifest):
    manifest.require("research", "ml")
    if manifest.mode == "retrospective":
        raise PermissionError("Vintage evidence required")
    r = rows.copy()
    if (
        r.empty
        or not r.availability_basis.eq("verified").all()
        or not r.dataset_version.eq(manifest.dataset_version).all()
        or not r.dataset_id.eq(manifest.dataset_id).all()
    ):
        raise ValueError("unverified vintage")
    for col in ["release_at", "vintage_at", "retrieved_at"]:
        if r[col].isna().any() or any(pd.Timestamp(v).tzinfo is None for v in r[col]):
            raise ValueError("timezone required")
        r[col] = pd.to_datetime(r[col], utc=True)
    if any(pd.Timestamp(v).tzinfo is None for v in cutoffs):
        raise ValueError("timezone required")
    if (
        (r.vintage_at < r.release_at).any()
        or (r.retrieved_at < r.vintage_at).any()
        or not np.isfinite(r.value).all()
    ):
        raise ValueError("invalid vintage")
    r["observation_period"] = pd.to_datetime(r.observation_period, utc=True)
    if (
        r.observation_period.isna().any()
        or (r.observation_period > r.release_at).any()
        or r.duplicated(["series_id", "observation_period", "vintage_at"]).any()
    ):
        raise ValueError("invalid period")
    r = r.sort_values(["observation_period", "vintage_at"])
    return pd.DataFrame(
        [
            r[r.vintage_at <= t].groupby("series_id").value.last().to_dict()
            for t in cutoffs
        ],
        index=cutoffs,
    )
