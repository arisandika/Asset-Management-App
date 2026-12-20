import uuid
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.database import SessionLocal
from app.main import app
from app.models.asset import Asset
from app.models.asset_catalog import AssetType, AssetUnit
from tests.conftest import csrf_headers, register_and_login


@pytest.fixture(scope="module")
def ids():
    db = SessionLocal()
    try:
        gold = db.scalar(select(AssetType).where(AssetType.slug == "gold-bar"))
        stock = db.scalar(select(AssetType).where(AssetType.slug == "stock"))
        gram = db.scalar(select(AssetUnit).where(AssetUnit.name == "Gram"))
        return {
            "gold_cat": gold.category_id,
            "gold_type": gold.id,
            "stock_cat": stock.category_id,
            "stock_type": stock.id,
            "gram": gram.id,
        }
    finally:
        db.close()


@pytest.fixture
def user_a(new_client):
    register_and_login(new_client, "A")
    return new_client


@pytest.fixture
def user_b():
    c = TestClient(app)
    register_and_login(c, "B")
    return c


def gold_body(ids, **override):
    body = {
        "category_id": ids["gold_cat"],
        "asset_type_id": ids["gold_type"],
        "unit_id": ids["gram"],
        "name": "Emas Antam 10g",
        "description": "Simpanan",
    }
    body.update(override)
    return body


def create_asset(c, ids, **override) -> dict:
    r = c.post("/api/assets/create", json=gold_body(ids, **override), headers=csrf_headers(c))
    assert r.status_code == 201, r.text
    return r.json()["data"]


def post(c, path, body=None):
    return c.post(path, json=body, headers=csrf_headers(c))


# ------------------------------------------------------------ auth
@pytest.mark.parametrize("path", ["list", "detail", "create", "update", "delete"])
def test_requires_login(new_client, path):
    assert new_client.post(f"/api/assets/{path}", json={}).status_code == 401


# ------------------------------------------------------------ create
def test_create_success(user_a, ids):
    data = create_asset(user_a, ids)
    assert data["name"] == "Emas Antam 10g"
    assert data["category_name"] == "Precious Metals"
    assert data["asset_type_name"] == "Gold Bar"
    assert data["unit_symbol"] == "g"
    assert data["status"] == "ACTIVE"
    assert data["currency"] == "IDR"
    assert Decimal(data["quantity"]) == 0
    assert isinstance(data["quantity"], str)  # decimal dikirim sebagai string


def test_create_currency_normalized(user_a, ids):
    assert create_asset(user_a, ids, currency="usd")["currency"] == "USD"


def test_create_without_unit(user_a, ids):
    body = gold_body(ids)
    body.pop("unit_id")
    r = post(user_a, "/api/assets/create", body)
    assert r.status_code == 201
    assert r.json()["data"]["unit_id"] is None


def test_create_type_must_match_category(user_a, ids):
    r = post(user_a, "/api/assets/create", gold_body(ids, category_id=ids["stock_cat"]))
    assert r.status_code == 422
    assert r.json()["errors"][0]["field"] == "asset_type_id"


def test_create_unknown_references(user_a, ids):
    assert post(user_a, "/api/assets/create", gold_body(ids, category_id=999999)).status_code == 422
    assert post(user_a, "/api/assets/create", gold_body(ids, asset_type_id=999999)).status_code == 422
    assert post(user_a, "/api/assets/create", gold_body(ids, unit_id=999999)).status_code == 422


def test_create_validation(user_a, ids):
    assert post(user_a, "/api/assets/create", gold_body(ids, currency="RUPIAH")).status_code == 422
    assert post(user_a, "/api/assets/create", gold_body(ids, name="   ")).status_code == 422


def test_create_cannot_set_quantity(user_a, ids):
    r = post(user_a, "/api/assets/create", gold_body(ids, quantity="100"))
    assert r.status_code == 422


# ------------------------------------------------------------ list
def test_list_only_returns_own_assets(user_a, user_b, ids):
    token = uuid.uuid4().hex[:8]
    create_asset(user_a, ids, name=f"A1-{token}")
    create_asset(user_a, ids, name=f"A2-{token}")
    create_asset(user_b, ids, name=f"B1-{token}")

    a = post(user_a, "/api/assets/list").json()["data"]
    b = post(user_b, "/api/assets/list").json()["data"]
    assert a["total"] == 2
    assert b["total"] == 1
    assert all(i["name"].startswith("A") for i in a["items"])
    assert all(i["name"].startswith("B") for i in b["items"])


