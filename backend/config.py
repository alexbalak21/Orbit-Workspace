import os
from sqlalchemy import URL

def database_url():
    host, name, user = (os.getenv(k) for k in ("DB_URL", "DB_NAME", "DB_USER"))
    if not (host and name and user): return None
    # URL.create escapes characters such as @ : / in the password
    return URL.create("postgresql+psycopg", username=user, password=os.getenv("DB_PASSWORD") or None,
                      host=host, port=int(os.getenv("DB_PORT") or 5432), database=name)

def load():
    e = os.getenv
    return dict(DEMO_MODE=e("DEMO_MODE", "false") == "true", SQLALCHEMY_DATABASE_URI=database_url(), SECRET_KEY=e("SECRET_KEY"), SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=e("SESSION_COOKIE_SECURE", "true") == "true", APP_ENV=e("APP_ENV", "production"),
        FRONTEND_ORIGIN=e("FRONTEND_ORIGIN", "http://localhost:5000"), SMTP_HOST=e("SMTP_HOST"),
        SMTP_PORT=int(e("SMTP_PORT", "587")), SMTP_USER=e("SMTP_USER"), SMTP_PASSWORD=e("SMTP_PASSWORD"),
        MAIL_FROM=e("MAIL_FROM", "noreply@example.test"))
