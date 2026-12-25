# pensiones/views.py
from django.shortcuts import render, redirect
from .models import Solicitud, Solicitante, Movimiento

def cola_pensiones(request):
    # Lista de solicitudes en revisión
    solicitudes = list(
        Solicitud.objects.filter(estado="R").select_related("solicitante")
    )
    # Ordena por días de espera (mayor primero = más urgente)
    solicitudes.sort(key=lambda s: s.dias_espera(), reverse=True)
    lista = [(s, s.dias_espera()) for s in solicitudes]
    return render(request, "pensiones/cola.html", {"lista": lista})

def nuevo(request):
    if request.method == "POST":
        solicitante_id = request.POST.get("solicitante_id")
        tipo = request.POST.get("tipo", "Vejez")
        estado = request.POST.get("estado", "R")
        if solicitante_id:
            solicitud = Solicitud.objects.create(
                solicitante_id=solicitante_id,
                tipo=tipo,
                estado=estado
            )
            Movimiento.objects.create(solicitud=solicitud, descripcion="Recepción de documentos para revisión inicial")
            return redirect("pensiones:cola_pensiones")

    solicitantes = Solicitante.objects.all().order_by("nombre")
    return render(request, "pensiones/nuevo.html", {"solicitantes": solicitantes})

