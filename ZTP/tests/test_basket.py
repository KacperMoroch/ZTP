import pytest
import time
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy import event
from app.main import app
from app.REST.data.database import get_db, engine
from app.notifications.model.notification_orm import NotificationORM

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture()
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    session.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def restart_savepoint(session_obj, transaction_obj):
        if transaction_obj.nested and not transaction_obj._parent.nested:
            session_obj.begin_nested()

    def override_get_db():
        yield session

    app.dependency_overrides[get_db] = override_get_db

    yield session

    session.close()
    transaction.rollback()
    connection.close()
    app.dependency_overrides.clear()

@pytest.fixture()
def client(db_session):
    return TestClient(app)

def test_full_basket_flow(client, db_session):
    unique_email = f"test_{int(time.time())}@test.com"
    idemp_key_1 = f"test-key-1-{int(time.time())}"
    idemp_key_2 = f"test-key-2-{int(time.time())}"

    register_response = client.post(
        "/auth/register",
        json={
            "email": unique_email,
            "password": "Password1!",
            "password_confirmation": "Password1!", 
            "first_name": "Test",
            "last_name": "Test"
        }
    )
    assert register_response.status_code in [200, 201]

    login_response = client.post(
        "/auth/login",
        json={"email": unique_email, "password": "Password1!"}
    )
    assert login_response.status_code == 200
    
    token = login_response.cookies.get("auth_token")
    client.cookies = {"auth_token": token}

    cart_add_response = client.post(
        "/cart/items",
        json={"product_id": 3, "quantity": 1}
    )
    assert cart_add_response.status_code == 200

    checkout_response = client.post(
        "/cart/checkout"
    )
    assert checkout_response.status_code == 200
    order_id = checkout_response.json()["id"]
    assert checkout_response.json()["status"] == "PENDING"

    complete_response_1 = client.post(
        f"/orders/{order_id}/complete",
        headers={"Idempotency-Key": idemp_key_1}
    )
    assert complete_response_1.status_code == 200
    assert complete_response_1.json()["status"] == "COMPLETED"

    complete_response_2 = client.post(
        f"/orders/{order_id}/complete",
        headers={"Idempotency-Key": idemp_key_1}
    )
    assert complete_response_2.status_code == 200

    complete_response_error = client.post(
        f"/orders/{order_id}/complete",
        headers={"Idempotency-Key": idemp_key_2}
    )
    assert complete_response_error.status_code == 400

    notifications = db_session.query(NotificationORM).all()
    
    assert len(notifications) >= 2, "Brak powiadomień w bazie danych!"
    
    channels = [notification.channel for notification in notifications]
    
    assert "EMAIL" in channels, "System nie utworzył powiadomienia typu EMAIL!"
    assert "PUSH" in channels, "System nie utworzył powiadomienia typu PUSH!"