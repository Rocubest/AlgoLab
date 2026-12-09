from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("game/<int:pk>", views.game_detail, name="game_detail"),
    path("compiler/", views.compiler_view, name="compiler"),
    path("compiler/run/", views.run_code, name="run_code"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit", views.profile_edit_view, name="profile_edit"),
    path("favorites/", views.favorite_view, name="favorites"),
    path("game/<int:pk>/add-to-favorites/", views.add_to_favorites, name="add_to_favorites"),
    path("game/<int:pk>/renove-from-favorites/", views.remove_from_favorites, name="remove_from_favorites"),
    path("game/<int:pk>/comment/add/", views.add_comment, name="add_comment"),
    path("comment/<int:pk>/edit/", views.edit_comment, name="edit_comment"),
    path("comment/<int:pk>/delete/", views.delete_comment, name="delete_comment"),
    path("game/<int:pk>/rate/", views.rate_game, name="rate_game"),
    path("comment/<int:pk>/like/", views.toggle_comment_like, name="toggle_comment_like"),
]