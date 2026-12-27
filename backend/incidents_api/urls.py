from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.HealthView.as_view()),
    path("info/", views.InfoView.as_view()),
    path("map/", views.MapView.as_view()),
    path("predict/", views.PredictView.as_view()),
]
