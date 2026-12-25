# pensiones/admin.py
from django.contrib import admin
from .models import Solicitante, Solicitud, Movimiento

class MovimientoInline(admin.TabularInline):
    model = Movimiento
    extra = 1

@admin.register(Solicitante)
class SolicitanteAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "curp", "telefono")
    search_fields = ("nombre", "curp")

@admin.register(Solicitud)
class SolicitudAdmin(admin.ModelAdmin):
    list_display = ("id", "solicitante", "tipo", "estado", "iniciada", "dias_espera_display")
    list_filter = ("estado", "tipo")
    inlines = [MovimientoInline]

    @admin.display(description="Días de Espera")
    def dias_espera_display(self, obj):
        return f"{obj.dias_espera()} días"

@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ("id", "solicitud", "fecha", "descripcion")
    list_filter = ("fecha",)

