def test_create_notification_past_date_validation(client):
    """Testuje, czy API odrzuca powiadomienia z datą w przeszłości."""
    payload = {
        "content": "Test walidacji",
        "channel": "EMAIL",
        "recipient": "test@test.pl",
        "scheduled_at": "2020-01-01T12:00:00",
        "timezone": "Europe/Warsaw"
    }
    response = client.post("/api/v1/notifications", json=payload)
    assert response.status_code == 422


def test_create_notification_invalid_timezone_validation(client):
    """Testuje odrzucenie nieistniejącej strefy czasowej."""
    payload = {
        "content": "Test złej strefy",
        "channel": "EMAIL",
        "recipient": "test@test.pl",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": "Nieznana/Strefa"
    }
    response = client.post("/api/v1/notifications", json=payload)
    assert response.status_code == 422


def test_create_notification_empty_timezone_validation(client):
    """Testuje odrzucenie pustej strefy czasowej."""
    payload = {
        "content": "Test pustej strefy",
        "channel": "EMAIL",
        "recipient": "test@test.pl",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": ""
    }
    response = client.post("/api/v1/notifications", json=payload)
    assert response.status_code == 422


def test_create_notification_empty_content_or_recipient(client):
    """Testuje odrzucenie powiadomienia z pustą treścią lub odbiorcą."""
    payload_empty_content = {
        "content": "",
        "channel": "EMAIL",
        "recipient": "test@test.pl",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": "Europe/Warsaw"
    }
    assert client.post("/api/v1/notifications", json=payload_empty_content).status_code == 422

    payload_empty_recipient = {
        "content": "Ważna treść",
        "channel": "EMAIL",
        "recipient": "",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": "Europe/Warsaw"
    }
    assert client.post("/api/v1/notifications", json=payload_empty_recipient).status_code == 422

def test_state_machine_invalid_transition(client):
    """Testuje, czy maszyna stanów blokuje przejście ze stanu końcowego."""
    payload = {
        "content": "Test maszyny stanów",
        "channel": "EMAIL",
        "recipient": "test@test.pl",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": "Europe/Warsaw"
    }
    create_resp = client.post("/api/v1/notifications", json=payload)
    notif_id = create_resp.json()["id"]

    patch_resp = client.patch(f"/api/v1/notifications/{notif_id}/status", json={"status": "CANCELLED"})
    assert patch_resp.status_code == 200

    invalid_patch_resp = client.patch(f"/api/v1/notifications/{notif_id}/status", json={"status": "SENT"})
    assert invalid_patch_resp.status_code == 422

def test_create_and_get_notification(client):
    """Testuje poprawne tworzenie (POST) oraz pobieranie (GET) powiadomień."""
    payload = {
        "content": "Test poprawnego dodania",
        "channel": "PUSH",
        "recipient": "test_channel",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": "Europe/Warsaw"
    }
    post_response = client.post("/api/v1/notifications", json=payload)
    
    assert post_response.status_code == 201
    data = post_response.json()
    assert "id" in data
    assert data["status"] == "PENDING"
    
    notif_id = data["id"]

    get_all_response = client.get("/api/v1/notifications")
    assert get_all_response.status_code == 200
    assert isinstance(get_all_response.json(), list)

    get_one_response = client.get(f"/api/v1/notifications/{notif_id}")
    assert get_one_response.status_code == 200
    assert get_one_response.json()["content"] == "Test poprawnego dodania"

def test_send_now_endpoint(client):
    """Testuje ręczne wymuszenie wysyłki powiadomienia (send-now)."""
    payload = {
        "content": "Test send-now",
        "channel": "EMAIL",
        "recipient": "test@test.pl",
        "scheduled_at": "2030-01-01T12:00:00",
        "timezone": "Europe/Warsaw"
    }
    create_resp = client.post("/api/v1/notifications", json=payload)
    notif_id = create_resp.json()["id"]

    send_resp = client.post(f"/api/v1/notifications/{notif_id}/send-now")
    
    assert send_resp.status_code == 200
    assert send_resp.json()["status"] in ["SENT", "FAILED"]


def test_process_ready_endpoint(client):
    """Testuje endpoint odpowiedzialny za przetwarzanie wsadowe (process-ready)."""
    resp = client.post("/api/v1/notifications/process-ready")
    
    assert resp.status_code == 200
    assert "processed_count" in resp.json()
    assert isinstance(resp.json()["processed_count"], int)