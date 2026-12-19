
from src.data.data_loader import load_application_data


def test_application_data_loading():

    data = load_application_data()

    inventory = data["inventory"]

    assert len(inventory) == 30490

    assert inventory[
        ["product_id", "store_id"]
    ].duplicated().sum() == 0

    assert inventory["hybrid_rop"].notna().all()

    assert inventory["avg_weekly_demand"].notna().all()

    assert data["summary"]["selected_policy"] == "Hybrid"

    print("Data loader validation passed.")