def test_list_filters_search_and_pagination(user_a, ids):
    token = uuid.uuid4().hex[:8]
    for n in (1, 2, 3):
        create_asset(user_a, ids, name=f"Emas-{token}-{n}")
    create_asset(
        user_a,
        ids,
        category_id=ids["stock_cat"],
        asset_type_id=ids["stock_type"],
        unit_id=None,
        name=f"Saham-{token}",
    )

    r = post(user_a, "/api/assets/list", {"search": f"Emas-{token}", "page_size": 2}).json()["data"]
    assert r["total"] == 3 and len(r["items"]) == 2 and r["total_pages"] == 2

    r = post(user_a, "/api/assets/list", {"search": f"Emas-{token}", "page_size": 2, "page": 2})
    assert len(r.json()["data"]["items"]) == 1

    r = post(user_a, "/api/assets/list", {"asset_type_id": ids["stock_type"]}).json()["data"]
    assert r["total"] == 1 and r["items"][0]["name"] == f"Saham-{token}"


def test_list_rejects_oversized_page(user_a):
    assert post(user_a, "/api/assets/list", {"page_size": 1000}).status_code == 422


# ------------------------------------------------------------ detail
def test_detail_own_asset(user_a, ids):
    asset = create_asset(user_a, ids)
    r = post(user_a, "/api/assets/detail", {"id": asset["id"]})
    assert r.status_code == 200
    assert r.json()["data"]["id"] == asset["id"]


def test_detail_other_users_asset_is_404(user_a, user_b, ids):
    asset = create_asset(user_a, ids)
    r = post(user_b, "/api/assets/detail", {"id": asset["id"]})
    assert r.status_code == 404
    assert r.json()["success"] is False


# ------------------------------------------------------------ update
def test_update_own_asset(user_a, ids):
    asset = create_asset(user_a, ids)
    r = post(
        user_a,
        "/api/assets/update",
        {"id": asset["id"], "name": "  Emas Baru  ", "status": "INACTIVE", "unit_id": None},
    )
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["name"] == "Emas Baru"
    assert data["status"] == "INACTIVE"
    assert data["unit_id"] is None
    assert data["description"] == "Simpanan"  # tidak dikirim -> tidak berubah


def test_update_can_clear_description(user_a, ids):
    asset = create_asset(user_a, ids)
    r = post(user_a, "/api/assets/update", {"id": asset["id"], "description": None})
    assert r.json()["data"]["description"] is None


def test_update_cannot_change_quantity_or_type(user_a, ids):
    asset = create_asset(user_a, ids)
    assert post(user_a, "/api/assets/update", {"id": asset["id"], "quantity": "5"}).status_code == 422
    assert (
        post(user_a, "/api/assets/update", {"id": asset["id"], "asset_type_id": 1}).status_code == 422
    )


def test_update_other_users_asset_is_404_and_unchanged(user_a, user_b, ids):
    asset = create_asset(user_a, ids, name="Punya A")
    r = post(user_b, "/api/assets/update", {"id": asset["id"], "name": "Dibajak B"})
    assert r.status_code == 404
    still = post(user_a, "/api/assets/detail", {"id": asset["id"]}).json()["data"]
    assert still["name"] == "Punya A"


# ------------------------------------------------------------ delete
def test_delete_is_soft_and_hides_asset(user_a, ids):
    asset = create_asset(user_a, ids)
    assert post(user_a, "/api/assets/delete", {"id": asset["id"]}).status_code == 200

    assert post(user_a, "/api/assets/detail", {"id": asset["id"]}).status_code == 404
    ids_in_list = [i["id"] for i in post(user_a, "/api/assets/list").json()["data"]["items"]]
    assert asset["id"] not in ids_in_list
    assert post(user_a, "/api/assets/update", {"id": asset["id"], "name": "x"}).status_code == 404

    db = SessionLocal()
    try:
        assert db.get(Asset, asset["id"]).status == "DELETED"  # baris tetap ada
    finally:
        db.close()


def test_delete_other_users_asset_is_404_and_untouched(user_a, user_b, ids):
    asset = create_asset(user_a, ids)
    assert post(user_b, "/api/assets/delete", {"id": asset["id"]}).status_code == 404
    assert post(user_a, "/api/assets/detail", {"id": asset["id"]}).status_code == 200