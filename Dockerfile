# Usar Python 3.11 slim como imagen base
FROM python:3.11-slim

# Establecer el directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema si son necesarias
RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Copiar el archivo de la aplicación
COPY main.py .

# Instalar dependencias de Python
RUN pip install --no-cache-dir watchdog

# Crear el directorio de monitoreo si no existe
RUN mkdir -p /app/audios

# Exponer variables de entorno (opcionales, pueden configurarse al ejecutar)
ENV LOCAL_DIR="/app/audios" \
    FTP_HOST="93.127.209.144" \
    FTP_USER="u434375413.collapi" \
    FTP_PASS="wQdo#XC3Tys~L2!W" \
    FTP_REMOTE_DIR="/"

# Comando para ejecutar la aplicación
CMD ["python", "-u", "main.py"]
