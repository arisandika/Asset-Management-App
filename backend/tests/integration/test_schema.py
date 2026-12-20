from sqlalchemy import inspect

from app.core.database import engine


def test_all_16_tables_exist():
    tables = set(inspect(engine).get_table_names())

    expected = {
        "users",
        "user_sessions",
        "asset_categories",
        "asset_types",
        "asset_units",
        "price_sources",
        "stock_instruments",
        "assets",
        "asset_transactions",
        "asset_prices",
        "savings_goals",
        "savings_transactions",
        "stock_lots",
        "asset_attachments",
        "asset_valuations",
        "asset_transaction_idempotency",
    }

    assert expected <= tables


def test_attachment_columns():
    cols = {
        c["name"]: c
        for c in inspect(engine).get_columns("asset_attachments")
    }

    assert "image_base64" in cols
    assert type(cols["image_base64"]["type"]).__name__ == "LONGTEXT"
    assert "asset_transaction_id" in cols