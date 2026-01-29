"""Zamanlama ve mesaj gönderme mantığı."""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler
from slack_sdk import WebClient

from config import Config

STATE_FILE = Path(__file__).parent / "bot_state.json"


def load_state():
    """Bot durumunu dosyadan yükle."""
    if STATE_FILE.exists():
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"bot_stopped": False}


def save_state(state):
    """Bot durumunu dosyaya kaydet."""
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def stop_bot():
    """Botu durdur."""
    state = load_state()
    state["bot_stopped"] = True
    save_state(state)


def is_bot_stopped():
    """Bot durdurulmuş mu kontrol et."""
    return load_state().get("bot_stopped", False)


def get_next_business_day(from_date: datetime) -> datetime:
    """Verilen tarihten sonraki iş gününü hesapla (hafta sonları hariç)."""
    next_day = from_date + timedelta(days=1)
    while next_day.weekday() >= 5:  # 5=Saturday, 6=Sunday
        next_day += timedelta(days=1)
    return next_day


def get_random_time_today(start_hour: int, end_hour: int) -> datetime:
    """Belirtilen saat aralığında rastgele bir zaman döndür (bugün veya sonraki iş günü)."""
    now = datetime.now()

    # Bugün için zaman kaldı mı? (hafta sonu kontrolü)
    if now.weekday() < 5 and now.hour < end_hour and start_hour < end_hour:
        effective_start = max(start_hour, now.hour)
        if effective_start < end_hour:
            random_hour = random.randint(effective_start, end_hour - 1)
            random_minute = 0
            if random_hour > now.hour:
                random_minute = random.randint(0, 59)
            elif random_hour == now.hour:
                if now.minute < 59:
                    random_minute = random.randint(now.minute + 1, 59)
                elif now.hour + 1 < end_hour:
                    random_hour = now.hour + 1
                    random_minute = random.randint(0, 59)
                else:
                    pass  # Aşağıdaki next_day bloğuna düş
            random_second = random.randint(0, 59)
            run_time = now.replace(
                hour=random_hour, minute=random_minute, second=random_second, microsecond=0
            )
            if run_time > now:
                return run_time

    # Bugün için zaman kalmadı veya hafta sonu - sonraki iş günü
    next_day = get_next_business_day(now)
    random_hour = random.randint(start_hour, end_hour - 1) if end_hour > start_hour else start_hour
    random_minute = random.randint(0, 59)
    random_second = random.randint(0, 59)
    return next_day.replace(hour=random_hour, minute=random_minute, second=random_second, microsecond=0)


def create_message_blocks():
    """Mesaj ve butonları içeren Slack block'ları oluştur."""
    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": Config.MESSAGE_TEXT
            }
        },
        {
            "type": "actions",
            "block_id": "reminder_actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Ayarladım", "emoji": True},
                    "style": "primary",
                    "action_id": "ayarladim"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Bakıcam", "emoji": True},
                    "action_id": "bakicam"
                }
            ]
        }
    ]


def send_reminder_message(client: WebClient) -> tuple[str, str] | None:
    """
    Hatırlatma mesajını gönder.
    Returns: (channel_id, message_ts) veya None (hata durumunda)
    """
    try:
        # DM kanalı aç
        response = client.conversations_open(users=[Config.TARGET_USER_ID])
        channel_id = response["channel"]["id"]

        # Mesaj gönder
        result = client.chat_postMessage(
            channel=channel_id,
            text=Config.MESSAGE_TEXT,
            blocks=create_message_blocks()
        )

        return channel_id, result["ts"]
    except Exception as e:
        print(f"Mesaj gönderilirken hata: {e}")
        return None


def send_notification_to_user(client: WebClient, user_name: str):
    """Ayarladım bildirimini kullanıcıya DM olarak gönder."""
    try:
        response = client.conversations_open(users=[Config.NOTIFICATION_USER_ID])
        channel_id = response["channel"]["id"]
        client.chat_postMessage(
            channel=channel_id,
            text=f"✅ *{user_name}* görevini ayarladığını bildirdi."
        )
    except Exception as e:
        print(f"Bildirim gönderilirken hata: {e}")


# Global scheduler instance
scheduler = BackgroundScheduler()


def send_first_message_immediately(client: WebClient) -> bool:
    """İlk mesajı hemen gönder (deploy anında). Returns True if sent successfully."""
    if is_bot_stopped():
        return False
    result = send_reminder_message(client)
    return result is not None


def schedule_next_reminder(client: WebClient):
    """Bir sonraki hatırlatmayı planla."""
    if is_bot_stopped():
        return

    run_time = get_random_time_today(Config.START_HOUR, Config.END_HOUR)
    now = datetime.now()

    # Geçmiş bir zaman ise (bugün için zaman kalmadıysa) iş günü kontrolü
    if run_time <= now:
        run_time = get_next_business_day(now)
        run_time = run_time.replace(
            hour=random.randint(Config.START_HOUR, Config.END_HOUR - 1) if Config.END_HOUR > Config.START_HOUR else Config.START_HOUR,
            minute=random.randint(0, 59),
            second=random.randint(0, 59),
            microsecond=0
        )

    def job():
        if is_bot_stopped():
            return
        result = send_reminder_message(client)
        if result:
            # Mesaj gönderildi, bir sonraki gün için planlama yapma (kullanıcı yanıt verene kadar bekle)
            # Not: Yanıt gelene kadar bekleyeceğiz, bu yüzden burada yeni job eklemiyoruz
            pass

    scheduler.add_job(job, "date", run_date=run_time, id="reminder_job")
    print(f"Sonraki hatırlatma planlandı: {run_time.strftime('%Y-%m-%d %H:%M:%S')}")


def schedule_for_next_business_day(client: WebClient):
    """Ertesi iş günü için hatırlatma planla."""
    if is_bot_stopped():
        return

    next_day = get_next_business_day(datetime.now())
    run_time = next_day.replace(
        hour=random.randint(Config.START_HOUR, Config.END_HOUR - 1) if Config.END_HOUR > Config.START_HOUR else Config.START_HOUR,
        minute=random.randint(0, 59),
        second=random.randint(0, 59),
        microsecond=0
    )

    def job():
        if is_bot_stopped():
            return
        send_reminder_message(client)
        # Bir sonraki "bakıcam" için de planlama - aslında mesaj gönderildikten sonra
        # kullanıcı yanıt verene kadar bekleyeceğiz, bu yüzden burada ek planlama yok

    scheduler.add_job(job, "date", run_date=run_time, id="reminder_job")
    print(f"Ertesi iş günü hatırlatması planlandı: {run_time.strftime('%Y-%m-%d %H:%M:%S')}")


def cancel_all_jobs():
    """Tüm planlanmış işleri iptal et."""
    try:
        scheduler.remove_job("reminder_job")
    except Exception:
        pass
