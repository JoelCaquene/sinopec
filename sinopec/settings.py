"""
Django settings for sinopec project.
Pronto para produção no Render.com com domínio personalizado.
"""

from pathlib import Path
import os
import dj_database_url
from decouple import config

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
SECRET_KEY = config('SECRET_KEY')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=False, cast=bool)

# ======================================================================
# CONFIGURAÇÃO DOS HOSTS PERMITIDOS E CSRF
# ======================================================================

# 1. Inicializa a lista com os domínios fixos (Locais e Produção)
ALLOWED_HOSTS = [
    'www.ss-sinopecc.online',            # Domínio principal (com www)
    'ss-sinopecc.online',                # Domínio raiz
    'sinopec.onrender.com',              # Link padrão do Render (útil para testes)
    '127.0.0.1',
    'localhost',
]

# Origens confiáveis para CSRF (essencial para login, /admin/ e formulários em HTTPS)
CSRF_TRUSTED_ORIGINS = [
    'https://www.ss-sinopecc.online',
    'https://ss-sinopecc.online',
    'https://sinopec.onrender.com',
]

# 2. Cria a variável CUSTOM_DOMAINS com os mesmos dados para o teu loop não falhar
CUSTOM_DOMAINS = list(ALLOWED_HOSTS)

# 3. Puxa hosts extras do Render/Ambiente (.env) se existirem e adiciona-os
hosts_env = config('ALLOWED_HOSTS', default='')
if hosts_env:
    for host in hosts_env.split(','):
        clean_host = host.strip()
        if clean_host and clean_host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(clean_host)

# Puxa origens CSRF extras do Render/Ambiente (.env) se existirem
csrf_env = config('CSRF_TRUSTED_ORIGINS', default='')
if csrf_env:
    for origin in csrf_env.split(','):
        clean_origin = origin.strip()
        if clean_origin and clean_origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(clean_origin)

# 4. Garante que qualquer item em CUSTOM_DOMAINS está no ALLOWED_HOSTS (o teu loop original)
for domain in CUSTOM_DOMAINS:
    if domain not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(domain)

if not DEBUG:
    RENDER_EXTERNAL_HOSTNAME = os.environ.get('RENDER_EXTERNAL_HOSTNAME')
    if RENDER_EXTERNAL_HOSTNAME:
        if RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
        render_origin = f'https://{RENDER_EXTERNAL_HOSTNAME}'
        if render_origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(render_origin)

# Forçar abertura principal com www
PREPEND_WWW = False

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # WhiteNoise para arquivos estáticos
    'whitenoise.runserver_nostatic',

    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'sinopec.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'sinopec.wsgi.application'

# ======================================================================
# DATABASE (PostgreSQL no Render / SQLite local)
# ======================================================================
DATABASES = {
    'default': dj_database_url.config(
        default=config('DATABASE_URL', default=f'sqlite:///{BASE_DIR}/db.sqlite3'),
        conn_max_age=600
    )
}

# Internationalization
LANGUAGE_CODE = 'pt-br'
TIME_ZONE = 'Africa/Luanda'
USE_I18N = True
USE_TZ = True

# ======================================================================
# STATIC FILES (CSS, JS, Imagens do Sistema)
# ======================================================================
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']

# Armazenamento de arquivos estáticos (WhiteNoise com compressão)
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# ======================================================================
# MEDIA FILES (Uploads de usuários)
# ======================================================================
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

if not os.path.exists(MEDIA_ROOT):
    os.makedirs(MEDIA_ROOT)

# ======================================================================
# SEGURANÇA E REDIRECIONAMENTO (PRODUÇÃO)
# ======================================================================
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
AUTH_USER_MODEL = 'core.CustomUser'
LOGIN_URL = 'login'

if not DEBUG:
    # Essencial para o Render identificar o HTTPS vindo do proxy reversível
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True

    # Cookies seguros (impedem o roubo de sessões em redes públicas e reduzem CSRF)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    CSRF_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    CSRF_COOKIE_SAMESITE = 'Lax'

    # Proteções básicas contra ataques no navegador
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'
    X_FRAME_OPTIONS = 'DENY'  # Impede que o teu site seja colocado dentro de um <iframe> (evita Clickjacking)

    # HSTS (Ativar apenas quando o domínio personalizado e o SSL estiverem 100% ativos no Render)
    SECURE_HSTS_SECONDS = 31536000  # 1 ano
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    