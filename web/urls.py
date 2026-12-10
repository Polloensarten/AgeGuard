from django.urls import path
from . import views

urlpatterns = [
      path("", views.probar, name="probar"),
    path("predict", views.predecir, name="predict"),
    path("login/", views.login, name="login"),
    path("restringido/", views.restringido, name="restringido"),
    path('login/', views.login, name='login'),
    path('salir/', views.salir, name='salir'),
    path('panel/', views.panel, name='panel'),
    path("acerca/", views.acerca, name="acerca"),
     path('privacidad/', views.aviso_privacidad, name='privacidad'),   ]