import pytest

from tests.conftest import DEFAULT_ORDER

ALL_STATUSES = ["requested", "in_progress", "live", "verified", "failed"]


# -- Creation ---------------------------------------------------------------


def test_create_valid_order_returns_201_with_requested_status(client):
    response = client.post("/orders", json=DEFAULT_ORDER)

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "requested"
    assert body["client_name"] == DEFAULT_ORDER["client_name"]
    assert body["target_url"] == DEFAULT_ORDER["target_url"]
    assert body["link_type"] == DEFAULT_ORDER["link_type"]
    assert body["price"] == DEFAULT_ORDER["price"]
    assert isinstance(body["id"], int)


def test_create_ignores_client_supplied_status(client):
    payload = {**DEFAULT_ORDER, "status": "verified"}

    response = client.post("/orders", json=payload)

    assert response.status_code == 201
    assert response.json()["status"] == "requested"


def test_create_invalid_link_type_returns_422(client):
    payload = {**DEFAULT_ORDER, "link_type": "banner_ad"}

    response = client.post("/orders", json=payload)

    assert response.status_code == 422


@pytest.mark.parametrize("price", [0, -5])
def test_create_non_positive_price_returns_422(client, price):
    payload = {**DEFAULT_ORDER, "price": price}

    response = client.post("/orders", json=payload)

    assert response.status_code == 422


def test_create_empty_client_name_returns_422(client):
    payload = {**DEFAULT_ORDER, "client_name": ""}

    response = client.post("/orders", json=payload)

    assert response.status_code == 422


# -- Listing / filtering ------------------------------------------------------


def test_list_returns_all_created_orders(client, create_order):
    created = [
        create_order(client_name="A", link_type="guest_post"),
        create_order(client_name="B", link_type="niche_edit"),
        create_order(client_name="C", link_type="guest_post"),
    ]
    created_ids = {order["id"] for order in created}

    response = client.get("/orders")

    assert response.status_code == 200
    returned_ids = {order["id"] for order in response.json()}
    assert returned_ids == created_ids


def test_filter_by_status_only(client, create_order):
    requested_order = create_order(client_name="Requested")
    in_progress_order = create_order(client_name="InProgress")
    client.patch(
        f"/orders/{in_progress_order['id']}/status",
        json={"new_status": "in_progress"},
    )

    response = client.get("/orders", params={"status": "requested"})

    assert response.status_code == 200
    ids = {order["id"] for order in response.json()}
    assert requested_order["id"] in ids
    assert in_progress_order["id"] not in ids


def test_filter_by_link_type_only(client, create_order):
    guest_post_order = create_order(client_name="GP", link_type="guest_post")
    niche_edit_order = create_order(client_name="NE", link_type="niche_edit")

    response = client.get("/orders", params={"link_type": "niche_edit"})

    assert response.status_code == 200
    ids = {order["id"] for order in response.json()}
    assert niche_edit_order["id"] in ids
    assert guest_post_order["id"] not in ids


def test_filter_by_status_and_link_type_combined(client, create_order):
    match = create_order(client_name="Match", link_type="niche_edit")
    wrong_link_type = create_order(client_name="WrongType", link_type="guest_post")
    wrong_status = create_order(client_name="WrongStatus", link_type="niche_edit")
    client.patch(
        f"/orders/{wrong_status['id']}/status", json={"new_status": "in_progress"}
    )

    response = client.get(
        "/orders", params={"status": "requested", "link_type": "niche_edit"}
    )

    assert response.status_code == 200
    ids = {order["id"] for order in response.json()}
    assert ids == {match["id"]}
    assert wrong_link_type["id"] not in ids
    assert wrong_status["id"] not in ids


def test_filter_invalid_status_returns_422(client):
    response = client.get("/orders", params={"status": "banana"})

    assert response.status_code == 422


def test_list_orders_newest_first(client, create_order):
    first = create_order(client_name="First")
    second = create_order(client_name="Second")
    third = create_order(client_name="Third")

    response = client.get("/orders")

    ids = [order["id"] for order in response.json()]
    assert ids.index(third["id"]) < ids.index(second["id"]) < ids.index(first["id"])


# -- Transitions through the API ---------------------------------------------


def test_full_happy_path_transition(client, create_order):
    order = create_order()
    order_id = order["id"]

    response = client.patch(
        f"/orders/{order_id}/status", json={"new_status": "in_progress"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"

    response = client.patch(
        f"/orders/{order_id}/status", json={"new_status": "live"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "live"

    response = client.patch(
        f"/orders/{order_id}/status", json={"new_status": "verified"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "verified"


def test_skip_ahead_transition_returns_409_with_no_partial_write(
    client, create_order
):
    order = create_order()
    order_id = order["id"]

    response = client.patch(
        f"/orders/{order_id}/status", json={"new_status": "live"}
    )

    assert response.status_code == 409

    listed = client.get("/orders").json()
    persisted = next(o for o in listed if o["id"] == order_id)
    assert persisted["status"] == "requested"


@pytest.mark.parametrize("target_status", ALL_STATUSES)
def test_verified_is_terminal(client, create_order, target_status):
    order = create_order()
    order_id = order["id"]
    client.patch(f"/orders/{order_id}/status", json={"new_status": "in_progress"})
    client.patch(f"/orders/{order_id}/status", json={"new_status": "live"})
    client.patch(f"/orders/{order_id}/status", json={"new_status": "verified"})

    response = client.patch(
        f"/orders/{order_id}/status", json={"new_status": target_status}
    )

    assert response.status_code == 409


@pytest.mark.parametrize("target_status", ALL_STATUSES)
def test_failed_is_terminal(client, create_order, target_status):
    order = create_order()
    order_id = order["id"]
    client.patch(f"/orders/{order_id}/status", json={"new_status": "failed"})

    response = client.patch(
        f"/orders/{order_id}/status", json={"new_status": target_status}
    )

    assert response.status_code == 409


def test_patch_nonexistent_order_returns_404(client):
    response = client.patch(
        "/orders/999999/status", json={"new_status": "in_progress"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Order not found"
