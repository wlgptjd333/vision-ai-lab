from django.urls import include, path
from jobs.views import home, health
urlpatterns = [path("", home), path("health/", health), path("api/", include("jobs.urls"))]
