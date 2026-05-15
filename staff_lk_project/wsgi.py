import os

from django.core.wsgi import get_wsgi_application


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "staff_lk_project.settings")

application = get_wsgi_application()

