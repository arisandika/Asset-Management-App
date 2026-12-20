from decimal import Decimal

from sqlalchemy.orm import Session

from app.common.constants import AssetStatus
from app.core.exceptions import BusinessRuleError, NotFoundError
from app.models.asset import Asset
from app.models.asset_catalog import AssetCategory, AssetType, AssetUnit
from app.repositories.asset_repository import AssetRepository
from app.schemas.asset import AssetCreateRequest, AssetListRequest, AssetUpdateRequest

ASSET_NOT_FOUND = "Aset tidak ditemukan"


def _field_error(field: str, message: str) -> BusinessRuleError:
    return BusinessRuleError("Data tidak valid", [{"field": field, "message": message}])


class AssetService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AssetRepository(db)

    # ------------------------------------------------------------ helpers
    def _require_unit(self, unit_id: int) -> None:
        if self.db.get(AssetUnit, unit_id) is None:
            raise _field_error("unit_id", "Satuan tidak ditemukan")

    def _require_asset(self, user_id: int, asset_id: int) -> Asset:
        asset = self.repo.get(user_id, asset_id)
        if asset is None:
            raise NotFoundError(ASSET_NOT_FOUND)
        return asset

    # ------------------------------------------------------------ queries
    def list_assets(self, user_id: int, req: AssetListRequest) -> tuple[list[Asset], int]:
        return self.repo.list(
            user_id,
            category_id=req.category_id,
            asset_type_id=req.asset_type_id,
            status=req.status,
            search=req.search,
            page=req.page,
            page_size=req.page_size,
        )

    def get_asset(self, user_id: int, asset_id: int) -> Asset:
        return self._require_asset(user_id, asset_id)

    # ------------------------------------------------------------ commands
    def create(self, user_id: int, req: AssetCreateRequest) -> Asset:
        if self.db.get(AssetCategory, req.category_id) is None:
            raise _field_error("category_id", "Kategori tidak ditemukan")

        asset_type = self.db.get(AssetType, req.asset_type_id)
        if asset_type is None:
            raise _field_error("asset_type_id", "Jenis aset tidak ditemukan")
        if asset_type.category_id != req.category_id:
            raise _field_error("asset_type_id", "Jenis aset tidak sesuai dengan kategori")

        if req.unit_id is not None:
            self._require_unit(req.unit_id)

        asset = Asset(
            user_id=user_id,
            category_id=req.category_id,
            asset_type_id=req.asset_type_id,
            unit_id=req.unit_id,
            name=req.name,
            description=req.description,
            quantity=Decimal("0"),  # hanya berubah lewat transaksi (Phase 5C)
            currency=req.currency,
            status=AssetStatus.ACTIVE,
        )
        self.repo.add(asset)
        self.db.commit()
        self.db.refresh(asset)
        return asset

    def update(self, user_id: int, req: AssetUpdateRequest) -> Asset:
        asset = self._require_asset(user_id, req.id)
        sent = req.model_fields_set

        if "name" in sent:
            if req.name is None:
                raise _field_error("name", "Nama tidak boleh null")
            asset.name = req.name
        if "description" in sent:
            asset.description = req.description  # null = hapus deskripsi
        if "unit_id" in sent:
            if req.unit_id is not None:
                self._require_unit(req.unit_id)
            asset.unit_id = req.unit_id  # null = hapus satuan
        if "status" in sent:
            if req.status is None:
                raise _field_error("status", "Status tidak boleh null")
            asset.status = req.status

        self.db.commit()
        self.db.refresh(asset)
        return asset

    def delete(self, user_id: int, asset_id: int) -> None:
        asset = self._require_asset(user_id, asset_id)
        asset.status = AssetStatus.DELETED  # soft delete
        self.db.commit()