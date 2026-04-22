from datetime import datetime
import pandas as pd
from typing import Optional
from dateutil.relativedelta import relativedelta
from unidecode import unidecode
from dateutil import parser

# Global variables
ruta_errores_excel = r"G:\.shortcut-targets-by-id\1wT-pRaNOECz6KC5hndveeLOIGY381o4T\Alteryx\Proyectos\74. Cohortes\04.Salidas\errores.xlsx"

def limpiezas_generales(df: pd.DataFrame):
    df_limpio = df.copy()
    
    for col in df_limpio.columns:
        df_limpio[col] = df_limpio[col].str.strip().str.upper()
        
    return df_limpio
    
    
def validar_usuarios(df: pd.DataFrame, df_usuarios, df_fallecidos, col_tipo, col_num):
    df_limpio = df.copy()
    
    df_limpio['usuario'] = df_limpio[col_tipo] + df_limpio[col_num]
    
    mask_usuarios_no_encontrados = ~df_limpio['usuario'].isin(df_usuarios['usuario'])
    
    df_limpio.loc[mask_usuarios_no_encontrados, 'error_usuario'] = 'No encontrado en usuarios finales'
    
    mask_usuarios_fallecidos = df_limpio['usuario'].isin(df_fallecidos['usuario'])
    
    df_limpio.loc[mask_usuarios_fallecidos, 'error_usuario'] = 'Usuario fallecido'
    
    df_limpio = df_limpio.drop(columns=['usuario'])
    
    return df_limpio

