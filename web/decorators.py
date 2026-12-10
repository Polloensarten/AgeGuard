from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def requiere_verificacion_camara(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):

        if not request.session.get('verificado_camara'):
            messages.warning(request, "Primero debes verificarte con la cámara.")
            return redirect('probar') 
        return view_func(request, *args, **kwargs)
    return _wrapped