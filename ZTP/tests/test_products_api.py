def build_product_payload(name: str) -> dict:
    return {
        "name": name,
        "category_id": 1,
        "price": 4500.00,
        "available_pieces": 10
    }

def test_get_products_returns_200_and_non_empty_list(client):
    """TEST: Pobieranie listy produktów.
    Sprawdza, czy endpoint zwraca status 200 i czy struktura danych jest poprawna.
    """
    response = client.get("/api/v1/products")

    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    first = data[0]
    assert "id" in first
    assert "name" in first
    assert "price" in first
    assert "available_pieces" in first
    assert "category" in first


def test_post_products_creates_product_and_history_entry(client, unique_product_name):
    """TEST: Tworzenie produktu (POST) + Historia (CREATE).
    Sprawdza poprawną ścieżkę tworzenia produktu oraz czy w historii zapisała się akcja CREATE.
    """
    payload = build_product_payload(unique_product_name)

    create_response = client.post("/api/v1/products", json=payload)

    assert create_response.status_code == 201
    created = create_response.json()

    assert created["name"] == payload["name"]
    assert created["price"] == payload["price"]
    assert created["available_pieces"] == payload["available_pieces"]
    assert created["category"]["id"] == payload["category_id"]

    product_id = created["id"]

    history_response = client.get(f"/api/v1/products/{product_id}/history")
    assert history_response.status_code == 200

    history = history_response.json()
    assert isinstance(history, list)
    assert len(history) >= 1

    latest_entry = history[0]
    assert latest_entry["product_id"] == product_id
    assert latest_entry["action"] == "CREATE"
    assert latest_entry["previous_state"] == {}
    assert latest_entry["current_state"]["name"] == payload["name"]
    assert latest_entry["current_state"]["price"] == payload["price"]


def test_put_products_updates_fields_and_saves_history(client, unique_product_name):
    """TEST: Aktualizacja produktu (PUT) + Historia (REPLACE).
    Sprawdza poprawną zmianę danych oraz czy historia poprawnie rejestruje stan przed i po modyfikacji.
    """
    create_payload = build_product_payload(unique_product_name)
    create_response = client.post("/api/v1/products", json=create_payload)
    assert create_response.status_code == 201

    created_product = create_response.json()
    product_id = created_product["id"]

    put_payload = {
        "name": unique_product_name,
        "category_id": 1,
        "price": 5000.00,
        "available_pieces": 25
    }

    put_response = client.put(f"/api/v1/products/{product_id}", json=put_payload)

    assert put_response.status_code == 200
    updated = put_response.json()

    assert updated["id"] == product_id
    assert updated["name"] == create_payload["name"]
    assert updated["price"] == put_payload["price"]
    assert updated["available_pieces"] == put_payload["available_pieces"]

    history_response = client.get(f"/api/v1/products/{product_id}/history")
    assert history_response.status_code == 200

    history = history_response.json()
    assert len(history) >= 2

    latest_entry = history[0]
    create_entry = history[1]

    assert latest_entry["action"] == "REPLACE"
    assert latest_entry["previous_state"]["price"] == create_payload["price"]
    assert latest_entry["current_state"]["price"] == put_payload["price"]
    assert latest_entry["previous_state"]["available_pieces"] == create_payload["available_pieces"]
    assert latest_entry["current_state"]["available_pieces"] == put_payload["available_pieces"]

    assert create_entry["action"] == "CREATE"


def test_post_products_rejects_forbidden_name_phrase(client, unique_product_name):
    """TEST WALIDACJI: Zakazane słowa.
    Sprawdza, czy system odrzuci produkt zawierający niedozwolone frazy (np. 'Kradziony').
    """
    payload = build_product_payload(unique_product_name)
    payload["name"] = "Kradziony PC"

    response = client.post("/api/v1/products", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert "zawiera zakazane słowo" in body["detail"]


def test_post_products_rejects_name_with_invalid_length(client):
    """TEST WALIDACJI: Długość nazwy.
    Sprawdza, czy nazwa produktu krótsza niż 3 znaki zostanie odrzucona.
    """
    payload = build_product_payload("Tv")

    response = client.post("/api/v1/products", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert "długość od 3 do 20 znaków" in body["detail"]


def test_post_products_rejects_price_out_of_range_for_category(client, unique_product_name):
    """TEST WALIDACJI: Zakres ceny dla kategorii.
    Sprawdza, czy system zablokuje cenę, która nie mieści się w widełkach zdefiniowanych dla kategorii.
    """
    payload = build_product_payload(unique_product_name)
    payload["category_id"] = 1
    payload["price"] = 5.00

    response = client.post("/api/v1/products", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert "wykracza poza zakres dopuszczalny" in body["detail"]


def test_delete_products_returns_204_and_product_is_no_longer_available(client, unique_product_name):
    """TEST: Usuwanie produktu (DELETE).
    Sprawdza, czy po usunięciu zasób zwraca 404 przy próbie pobrania.
    """
    create_payload = build_product_payload(unique_product_name)
    create_response = client.post("/api/v1/products", json=create_payload)
    assert create_response.status_code == 201

    product_id = create_response.json()["id"]

    delete_response = client.delete(f"/api/v1/products/{product_id}")
    assert delete_response.status_code == 204
    assert delete_response.text == ""

    get_response = client.get(f"/api/v1/products/{product_id}")
    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Product not found"