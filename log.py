import logging
from datetime import datetime, timedelta

# Configuracion de logging
logging.basicConfig(filename=r'G:\.shortcut-targets-by-id\1wT-pRaNOECz6KC5hndveeLOIGY381o4T\Alteryx\Proyectos\74. Cohortes\04.Salidas\log_de_ejecucion.log', level=logging.INFO,
                    format='%(name)s - %(levelname)s - %(message)s')

# Registro de datos al log


def registrar_log(registros: str, inicio: datetime, fin: datetime) -> None:
    """
    Registra información sobre el procesamiento en un archivo de log.

    Args:
    registros (str): Número de registros procesados.
    inicio (datetime): Fecha y hora de inicio del procesamiento.
    fin (datetime): Fecha y hora de fin del procesamiento.

    Returns:
    None
    """

    # Calcula la duración del procesamiento
    duracion = fin - inicio

    # Formatea las fechas de inicio y fin
    inicio = inicio.strftime("%d/%m/%Y %H:%M:%S")
    fin = fin.strftime("%d/%m/%Y %H:%M:%S")

    # Registra la información de inicio
    logging.info(
        f"Inicio del procesamiento: {inicio}. Registros recibidos: {registros}")

    # Elimina los microsegundos de la duración para una mejor legibilidad
    duracion = str(duracion - timedelta(microseconds=duracion.microseconds))

    # Registra la información de fin y duración
    logging.info(
        f"Fin del procesamiento: {fin}. Duracion del procesamiento: {duracion}")
