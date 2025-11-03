"""
Django settings for ecommerce_project project.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

# Charger le fichier .env
load_dotenv()
# === Répertoires de base ===
BASE_DIR = Path(__file__).resolve().parent.parent


# === Sécurité ===
SECRET_KEY = 'django-insecure-t@92mzat7_bezwmgp5d^o3f(ori6)aqovji0d*mtq$h(^wk9bk'
DEBUG = True
ALLOWED_HOSTS = []


# === Applications installées ===
INSTALLED_APPS = [
    # 🧩 Thème d'administration moderne (doit précéder admin)
    "unfold",

    # 🔧 Apps Django natives
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
      'django.contrib.humanize',

    # 🧠 Tes applications du projet
    "account",
    "products",
    "orders",
    "cart",
]


# === Middleware ===
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# === Configuration du thème UNFOLD ===
UNFOLD = {
    "SITE_TITLE": "MyShop Admin",
    "SITE_HEADER": "Tableau de bord MyShop",
    "SITE_ICON": "fas fa-shopping-bag",
    "SHOW_HISTORY": True,

    "COLORS": {
        "primary": {
            50: "#eff6ff", 100: "#dbeafe", 200: "#bfdbfe", 300: "#93c5fd",
            400: "#60a5fa", 500: "#3b82f6", 600: "#2563eb", 700: "#1d4ed8",
            800: "#1e40af", 900: "#1e3a8a", 950: "#172554",
        },
        "secondary": {
            50: "#faf5ff", 100: "#f3e8ff", 200: "#e9d5ff", 300: "#d8b4fe",
            400: "#c084fc", 500: "#a855f7", 600: "#9333ea", 700: "#7e22ce",
            800: "#6b21a8", 900: "#581c87", 950: "#3b0764",
        },
    },
}


# === URLs principales ===
ROOT_URLCONF = "ecommerce_project.urls"


# === Templates ===
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# === WSGI ===
WSGI_APPLICATION = "ecommerce_project.wsgi.application"


# === Base de données ===
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# === Validation des mots de passe ===
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# === Modèle utilisateur personnalisé ===
AUTH_USER_MODEL = "account.User"


# === Internationalisation ===
LANGUAGE_CODE = "fr"
TIME_ZONE = "Africa/Abidjan"
USE_I18N = True
USE_TZ = True


# === Fichiers statiques ===
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"


# === Fichiers médias ===
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# === Authentification (redirections) ===
LOGIN_URL = "account:login"
LOGOUT_REDIRECT_URL = "account:login"
LOGIN_REDIRECT_URL = "index"


EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER


