from pathlib import Path
from consolidar_archivo_cohorte import estructura_archivos_cohortes
from limpiar_consolidado import limpiar_datos, obtener_periodo_vencido, quitar_acentos
from obtener_parametricas import obtener_us_fallecidos, obtener_us_finales
from perfilamiento_pdf import perfilar
from operaciones_base_oracle import insercion_datos_cohortes_oracle
from operaciones_base_oracle import ejecutar_procedimiento_oracle
from log import registrar_log
import os
from datetime import datetime
from tkinter import filedialog
import pandas as pd

COLUMNAS_ESPERADAS = [
        "tipo_doc", "num_doc", "cod_cie10", "fecha_diagnostico",
        "programa", "sub_clasificacion", "periodo", "seguimiento_programa", "controlado"
    ]


def main(ruta) -> None:
    """
    Función principal que ejecuta el proceso completo de consolidación, limpieza, perfilamiento y carga de datos de cohortes.

    Args:
    ruta (str): Ruta del directorio que contiene los archivos a procesar.

    Returns:
    None
    """
    inicio = datetime.now()
    
    periodo_vencido = obtener_periodo_vencido()
    

    errores_cohortes: dict = estructura_archivos_cohortes(ruta, columnas_esperadas = COLUMNAS_ESPERADAS)
    if errores_cohortes:
        for archivo, error in errores_cohortes.items():
            print(f"Error en el archivo {archivo}: {error}")
        return
    
    # print("Obteniendo parametricas")
    # df_usuarios = obtener_us_finales(periodo_vencido)
    # df_us_fallecidos = obtener_us_fallecidos()

    print("Limpiando datos")        
    dfs_cohortes = []

    for file in ruta.rglob("*.xlsx"):
        print(f"Limpiando datos de {file}")
        df = pd.read_excel(file, dtype='str')
        df.columns = [quitar_acentos(col).strip().lower().replace(" ", "_") for col in df.columns]
        df = df[COLUMNAS_ESPERADAS]
        df['archivo'] = file.name
        df = limpiar_datos(df)
        dfs_cohortes.append(df)

    df_consolidado = pd.concat(dfs_cohortes, ignore_index=True)

    print("Datos limpios")
    # Obtener periodo del mes anterior

    nombre_pdf = f'resumen_cohortes_{periodo_vencido}.pdf'

    perfilar(df_consolidado, nombre_pdf)
    
    df_consolidado.drop(columns=['error_fecha', 'error_dx', 'error_usuario','errores', 'error_programa'],
                inplace=True, errors='ignore')

    insercion_datos_cohortes_oracle(df_consolidado)

    # ejecutar_procedimiento_oracle()
    
    #exportar_datos_oracle(periodo=periodo_vencido)

    fin = datetime.now()

    registrar_log(registros=df_consolidado.shape[0], inicio=inicio, fin=fin)

    # df_consolidado.to_csv('consolidado_limpio.txt', sep='|', index=False)


if __name__ == '__main__':
    # ruta: Path = Path(filedialog.askdirectory())

    ruta_default: Path = Path(r"G:\.shortcut-targets-by-id\1FcipxYcr0k6B4TXiqnoe22wg7bm3RbQJp3b01nyFutEI3QJd1M8O9mr3Vep_2N0p0oOVOZ6E\Adjunto de Archivo Excel (File responses)")

    main(ruta_default)

    # if not os.path.exists(ruta):
    #     print("La ruta no existe se usuara la ruta por defecto.")
    #     if not os.path.exists(ruta_default):
    #         print(
    #             "La ruta por defecto no existe por favor agregue una ruta existente en el archivo main.py")
    #     main(ruta_default)
    # else:
    #     main(ruta)
