from enum import Enum

class NotificationStatus(str, Enum):
    PENDING = "PENDING"             # powiadomienie oczekujące
    SENT = "SENT"                   # powiadomienie wysłane
    FAILED = "FAILED"               # powiadomienie nieudane
    CANCELLED = "CANCELLED"         # powiadomienie anulowane