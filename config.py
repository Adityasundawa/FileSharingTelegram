#(©)CodeXBotz




import os
import logging
from logging.handlers import RotatingFileHandler
from dotenv import load_dotenv

load_dotenv()


def required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise Exception(f"Missing required environment variable: {name}. Set it in your .env file.")
    return value


#Bot token @Botfather
TG_BOT_TOKEN = required_env("TG_BOT_TOKEN")

#Your API ID from my.telegram.org
APP_ID = int(required_env("APP_ID"))

#Your API Hash from my.telegram.org
API_HASH = required_env("API_HASH")

#Your db channel Id
CHANNEL_ID = int(required_env("CHANNEL_ID"))

#OWNER ID
OWNER_ID = int(required_env("OWNER_ID"))

#Port
PORT = os.environ.get("PORT", "8081")

#Database
DB_URI = os.environ.get("DATABASE_URL", "mongodb://localhost:27017")
DB_NAME = os.environ.get("DATABASE_NAME", "sukajepang")

#force sub channel id, if you want enable force sub
FORCE_SUB_CHANNEL = []
try:
    for x in (os.environ.get("FORCE_SUB_CHANNEL", "").split()):
        FORCE_SUB_CHANNEL.append(int(x))
except ValueError:
    raise Exception("Your FORCE_SUB_CHANNEL list does not contain valid integers.")



TG_BOT_WORKERS = int(os.environ.get("TG_BOT_WORKERS", "4"))

#daily download limit for non-premium users
DAILY_LIMIT = int(os.environ.get("DAILY_LIMIT", "2"))

#domain halaman verifikasi (LP), kosongkan untuk nonaktifkan fitur verifikasi
#boleh isi "example.com" atau "https://example.com/", dua-duanya dinormalisasi
VERIFY_DOMAIN = os.environ.get("VERIFY_DOMAIN", "").strip().rstrip("/")
if VERIFY_DOMAIN and not VERIFY_DOMAIN.startswith(("http://", "https://")):
    VERIFY_DOMAIN = "https://" + VERIFY_DOMAIN

#berapa hari akses premium didapat setelah verifikasi berhasil
VERIFY_PREMIUM_DAYS = int(os.environ.get("VERIFY_PREMIUM_DAYS", "1"))

#berapa detik user harus menunggu di halaman verifikasi
VERIFY_WAIT_SECONDS = int(os.environ.get("VERIFY_WAIT_SECONDS", "60"))

#berapa menit link verifikasi berlaku sebelum kadaluarsa
VERIFY_TOKEN_TTL_MINUTES = int(os.environ.get("VERIFY_TOKEN_TTL_MINUTES", "15"))

#start message
START_MSG = os.environ.get("START_MESSAGE", "Hello {first}\n\nI can store private files in Specified Channel and other users can access it from special link.")
try:
    ADMINS=[]
    for x in (os.environ.get("ADMINS", "").split()):
        ADMINS.append(int(x))
except ValueError:
        raise Exception("Your Admins list does not contain valid integers.")

#Force sub message
FORCE_MSG = os.environ.get("FORCE_SUB_MESSAGE", "Hello {first}\n\n<b>You need to join in my Channel/Group to use me\n\nKindly Please join Channel</b>")

#set your Custom Caption here, Keep None for Disable Custom Caption
CUSTOM_CAPTION = os.environ.get("CUSTOM_CAPTION", None)

#set True if you want to prevent users from forwarding files from bot
PROTECT_CONTENT = True if os.environ.get('PROTECT_CONTENT', "True") == "True" else False

#Set true if you want Disable your Channel Posts Share button
DISABLE_CHANNEL_BUTTON = os.environ.get("DISABLE_CHANNEL_BUTTON", None) == 'True'

BOT_STATS_TEXT = "<b>BOT UPTIME</b>\n{uptime}"
USER_REPLY_TEXT = "❌Don't send me messages directly I'm only File Share bot!"

ADMINS.append(OWNER_ID)

LOG_FILE_NAME = "filesharingbot.txt"

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt='%d-%b-%y %H:%M:%S',
    handlers=[
        RotatingFileHandler(
            LOG_FILE_NAME,
            maxBytes=50000000,
            backupCount=10
        ),
        logging.StreamHandler()
    ]
)
logging.getLogger("pyrogram").setLevel(logging.WARNING)


def LOGGER(name: str) -> logging.Logger:
    return logging.getLogger(name)
