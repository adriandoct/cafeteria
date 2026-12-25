"""
Script de arranque para producción en Railway.
Ejecuta migraciones, recolección de estáticos, carga inicial idempotente si la BD
está vacía, y reemplaza el proceso actual por Gunicorn (PID 1) para manejar señales
de apagado/reinicio limpiamente sin errores SystemExit: 1.
"""
import os
import subprocess
import sys


def run_step(cmd, label):
    print(f"[Railway] {label}...", flush=True)
    subprocess.run(cmd, check=True)


def seed_if_empty():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()

    from miapp.models import Producto
    from pensiones.models import Solicitante

    if Producto.objects.count() == 0:
        print("[Railway] Base de datos de cafetería vacía; cargando datos iniciales...", flush=True)
        subprocess.run([sys.executable, "poblar_cafeteria.py"], check=True)

    if Solicitante.objects.count() == 0:
        print("[Railway] Base de datos de pensiones vacía; cargando datos iniciales...", flush=True)
        subprocess.run([sys.executable, "poblar_pensiones.py"], check=True)


def main():
    port = os.environ.get("PORT", "8000")

    run_step([sys.executable, "manage.py", "migrate", "--noinput"], "Aplicando migraciones")
    run_step([sys.executable, "manage.py", "collectstatic", "--noinput"], "Recolectando archivos estáticos")
    seed_if_empty()

    gunicorn_cmd = [
        sys.executable,
        "-m",
        "gunicorn",
        "config.wsgi:application",
        "--bind", f"0.0.0.0:{port}",
        "--workers", os.environ.get("GUNICORN_WORKERS", "2"),
        "--threads", os.environ.get("GUNICORN_THREADS", "4"),
        "--timeout", os.environ.get("GUNICORN_TIMEOUT", "120"),
        "--graceful-timeout", "30",
        "--max-requests", "1000",
        "--max-requests-jitter", "50",
        "--access-logfile", "-",
        "--error-logfile", "-",
    ]

    print(f"[Railway] Iniciando Gunicorn en 0.0.0.0:{port}...", flush=True)
    os.execvp(sys.executable, gunicorn_cmd)


if __name__ == "__main__":
    main()
