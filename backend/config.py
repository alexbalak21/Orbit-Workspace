import os

def load():
    e = os.getenv
    return dict(SQLALCHEMY_DATABASE_URI=e("DATABASE_URL"), SECRET_KEY=e("SECRET_KEY"), SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=e("SESSION_COOKIE_SECURE", "true") == "true", APP_ENV=e("APP_ENV", "production"),
        FRONTEND_ORIGIN=e("FRONTEND_ORIGIN", "http://localhost:5000"), SMTP_HOST=e("SMTP_HOST"),
        SMTP_PORT=int(e("SMTP_PORT", "587")), SMTP_USER=e("SMTP_USER"), SMTP_PASSWORD=e("SMTP_PASSWORD"),
        MAIL_FROM=e("MAIL_FROM", "noreply@example.test"))
