import os
import django
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from pensiones.models import Solicitante, Solicitud, Movimiento

def poblar():
    print("Iniciando carga de datos para el Sistema de Pensiones...")

    # Limpiar datos previos de pensiones
    Movimiento.objects.all().delete()
    Solicitud.objects.all().delete()
    Solicitante.objects.all().delete()

    hoy = date.today()

    # 1. Crear Solicitantes
    s1 = Solicitante.objects.create(nombre="Guadalupe Hernández Morales", curp="HERG580315MDFR01", telefono="5512345678")
    s2 = Solicitante.objects.create(nombre="Roberto Méndez Cruz", curp="MECR621104HDFLN02", telefono="5587654321")
    s3 = Solicitante.objects.create(nombre="María Elena Rosas Peña", curp="RORE700220MDFSN03", telefono="5544332211")
    s4 = Solicitante.objects.create(nombre="Antonio Salgado Vargas", curp="SAGA550810HDFLR04", telefono="5599887766")

    # 2. Solicitud 1: Guadalupe - Vejez (En revisión, 45 días de espera)
    sol1 = Solicitud.objects.create(solicitante=s1, tipo="Vejez", estado="R")
    Solicitud.objects.filter(id=sol1.id).update(iniciada=hoy - timedelta(days=45))
    sol1.refresh_from_db()

    m1_1 = Movimiento.objects.create(solicitud=sol1, descripcion="Recepción de historial de semanas cotizadas")
    Movimiento.objects.filter(id=m1_1.id).update(fecha=hoy - timedelta(days=20))
    m1_2 = Movimiento.objects.create(solicitud=sol1, descripcion="Validación de salarios promedio y cálculo preliminar")
    Movimiento.objects.filter(id=m1_2.id).update(fecha=hoy)

    # 3. Solicitud 2: Roberto - Invalidez (En revisión, 18 días de espera)
    sol2 = Solicitud.objects.create(solicitante=s2, tipo="Invalidez", estado="R")
    Solicitud.objects.filter(id=sol2.id).update(iniciada=hoy - timedelta(days=18))
    sol2.refresh_from_db()

    m2_1 = Movimiento.objects.create(solicitud=sol2, descripcion="Dictamen de medicina del trabajo ST-4")
    Movimiento.objects.filter(id=m2_1.id).update(fecha=hoy)

    # 4. Solicitud 3: María Elena - Sobrevivencia (En revisión, 7 días de espera)
    sol3 = Solicitud.objects.create(solicitante=s3, tipo="Sobrevivencia", estado="R")
    Solicitud.objects.filter(id=sol3.id).update(iniciada=hoy - timedelta(days=7))
    sol3.refresh_from_db()

    m3_1 = Movimiento.objects.create(solicitud=sol3, descripcion="Cotejo de actas testimoniales y constancia de concubinato")
    Movimiento.objects.filter(id=m3_1.id).update(fecha=hoy)

    # 5. Solicitud 4: Antonio - Vejez (Resuelto / Estado 'D' -> No entra a la cola)
    sol4 = Solicitud.objects.create(solicitante=s4, tipo="Vejez", estado="D")
    Solicitud.objects.filter(id=sol4.id).update(iniciada=hoy - timedelta(days=60))
    sol4.refresh_from_db()

    m4_1 = Movimiento.objects.create(solicitud=sol4, descripcion="Resolución favorable emitida y cédula entregada")
    Movimiento.objects.filter(id=m4_1.id).update(fecha=hoy - timedelta(days=10))

    print("\n--- SOLICITUDES Y CÁLCULO DE DÍAS DE ESPERA ---")
    for sol in Solicitud.objects.all():
        print(f"[{sol.get_estado_display()}] {sol.solicitante.nombre} ({sol.tipo}) -> Días de espera: {sol.dias_espera()} días")

if __name__ == "__main__":
    poblar()

