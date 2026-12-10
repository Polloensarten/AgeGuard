from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from .decorators import requiere_verificacion_camara

from . import servicio

MAX_BYTES = 5 * 1024 * 1024  # 5 MB

# Nombres de las clases tal como están en labels.txt (se comparan sin importar mayúsculas)
CLASE_MENOR = "niños"
CLASE_ADULTO = "adultos"
UMBRAL = 0.80  # confianza mínima para tomar una decisión
DESTINO_MENOR = "https://www.google.com"


def responder(datos, status=200):
    return JsonResponse(datos, status=status, json_dumps_params={"ensure_ascii": False})


def decidir(clase, confianza):
    """Devuelve (accion, destino). Si no hay seguridad, no se manda a ningún lado."""
    nombre = clase.strip().lower()
    if confianza < UMBRAL:
        return "indeterminado", None
    if nombre == CLASE_MENOR:
        return "menor", reverse("restringido")
    if nombre == CLASE_ADULTO:
        return "adulto", reverse("login")
    return "indeterminado", None


def probar(request):
    """Página con la cámara para probar el modelo."""
    return render(request, "web/probar.html")

@requiere_verificacion_camara
def login(request):
    error = None
    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        password = request.POST.get('password')
        user = authenticate(request, username=usuario, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('panel')
        error = 'Usuario o contraseña incorrectos.'

    return render(request, 'web/login.html', {'error': error})

def salir(request):
    auth_logout(request)
    return redirect('probar')


@login_required
def panel(request):
    return render(request, 'web/panel.html')


@csrf_exempt 
@require_POST
def predecir(request):
    archivo = request.FILES.get("archivo")
    if archivo is None:
        return responder({"error": "Falta el campo 'archivo'."}, status=422)
    if archivo.size > MAX_BYTES:
        return responder({"error": "La imagen supera los 5 MB."}, status=413)
    try:
        resultado = servicio.clasificar(archivo.read())
    except ValueError as error:
        return responder({"error": str(error)}, status=400)

    accion, destino = decidir(resultado["clase"], resultado["confianza"])
    resultado["accion"] = accion
    resultado["destino"] = destino

    if accion == "adulto":
        request.session['verificado_camara'] = True
    else:
        request.session['verificado_camara'] = False

    return responder(resultado)

def restringido(request):
    return render(request, "web/restringido.html")

def acerca(request):
    return render(request, 'web/acerca.html')

def aviso_privacidad(request):
    return render(request, 'web/privacidad.html')