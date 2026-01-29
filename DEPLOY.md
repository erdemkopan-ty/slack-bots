# Slack Hatırlatma Botu - Deployment Rehberi

Bu rehber, botu Railway veya Render üzerinde deploy etmenizi adım adım anlatır. Deploy edildiği anda ilk mesaj hemen gönderilir (`SEND_FIRST_MESSAGE_IMMEDIATELY=true` varsayılan).

---

## Ön Hazırlık (Bir kez yapılır)

### 1. Slack App Oluşturma

1. [Slack API - Create App](https://api.slack.com/apps?new_app=1) → **From a manifest**
2. Workspace seçin → **Next**
3. Projedeki `manifest.json` içeriğini yapıştırın → **Create**
4. **Install to Workspace** → Token'ları kopyalayın

### 2. Gerekli Token ve ID'ler

| Değişken | Nereden Alınır |
|----------|----------------|
| `SLACK_BOT_TOKEN` | OAuth & Permissions → Bot User OAuth Token (xoxb- ile başlar) |
| `SLACK_APP_TOKEN` | Basic Information → App-Level Tokens → connections:write (xapp- ile başlar) |
| `TARGET_USER_ID` | Slack'te kullanıcıya sağ tık → Copy member ID |
| `NOTIFICATION_USER_ID` | Bildirim alacak kişinin User ID'si |

### 3. Kodu GitHub'a Push Edin

```bash
cd slack-bots
git init
git add .
git commit -m "feat: initial slack reminder bot"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADI/slack-bots.git
git push -u origin main
```

---

## Seçenek A: Railway ile Deploy

Railway sürekli çalışan servisler için uygundur (WebSocket bağlantısı kesilmez).

### Adım 1: Railway Hesabı

1. [railway.app](https://railway.app) → **Login** (GitHub ile giriş)
2. **New Project** tıklayın

### Adım 2: Projeyi Bağla

1. **Deploy from GitHub repo** seçin
2. `slack-bots` reposunu seçin (veya fork ettiğiniz repo)
3. **Deploy Now** — Railway otomatik build eder

### Adım 3: Environment Variables

1. Deploy edilen servise tıklayın
2. **Variables** sekmesine gidin
3. **Add Variable** ile aşağıdakileri ekleyin:

```
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token
TARGET_USER_ID=U01234567
NOTIFICATION_USER_ID=U01234567
MESSAGE_TEXT=GP ekip etkinliğini ayarladın mı?
START_HOUR=9
END_HOUR=17
SEND_FIRST_MESSAGE_IMMEDIATELY=true
```

### Adım 4: Start Command Ayarı

1. **Settings** → **Deploy** bölümüne gidin
2. **Custom Start Command** alanına yazın: `python bot.py`
3. **Deploy** tetiklenir — bot başlar ve **ilk mesaj hemen gönderilir**

### Adım 5: Doğrulama

- Railway **Deployments** sekmesinde "Success" görmelisiniz
- Slack'te hedef kullanıcıya DM gelmiş olmalı
- Loglarda `İlk mesaj hemen gönderildi.` yazmalı

---

## Seçenek B: Render ile Deploy

Render'da **Background Worker** servisi kullanın (Web servisi değil).

### Adım 1: Render Hesabı

1. [render.com](https://render.com) → **Get Started** (GitHub ile)
2. **New +** → **Background Worker** seçin

### Adım 2: Repo Bağlama

1. **Connect a repository** → `slack-bots` reposunu bağlayın
2. Aşağıdaki ayarları yapın:

| Ayar | Değer |
|------|-------|
| **Name** | slack-reminder-bot |
| **Environment** | Python 3 |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python bot.py` |

### Adım 3: Environment Variables

**Environment** bölümünde **Add Environment Variable** ile ekleyin:

```
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token
TARGET_USER_ID=U01234567
NOTIFICATION_USER_ID=U01234567
MESSAGE_TEXT=GP ekip etkinliğini ayarladın mı?
START_HOUR=9
END_HOUR=17
SEND_FIRST_MESSAGE_IMMEDIATELY=true
```

### Adım 4: Deploy

1. **Create Background Worker** tıklayın
2. İlk deploy başlar — tamamlanınca bot çalışır ve **ilk mesaj hemen gönderilir**

### Not: Render Free Tier

Render ücretsiz planında Background Worker'lar 15 dakika inaktiviteden sonra uyuyabilir. Bu bot WebSocket kullandığı için **sürekli çalışmalı**. Ücretli plan (~$7/ay) veya Railway kullanmanız önerilir.

---

## Seçenek C: Kendi Sunucunuz (VPS)

DigitalOcean, Hetzner, Oracle Cloud Free Tier vb. üzerinde:

```bash
# Sunucuya bağlanın
ssh user@sunucu-ip

# Projeyi klonlayın
git clone https://github.com/KULLANICI_ADI/slack-bots.git
cd slack-bots

# Python venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# .env oluşturun
nano .env
# Değişkenleri yapıştırın, SEND_FIRST_MESSAGE_IMMEDIATELY=true ekleyin

# systemd servisi (opsiyonel - bot sürekli çalışsın)
sudo nano /etc/systemd/system/slack-bot.service
```

`slack-bot.service` içeriği:

```ini
[Unit]
Description=Slack Reminder Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/slack-bots
Environment="PATH=/home/ubuntu/slack-bots/.venv/bin"
ExecStart=/home/ubuntu/slack-bots/.venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable slack-bot
sudo systemctl start slack-bot
# İlk mesaj hemen gönderilir
```

---

## Özet Checklist

- [ ] Slack App oluşturuldu, manifest kullanıldı
- [ ] Socket Mode açık, App-Level Token alındı
- [ ] Bot workspace'e yüklendi
- [ ] TARGET_USER_ID ve NOTIFICATION_USER_ID kopyalandı
- [ ] Kod GitHub'a push edildi
- [ ] Railway/Render'da repo bağlandı
- [ ] Tüm environment variable'lar eklendi
- [ ] `SEND_FIRST_MESSAGE_IMMEDIATELY=true` ayarlandı
- [ ] Deploy başarılı — Slack'te ilk mesaj geldi ✅

---

## Sorun Giderme

### "İlk mesaj gelmedi"
- Logları kontrol edin (Railway: Deployments → View Logs)
- `TARGET_USER_ID` doğru mu? Slack'te kullanıcıya sağ tık → Copy member ID
- Bot kullanıcıya DM açma iznine sahip mi? OAuth scopes: `im:write`, `im:read`

### "Bot bağlantı hatası veriyor"
- `SLACK_APP_TOKEN` xapp- ile mi başlıyor?
- Socket Mode açık mı? Slack API → Socket Mode → Enable

### "Ayarladım sonrası yeniden başlatmak"
- `bot_state.json` dosyasını silin veya deploy platformunda environment'a `BOT_STATE_RESET=true` ekleyip yeniden deploy edin (bu özellik eklenebilir)
