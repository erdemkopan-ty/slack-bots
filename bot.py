"""Slack hatırlatma botu - Ana uygulama."""
import logging
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from config import Config
from scheduler import (
    cancel_all_jobs,
    is_bot_stopped,
    load_state,
    save_state,
    schedule_for_next_business_day,
    schedule_next_reminder,
    send_first_message_immediately,
    send_notification_to_user,
    scheduler,
    stop_bot,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Socket Mode ile Slack Bolt App (ngrok gerektirmez)
app = App(token=Config.SLACK_BOT_TOKEN)


@app.action("ayarladim")
def handle_ayarladim(ack, body, client):
    """'Ayarladım' butonuna tıklandığında: bildirim gönder, botu durdur."""
    ack()

    user_id = body["user"]["id"]
    user_name = body["user"].get("real_name", body["user"].get("name", "Kullanıcı"))

    # Mesajı güncelle - butonları kaldır
    try:
        client.chat_update(
            channel=body["channel"]["id"],
            ts=body["message"]["ts"],
            text="Teşekkürler! ✅",
            blocks=[
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"*{user_name}* ayarladığını bildirdi. Teşekkürler! ✅"
                    }
                }
            ]
        )
    except Exception as e:
        logger.error(f"Mesaj güncellenirken hata: {e}")

    # Bildirimi kullanıcıya DM olarak gönder
    send_notification_to_user(client, user_name)

    # Botu durdur
    stop_bot()
    cancel_all_jobs()

    logger.info(f"Bot durduruldu. {user_name} ayarladığını bildirdi.")


@app.action("bakicam")
def handle_bakicam(ack, body, client):
    """'Bakıcam' butonuna tıklandığında: mesajı güncelle, ertesi iş günü planla."""
    ack()

    user_name = body["user"].get("real_name", body["user"].get("name", "Kullanıcı"))

    # Mesajı güncelle
    try:
        client.chat_update(
            channel=body["channel"]["id"],
            ts=body["message"]["ts"],
            text="Tamam, yarın tekrar hatırlatacağım.",
            blocks=[
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"Tamam *{user_name}*, ertesi iş günü tekrar hatırlatacağım. 📅"
                    }
                }
            ]
        )
    except Exception as e:
        logger.error(f"Mesaj güncellenirken hata: {e}")

    # Ertesi iş günü için planla
    schedule_for_next_business_day(client)

    logger.info(f"Ertesi iş günü hatırlatması planlandı. Kullanıcı: {user_name}")


def start_scheduler():
    """Scheduler'ı başlat ve ilk hatırlatmayı planla veya hemen gönder."""
    if is_bot_stopped():
        logger.info("Bot durdurulmuş durumda. Yeni hatırlatma planlanmayacak.")
        return

    client = app.client
    scheduler.start()

    if Config.SEND_FIRST_MESSAGE_IMMEDIATELY:
        if send_first_message_immediately(client):
            logger.info("İlk mesaj hemen gönderildi.")
        else:
            logger.warning("İlk mesaj gönderilemedi, zamanlanmış hatırlatma planlanıyor.")
            schedule_next_reminder(client)
    else:
        schedule_next_reminder(client)
        logger.info("Scheduler başlatıldı. İlk hatırlatma planlandı.")


def main():
    """Botu başlat."""
    if not Config.SLACK_BOT_TOKEN:
        logger.error("SLACK_BOT_TOKEN ayarlanmamış! config.example.env dosyasını .env olarak kopyalayıp doldurun.")
        return

    if not Config.SLACK_APP_TOKEN:
        logger.error("SLACK_APP_TOKEN ayarlanmamış! Socket Mode için gerekli.")
        return

    if not Config.TARGET_USER_ID:
        logger.error("TARGET_USER_ID ayarlanmamış!")
        return

    if not Config.NOTIFICATION_USER_ID:
        logger.error("NOTIFICATION_USER_ID ayarlanmamış!")
        return

    # Scheduler'ı başlat
    start_scheduler()

    # Socket Mode handler - Slack ile WebSocket üzerinden bağlanır
    handler = SocketModeHandler(app, Config.SLACK_APP_TOKEN)
    logger.info("Bot başlatıldı. Çalışıyor...")
    handler.start()


if __name__ == "__main__":
    main()
