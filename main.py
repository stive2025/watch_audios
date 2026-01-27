import os
import time
from ftplib import FTP
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from dotenv import load_dotenv

load_dotenv()

LOCAL_DIR = os.getenv("LOCAL_DIR", "./")
FTP_HOST = os.getenv("FTP_HOST")
FTP_USER = os.getenv("FTP_USER")
FTP_PASS = os.getenv("FTP_PASS")
FTP_REMOTE_DIR = os.getenv("FTP_REMOTE_DIR", "/")

EXTENSIONES_VALIDAS = (".wav", ".mp3", ".ogg", ".m4a",".webm")

def crear_directorios_ftp(ftp, ruta):
    """Crea directorios en el servidor FTP si no existen."""
    directorios = ruta.split("/")
    for directorio in directorios:
        if not directorio:
            continue
        try:
            ftp.cwd(directorio)
        except:
            ftp.mkd(directorio)
            ftp.cwd(directorio)


def subir_audio_ftp(filepath):
    filename = os.path.basename(filepath)
    ruta_relativa = os.path.relpath(filepath, LOCAL_DIR)
    directorio_relativo = os.path.dirname(ruta_relativa).replace("\\", "/")

    try:
        with FTP(FTP_HOST, timeout=30) as ftp:
            ftp.login(FTP_USER, FTP_PASS)
            ftp.set_pasv(True)
            ftp.cwd(FTP_REMOTE_DIR)

            if directorio_relativo:
                crear_directorios_ftp(ftp, directorio_relativo)

            with open(filepath, "rb") as file:
                ftp.storbinary(f"STOR {filename}", file)

        ruta_remota = f"{directorio_relativo}/{filename}" if directorio_relativo else filename
        print(f"✅ Subido: {ruta_remota}")
        os.remove(filepath)
        print(f"🗑️ Eliminado local: {ruta_relativa}")

    except Exception as e:
        print(f"❌ Error con {ruta_relativa}: {e}")
class AudioHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        filepath = event.src_path

        if filepath.lower().endswith(EXTENSIONES_VALIDAS):
            print(f"🎧 Detectado nuevo audio: {filepath}")
            
            time.sleep(2)
            
            try:
                size1 = os.path.getsize(filepath)
                time.sleep(1)
                size2 = os.path.getsize(filepath)

                if size1 == size2:
                    subir_audio_ftp(filepath)
                else:
                    print(f"⏳ Archivo aún copiándose: {filepath}")

            except FileNotFoundError:
                pass

if __name__ == "__main__":
    event_handler = AudioHandler()
    observer = Observer()
    observer.schedule(event_handler, LOCAL_DIR, recursive=True)

    print("👀 Monitoreando carpeta de audios...")
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()
