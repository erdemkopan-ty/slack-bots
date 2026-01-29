# Slack Hatırlatma Botu

Belirlediğiniz saat aralığında rastgele bir anda hedef kişiye mesaj gönderen ve yanıta göre farklı aksiyonlar alan Slack botu.

## Özellikler

- **Zamanlı mesaj**: Gün içinde belirlediğiniz saat aralığında (örn: 09:00-17:00) rastgele bir anda DM gönderir
- **İki yanıt seçeneği**:
  - **Ayarladım**: Bildirim kullanıcısına DM gönderir, bot durur ve bir daha mesaj atmaz
  - **Bakıcam**: Ertesi iş gününde tekrar hatırlatma mesajı gönderir
- **İş günü desteği**: Hafta sonları otomatik atlanır

## Kurulum

### 1. Slack App Oluşturma (Manifest ile - ÖNERİLEN)

**"not configured with a bot" hatasını önlemek için** uygulamayı manifest ile oluşturun:

1. [Slack API - Create App](https://api.slack.com/apps?new_app=1) sayfasına gidin
2. **"From a manifest"** seçeneğini işaretleyin (From scratch DEĞİL!)
3. Workspace seçin → **Next**
4. **manifest.json** dosyasının içeriğini kopyalayıp yapıştırın
5. **Next** → **Create** tıklayın

Bu yöntem bot kullanıcısını otomatik yapılandırır.

---

**Alternatif: Mevcut uygulamayı düzeltme**

Zaten "From scratch" ile oluşturduysanız:

1. [Slack API](https://api.slack.com/apps) → Uygulamanızı seçin
2. Sol menüden **"App Manifest"** bölümüne gidin
3. Mevcut manifest'e `features.bot_user` ekleyin:
```json
"bot_user": {
  "display_name": "Hatirlatma Botu",
  "always_online": true
}
```
4. **Save Changes** tıklayın
5. Tekrar **Install to Workspace** deneyin

### 2. Bot İzinleri (manifest ile oluşturduysanız zaten ekli)

Manifest ile oluşturduysanız scopes zaten tanımlı. Manuel eklemeniz gerekiyorsa **OAuth & Permissions** → **Bot Token Scopes**:
- `chat:write`, `chat:write.public`, `channels:read`, `users:read`, `im:write`, `im:read`

### 3. Socket Mode Aktifleştirme

Manifest ile oluşturduysanız Socket Mode zaten açık. Sadece **App-Level Token** oluşturun:

1. **Basic Information** sayfasına gidin
2. **App-Level Tokens** bölümünde **Generate Token and Scopes**
3. `connections:write` scope ekleyin → **Generate**
4. Token'ı kopyalayın (xapp- ile başlar)

### 4. Interactivity (manifest ile zaten açık)

Manifest ile oluşturduysanız zaten etkin. Manuel: **Interactivity & Shortcuts** → Interactivity açın.

### 5. App'i Workspace'e Yükleme

1. "Install App" bölümüne gidin
2. Workspace'e yükleyin
3. "Bot User OAuth Token" kopyalayın (xoxb- ile başlar)

### 6. ID'leri Bulma

- **User ID**: Slack'te kullanıcıya sağ tık → "Copy member ID"

### 7. Proje Kurulumu

```bash
cd slack-bots
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp config.example.env .env
```

### 8. .env Dosyasını Düzenleyin

```env
SLACK_BOT_TOKEN=xoxb-your-bot-token
SLACK_APP_TOKEN=xapp-your-app-token
TARGET_USER_ID=U01234567
MESSAGE_TEXT=Merhaba! Lütfen görevini tamamladığında bana haber ver.
START_HOUR=9
END_HOUR=17
NOTIFICATION_USER_ID=U01234567
```

## Çalıştırma

```bash
python bot.py
```

Bot başladığında:
1. Belirlediğiniz saat aralığında rastgele bir anda hedef kullanıcıya DM gönderir
2. Kullanıcı "Ayarladım" veya "Bakıcam" butonuna tıklar
3. **Ayarladım** → Bildirim kullanıcısına DM, bot durur
4. **Bakıcam** → Ertesi iş günü tekrar mesaj

## Sorun Giderme

### "This app is not currently configured with a bot" hatası

**En kolay çözüm:** Mevcut uygulamayı silip manifest ile yeniden oluşturun:

1. [Slack API](https://api.slack.com/apps) → Uygulamanızı silin (Settings → Delete App)
2. [Yeni uygulama oluşturun](https://api.slack.com/apps?new_app=1) → **"From a manifest"** seçin
3. Projedeki `manifest.json` dosyasının içeriğini kopyalayıp yapıştırın
4. Create → Install to Workspace

**Mevcut uygulamayı düzeltmek için:**

1. [Slack API](https://api.slack.com/apps) → Uygulamanızı seçin
2. Sol menüden **"App Manifest"** bölümüne gidin
3. `features` bölümüne şunu ekleyin (yoksa):
```json
"bot_user": {
  "display_name": "Hatirlatma Botu",
  "always_online": true
}
```
4. **Save Changes** → Tekrar **Install to Workspace** deneyin

## Botu Yeniden Başlatma

"Ayarladım" seçildikten sonra bot durur. Yeniden kullanmak için:

```bash
rm bot_state.json
python bot.py
```

## Deployment

Deploy ettiğiniz anda ilk mesajın hemen gönderilmesi için `SEND_FIRST_MESSAGE_IMMEDIATELY=true` ayarlayın (varsayılan).

**Adım adım deployment rehberi:** [DEPLOY.md](DEPLOY.md) — Railway, Render ve VPS kurulumu

## Dosya Yapısı

```
slack-bots/
├── bot.py           # Ana uygulama, Slack event handler'ları
├── config.py        # Konfigürasyon yükleme
├── scheduler.py     # Zamanlama ve mesaj gönderme mantığı
├── manifest.json    # Slack App manifest (bot yapılandırması dahil)
├── requirements.txt
├── Procfile         # Railway/Render için
├── runtime.txt      # Python versiyonu
├── config.example.env
├── DEPLOY.md        # Deployment rehberi
├── .env             # Kendi ayarlarınız (git'e eklenmez)
└── bot_state.json   # Bot durumu (git'e eklenmez)
```
