from django.urls import path
from . import views

app_name = "problems"

urlpatterns = [
    path("", views.problem_list, name="list"),
    path("wheel/data/", views.random_wheel_data, name="wheel_data"),
    path("<slug:slug>/", views.problem_detail, name="detail"),
]