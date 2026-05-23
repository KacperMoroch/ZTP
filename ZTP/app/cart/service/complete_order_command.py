class CompleteOrderCommand:
    command_name = "CompleteOrderCommand"

    def __init__(
        self,
        user_id: int,
        order_id: int,
        idempotency_key: str,
        user_email: str,
        notify_email: bool = True,
        notify_push: bool = True,
    ):
        self.user_id = user_id
        self.order_id = order_id
        self.idempotency_key = idempotency_key
        self.user_email = user_email
        self.notify_email = notify_email
        self.notify_push = notify_push