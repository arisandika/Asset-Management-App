import pytest
from sqlalchemy import func, select

from app.core.database import SessionLocal
from app.models.asset_catalog import AssetCategory, AssetType, AssetUnit
from app.services.catalog_seed import seed_catalog
from tests.conftest import csrf_headers, register_and_login


@pytest.fixture(scope="module", autouse=True)
def seeded():
    db = SessionLocal()
    try:
        seed_catalog(db)
    finally:
        db.close()


def test_seed_is_idempotent():
    db = SessionLocal()
    try:
        def counts():
            return (
                db.scalar(select(func.count()).select_from(AssetCategory)),
                db.scalar(select(func.count()).select_from(AssetType)),
                db.scalar(select(func.count()).select_from(AssetUnit)),
            )

        before = counts()
        result = seed_catalog(db)
        assert result == {"categories": 0, "types": 0, "units": 0}
        assert counts() == before
    finally:
        db.close()


@pytest.mark.parametrize(
    "path",
    ["/api/catalog/categories/list", "/api/catalog/types/list", "/api/catalog/units/list"],
)
def test_catalog_requires_login(new_client, path):
    assert new_client.post(path).status_code == 401


def test_catalog_requires_csrf(new_client):
    register_and_login(new_client)
    assert new_client.post("/api/catalog/categories/list").status_code == 403


def test_list_categories(new_client):
    register_and_login(new_client)
    r = new_client.post("/api/catalog/categories/list", headers=csrf_headers(new_client))
    assert r.status_code == 200
    slugs = {c["slug"] for c in r.json()["data"]}
    assert {"precious-metals", "stocks", "cash", "savings", "other-assets"} <= slugs


def test_list_types_all_and_filtered(new_client):
    register_and_login(new_client)
    h = csrf_headers(new_client)

    all_types = new_client.post("/api/catalog/types/list", headers=h).json()["data"]
    assert len(all_types) >= 8

    cats = new_client.post("/api/catalog/categories/list", headers=h).json()["data"]
    metals = next(c for c in cats if c["slug"] == "precious-metals")

    r = new_client.post("/api/catalog/types/list", json={"category_id": metals["id"]}, headers=h)
    slugs = {t["slug"] for t in r.json()["data"]}
    assert slugs == {"gold-bar", "gold-jewelry", "antam-gold"}


def test_list_types_unknown_category(new_client):
    register_and_login(new_client)
    r = new_client.post(
        "/api/catalog/types/list",
        json={"category_id": 999999},
        headers=csrf_headers(new_client),
    )
    assert r.status_code == 404
    assert r.json()["success"] is False


def test_list_units(new_client):
    register_and_login(new_client)
    r = new_client.post("/api/catalog/units/list", headers=csrf_headers(new_client))
    symbols = {u["symbol"] for u in r.json()["data"]}
    assert {"g", "kg", "lot", "unit", "pcs"} <= symbols