from django.urls import include, path

urlpatterns = [
    path("api/", include("incidents_api.urls")),
    path("", include("incidents_api.page_urls")),
]
