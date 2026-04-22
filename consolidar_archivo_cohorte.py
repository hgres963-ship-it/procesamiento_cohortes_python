import pandas as pd
from pathlib import Path
from typing import List, Optional
from tkinter import filedialog

from limpiar_consolidado import quitar_acentos


def leer_archivos_excel(ruta: str):
    """
    Lee todos los archivos Excel en la ruta especificada.

    Args:
    ruta (str): Ruta del directorio a buscar.

    Returns:
    List[str]: Lista de rutas completas de los archivos Excel encontrados.
    """
    return Path(ruta).rglob("*.xlsx")


def estructura_archivos_cohortes(ruta: Path, columnas_esperadas: List[str]):
    """
    Consolida los datos de múltiples archivos Excel en un solo DataFrame.

    Args:
    ruta (str): Ruta del directorio que contiene los archivos Excel.

    Returns:
    Union[pd.DataFrame, dict]: DataFrame consolidado o diccionario de errores.
    """
    archivos = leer_archivos_excel(ruta)


    archivos_errores = dict()

    for archivo in archivos:
        try:
            with pd.ExcelFile(archivo) as xlsx:
                df_temp = pd.read_excel(xlsx, nrows=10)                
                df_temp.columns = [quitar_acentos(col).strip().lower().replace(" ", "_") for col in df_temp.columns]
                if set(columnas_esperadas) - set(df_temp.columns):
                    archivos_errores[archivo.stem] = f"Columnas faltantes: {set(columnas_esperadas) - set(df_temp.columns)}"
                    continue
                sheets = pd.ExcelFile(xlsx).sheet_names
                if len(sheets) > 1:
                    archivos_errores[archivo.stem] = f"El archivo {archivo} contiene varias hojas: {sheets}"
                    continue
        except Exception as e:
            archivos_errores[archivo.stem] = f"Error al leer el archivo: {e}"
    return archivos_errores


if __name__ == '__main__':
    ruta_default = r"G:\.shortcut-targets-by-id\1FcipxYcr0k6B4TXiqnoe22wg7bm3RbQJp3b01nyFutEI3QJd1M8O9mr3Vep_2N0p0oOVOZ6E\Ajunto de Archivo XLS (File responses)"

    ruta: Optional[str] = filedialog.askdirectory()

    if not ruta:
        print("La ruta no existe se usuara la ruta por defecto.")
        if not ruta:
            print(
                "La ruta por defecto no existe por favor agregue una ruta existente en el archivo main.py")
        resultado = estructura_archivos_cohortes(ruta_default)

    resultado = estructura_archivos_cohortes(ruta)

    if isinstance(resultado, dict):
        for archivo, error in resultado.items():
            print(f"Error en el archivo {archivo}: {error}")
    else:
        resultado.to_csv("consolidado.txt", sep="|", index=False)
        print("Archivo consolidado creado con éxito.")