def limpiar_tipo_documento(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    # Filtrar en una sola operación 
    mask_tipo_no_permitido = df_limpio[col].str.len() > 3
    # eliminar si el tipo de documento no es permitido
    df_limpio = df_limpio[~mask_tipo_no_permitido]
            
    reemplazos = {'D': 'CD', 'E': 'CE', 'CUB': 'CU', 'PPT': 'PT', 'CNV': 'CN'}
    df_limpio[col] = df_limpio[col].replace(reemplazos)
    
    df_tipo_id = pd.read_csv(r'parametricas/tipo_identificacion.csv')
    
    mask_tipo_id = df_limpio[col].isin(df_tipo_id['tipo_id'])
    
    print(f'Tipos de documentos no permitidos: {df_limpio[col].loc[~mask_tipo_id].unique()}')
    
    return df_limpio

def limpiar_numero_documento(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    mask_caracter_chr_160 = df_limpio[col].str.contains(chr(160), na=False, regex=False)
    
    df_limpio.loc[mask_caracter_chr_160, col] = df_limpio[col].replace(chr(160), '', regex=True)
    
    mask_caracteres_especiales = df_limpio[col].str.contains(r'[^a-zA-Z0-9]', na=False, regex=True)
    
    df_limpio.loc[mask_caracteres_especiales, col] = df_limpio[col].str.replace(r'[^a-zA-Z0-9]', '', regex=True)
    
    return df_limpio

def verificar_dx(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    mask_dx_no_permitido = df_limpio[col].str.len() != 4
    
    df_limpio.loc[mask_dx_no_permitido, 'error_dx'] = 'Diagnóstico no permitido'
    
    return df_limpio

def limpiar_fecha(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    df_limpio[col] = pd.to_datetime(df_limpio[col], format='mixed', dayfirst=True, errors='coerce')
    
    mask_fecha_nula = df_limpio[col].isna()
    
    df_limpio.loc[mask_fecha_nula, 'error_fecha'] = 'Fecha nula o incorrecta'
    
    mask_fecha_futura = df_limpio[col] > pd.Timestamp.now()
    
    df_limpio.loc[mask_fecha_futura, 'error_fecha'] = 'Fecha futura'
    df_limpio.loc[mask_fecha_futura, col] = pd.NA
    
    mask_fecha_menor_1901 = df_limpio[col] < pd.Timestamp('1901-01-01')
    
    df_limpio.loc[mask_fecha_menor_1901, 'error_fecha'] = 'Fecha fuera de rango'
    df_limpio.loc[mask_fecha_menor_1901, col] = pd.NA
    
    
    df_limpio[col] = df_limpio[col].dt.strftime('%d/%m/%Y')
    
    return df_limpio

def limpiar_programa(df: pd.DataFrame, col):
    
    df_limpio = df.copy()
    
    mask_programa_nulo = df_limpio[col].isna()
    
    df_limpio.loc[mask_programa_nulo, 'error_programa'] = 'Programa nulo'
    
    df_limpio.dropna(subset=[col], inplace=True)
    
    # quitar caracteres especiales
    df_limpio[col] = df_limpio[col].str.replace('[-/]', '', regex=True)

    # quitar espacios duplicados
    df_limpio[col] = df_limpio[col].str.replace(' +', ' ', regex=True)
    
    # quitar acentos
    df_limpio[col] = df_limpio[col].apply(quitar_acentos)
    
    remplazos = {
        'HEPATITIS_C': 'HEPATITISC',
        'TRANSPLANTE RENAL HEPATICO': 'TRASPLANTE HEPATICO RENAL',
        'TRANSPLANTE HEPATICO INTESTINO PANCREAS': 'TRASPLANTE HEPATICO PANCREAS',
        'TRASPLANTE RENALPULMON': 'TRASPLANTE RENAL PULMON'
    }
    
    df_limpio[col] = df_limpio[col].replace(remplazos)
    
    df_programas = pd.read_csv(r'parametricas/programas.csv')
    
    mask_programa_no_encontrado = ~df[col].isin(df_programas['programa'])
    
    print(f'Programas no encontrados: {df_limpio[col].loc[mask_programa_no_encontrado].unique()}')
    
    return df_limpio

def limpiar_sub_clasificacion(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    df_limpio[col] = df_limpio[col].str.lower()
    
    df_limpio[col] = df_limpio[col].apply(quitar_acentos)
    
    return df_limpio

def limpiar_seguimiento_programa(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    mask_no_es_SI_NO = ~df_limpio[col].isin(['SI', 'NO'])
    
    df_limpio.loc[mask_no_es_SI_NO, col] = pd.NA
    
    return df_limpio

def limpiar_controlado(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    remplazos = {
        'SI': 'CONTROLADO',
        'NO ESPECIFICADO': 'NO CONTROLADO',
        'APLICA': 'CONTROLADO',
        'NO': 'NO CONTROLADO',
    }
    
    df_limpio[col] = df_limpio[col].astype(str).replace(remplazos)
    
    mask_no_permitido = ~df_limpio[col].isin(['CONTROLADO', 'NO CONTROLADO'])
    
    df_limpio.loc[mask_no_permitido, col] = 'NO APLICA'
            
    return df_limpio

def asignar_periodo(df: pd.DataFrame, col):
    df_limpio = df.copy()
    
    periodo = obtener_periodo_vencido()
    
    df_limpio[col] = periodo
    
    return df_limpio

def quitar_acentos(texto: str) -> str:
    """
    Quita los acentos del texto especificado.

    Args:
    texto (str): Texto a procesar.

    Returns:
    str: Texto sin acentos.
    """
    if pd.isna(texto):
        return texto
    return unidecode(texto)



def obtener_periodo_vencido() -> str:
    """
    Obtiene el periodo del mes anterior.

    Returns:
    str: periodo del mes anterior en formato 'YYYYMM'.
    """
    # Obtener periodo del mes anterior
    periodo_vencido = datetime.now() - relativedelta(months=1)
    periodo_vencido = periodo_vencido.strftime('%Y%m')

    return periodo_vencido


def registrar_errores(errores: pd.DataFrame, columna: str, descripcion: str) -> None:
    """
    Registra los errores en un archivo Excel.

    Args:
    errores (pd.DataFrame): DataFrame con los errores.
    columna (str): Nombre de la columna con errores.
    descripcion (str): Descripción del error.
    """
    print(f'Errores de {descripcion}: ', errores.shape[0])

    df_errores = pd.read_excel(ruta_errores_excel, dtype='str')

    errores_temp = errores[[columna, 'archivo']].copy()
    errores_temp['periodo'] = obtener_periodo_vencido()
    errores_temp['descripcion_error'] = descripcion
    errores_temp.rename(
        columns={columna: 'REGISTRO', 'archivo': 'ARCHIVO'}, inplace=True)

    df_errores = pd.concat([df_errores, errores_temp], ignore_index=True)

    df_errores.to_excel(ruta_errores_excel, index=False)


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aplica todas las funciones de limpieza al DataFrame.

    Args:
    df (pd.DataFrame): DataFrame a limpiar.

    Returns:
    pd.DataFrame: DataFrame limpio.
    """

    # Eliminar filas duplicadas
    # df = df.drop_duplicates()
    df.columns = [quitar_acentos(col.lower()) for col in df.columns]
    
    df.columns = [col.strip().replace(' ', '_') for col in df.columns]
    
    df_errores = df.copy(deep=True)

    # limpiar dataframe
    df = (df
                .pipe(limpiezas_generales)
                .pipe(limpiar_tipo_documento, 'tipo_doc')
                .pipe(limpiar_numero_documento, 'num_doc')
                .pipe(verificar_dx, 'cod_cie10')
                .pipe(limpiar_fecha, 'fecha_diagnostico')
                .pipe(limpiar_programa, 'programa')
                .pipe(limpiar_sub_clasificacion, 'sub_clasificacion')
                .pipe(asignar_periodo, 'periodo')
                .pipe(limpiar_seguimiento_programa, 'seguimiento_programa')
                .pipe(limpiar_controlado, 'controlado')
                )
    
    if 'error_fecha' in df.columns and 'error_dx' in df.columns:
        df.loc[:, 'errores'] = df[['error_fecha', 'error_dx', 'error_programa']].apply(
            lambda x: '-'.join(x.dropna()), axis=1)
        indices_errores = df.loc[(df['errores'].notnull()) & (df['errores'] != '')].index
        
        df_errores_original = df_errores.loc[indices_errores].copy()
        df_errores_original['errores'] = df.loc[indices_errores, 'errores']
        
        filename = df['archivo'].unique()[0].lower()

        df_errores_original.drop(columns=['error_fecha', 'error_dx', 'error_programa'],
                inplace=True, errors='ignore')
        df_errores_original.to_excel(r'file_errors/' + filename, index=False)
        

    print(f'Se limpio el archivo {df["archivo"].unique()[0]}')
    return df


if __name__ == '__main__':
    inicio = datetime.now()
    df = pd.read_csv('consolidado.txt', dtype='str', sep='|')

    df = limpiar_datos(df)

    fin = datetime.now()

    print(f'Tiempo de ejecución: {fin - inicio}')
    df.to_csv('consolidado_limpio.txt', sep='|', index=False)
