import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "quizsite.settings")

# Vercel expects an `app` callable for WSGI-based deployments.
app = get_wsgi_application()
