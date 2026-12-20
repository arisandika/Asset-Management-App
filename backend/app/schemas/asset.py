from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.asset import Asset


def _clean_name(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        raise ValueError("Nama tidak boleh kosong")
    return value


class AssetCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: int = Field(gt=0)
    asset_type_id: int = Field(gt=0)
    unit_id: int | None = Field(default=None, gt=0)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    currency: str = Field(default="IDR", pattern=r"^[A-Za-z]{3}$")

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        return _clean_name(v)

    @field_validator("currency")
    @classmethod
    def _currency(cls, v: str) -> str:
        return v.upper()


class AssetUpdateRequest(BaseModel):
    """Partial update. Field yang tidak dikirim tidak diubah."""

    model_config = ConfigDict(extra="forbid")

    id: int = Field(gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=5000)
    unit_id: int | None = Field(default=None, gt=0)
    status: Literal["ACTIVE", "INACTIVE"] | None = None

    @field_validator("name")
    @classmethod
    def _name(cls, v: str | None) -> str | None:
        return _clean_name(v)


class AssetIdRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int = Field(gt=0)


class AssetListRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: int | None = Field(default=None, gt=0)
    asset_type_id: int | None = Field(default=None, gt=0)
    status: Literal["ACTIVE", "INACTIVE"] | None = None
    search: str | None = Field(default=None, max_length=150)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class AssetResponse(BaseModel):
    id: int
    category_id: int
    category_name: str
    asset_type_id: int
    asset_type_name: str
    unit_id: int | None
    unit_symbol: str | None
    name: str
    description: str | None
    quantity: Decimal  # diserialisasi sebagai string decimal di JSON
    currency: str
    status: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_model(cls, a: Asset) -> "AssetResponse":
        return cls(
            id=a.id,
            category_id=a.category_id,
            category_name=a.category.name,
            asset_type_id=a.asset_type_id,
            asset_type_name=a.asset_type.name,
            unit_id=a.unit_id,
            unit_symbol=a.unit.symbol if a.unit else None,
            name=a.name,
            description=a.description,
            quantity=a.quantity,
            currency=a.currency,
            status=a.status,
            created_at=a.created_at,
            updated_at=a.updated_at,
        )