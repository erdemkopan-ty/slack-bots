"""Bot konfigürasyonu."""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Bot ayarları."""
    SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN", "")
    SLACK_APP_TOKEN = os.getenv("SLACK_APP_TOKEN", "")  # Socket Mode için
    TARGET_USER_ID = os.getenv("TARGET_USER_ID", "")
    MESSAGE_TEXT = os.getenv("MESSAGE_TEXT", "Merhaba! Lütfen görevini tamamladığında bana haber ver.")
    START_HOUR = int(os.getenv("START_HOUR", "9"))
    END_HOUR = int(os.getenv("END_HOUR", "17"))
    NOTIFICATION_USER_ID = os.getenv("NOTIFICATION_USER_ID", "")
    # True ise bot başladığında ilk mesaj hemen gönderilir (deploy anında mesaj için)
    SEND_FIRST_MESSAGE_IMMEDIATELY = os.getenv("SEND_FIRST_MESSAGE_IMMEDIATELY", "true").lower() in ("true", "1", "yes")
