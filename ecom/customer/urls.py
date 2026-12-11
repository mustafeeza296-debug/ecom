from django.urls import path
from . import views

urlpatterns = [

    path(
        "register/",
        views.register_page,
        name="register_page"
    ),

    path(
        "api/register/",
        views.register_api,
        name="register_api"
    ),
    path("api/login/", 
         views.login_api,
        name="login_api"),

    path("login/", 
         views.login_page, 
         name="login_page"),

]