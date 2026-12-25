# pensiones/models.py
from django.db import models

class Solicitante(models.Model):
    nombre = models.CharField(max_length=120)
    curp = models.CharField(max_length=18, unique=True)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.nombre} ({self.curp})"

class Solicitud(models.Model):
    solicitante = models.ForeignKey(Solicitante, related_name="solicitudes", on_delete=models.CASCADE)
    tipo = models.CharField(max_length=50)  # Vejez, Invalidez, Sobrevivencia
    ESTADOS = [("I", "Iniciado"), ("R", "En revision"), ("D", "Resuelto")]
    estado = models.CharField(max_length=1, choices=ESTADOS, default="I")
    iniciada = models.DateField(auto_now_add=True)

    def dias_espera(self):
        # Lista con los días desde iniciada hasta cada movimiento
        movs = list(self.movimientos.all())
        if not movs:
            return 0
        dias = [(m.fecha - self.iniciada).days for m in movs]
        return max(dias)

    def __str__(self):
        return f"{self.tipo} - {self.solicitante.nombre}"

class Movimiento(models.Model):
    solicitud = models.ForeignKey(Solicitud, related_name="movimientos", on_delete=models.CASCADE)
    fecha = models.DateField(auto_now_add=True)
    descripcion = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.fecha}: {self.descripcion}"

