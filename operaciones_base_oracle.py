from sqlalchemy import create_engine
import pandas as pd
import cx_Oracle
import configparser


TABLA_COHORTE = 'tbl_ope_cohorte_cargue'

def insercion_datos_cohortes_oracle(df: pd.DataFrame) -> None:
    """
    Inserta los datos de un DataFrame en una tabla de Oracle.

    Args:
    df (pd.DataFrame): DataFrame con los datos a insertar.
    """
    df = df.rename(columns={
        'tipo_doc': 'TIPO_ID',
        'num_doc': 'NO_ID',
        'cod_cie10': 'DX',
        'fecha_diagnostico': 'FECHA_DIAGNOSTICO',
        'programa': 'PROGRAMA',
        'sub_clasificacion': 'PROGRAMA_SUBGRUPO',
        'periodo': 'PERIODO',
        'seguimiento_programa': 'SEGUIMIENTO_PROGRAMA',
        'controlado': 'CONTROLADO',
        'archivo': 'ARCHIVO'
        # 'Tipo de Diagnostico': 'TIPO_DIAGNOSTICO'
    })

    # Asignar NAN como nulos en Oracle
    # df = df.replace({'nan': None})

    # Crear conexión a Oracle
    engine = coneccion_oracle()
    
    with engine.connect() as connection:
        cursor = connection.connection.cursor()
        try:
            cursor.execute(f"TRUNCATE TABLE {TABLA_COHORTE}")
        except Exception as e:
            print(f'error al truncar la tabla {TABLA_COHORTE} {e}')
        finally:
            insertar_datos_oracle(engine, TABLA_COHORTE, df)
            connection.connection.commit()
        cursor.close()

    # Cerrar la conexión
    engine.dispose()
    
def insertar_datos_oracle(engine, tabla: str, df: pd.DataFrame) -> None:
    columnas = df.columns.tolist()
    columnas_sql = ",".join(columnas)
    placeholders = ", ".join([f':{i+1}' for i in range(len(columnas))])
    
    sql = f"INSERT INTO {tabla} ({columnas_sql}) VALUES ({placeholders})"
    
    df.fillna('', inplace=True)
    
    tuples_values = [tuple(row) for row in df.values]
    
    with engine.connect() as conn:
        cursor = conn.connection.cursor()
        try:
            chunksize = 100000
            for i in range(0, len(tuples_values), chunksize):
                cursor.executemany(sql, tuples_values[i:i+chunksize])
                conn.connection.commit()
            print(f'Se insertaron {len(tuples_values)} registros en la tabla {tabla}')  
        except Exception as e:
            print(f'Error al insertar datos en la tabla {tabla}: {e}')

def ejecutar_procedimiento_oracle() -> None:
    """
    Ejecuta un procedimiento almacenado en Oracle.
    """
    # Crear conexión a Oracle
    conn = conexion_oracle_directa()

    # Crear cursor
    cursor = conn.cursor()

    try:
        cursor.execute("ALTER SESSION SET NLS_DATE_FORMAT = 'DD/MM/YYYY'")
        cursor.callproc('CRUCE_COHORTES_CARGUE')
    except cx_Oracle.DatabaseError as e:
        error, = e.args
        print("Oracle-Error-Code:", error.code)
        print("Oracle-Error-Message:", error.message)

    # Cerrar cursor
    cursor.close()

    # Confirmar cambios
    conn.commit()

    # Cerrar conexión
    conn.close()


def exportar_datos_oracle(periodo: str) -> None:
    """
    Exporta datos de una tabla Oracle a un archivo CSV.

    Args:
    periodo (str): Periodo para filtrar los datos a exportar.
    """
    # Crear conexión a Oracle
    engine = coneccion_oracle()

    # Consulta SQL
    query = f"SELECT * FROM TBL_OPE_COHORTE_2024 WHERE PERIODO = {periodo}"

    # Leer datos de Oracle
    df = pd.read_sql(query, engine)

    df.columns = df.columns.str.upper()

    # Cerrar conexión
    engine.dispose()

    # Exportar dataframe
    df.to_csv(f'cohortes_{periodo}.txt', sep='|',
              encoding='UTF-8', index=False)


def coneccion_oracle() -> create_engine:
    """
    Crea una conexión a Oracle usando SQLAlchemy.

    Returns:
    create_engine: Objeto engine de SQLAlchemy para conexión a Oracle.
    """
    # Leer archivo de configuración config.ini
    config = configparser.ConfigParser()
    config.read('config.ini')

    # Obtener datos de conexión
    host = config['oracle']['host']
    port = config['oracle']['port']
    sid = config['oracle']['service_name']
    user = config['oracle']['user']
    password = config['oracle']['password']

    # Crear dsn
    dsn = cx_Oracle.makedsn(host, port, sid)

    # Crear el motor de conexión de SQLAlchemy para Oracle
    engine = create_engine(
        f'oracle+cx_oracle://{user}:{password}@{dsn}', max_identifier_length=128)
    return engine


def conexion_oracle_directa():
    """
    Crea una conexión directa a Oracle usando cx_Oracle.

    Returns:
    cx_Oracle.Connection: Objeto de conexión directa a Oracle.
    """
    # Leer archivo de configuración config.ini
    config = configparser.ConfigParser()
    config.read('config.ini')

    # Obtener datos de conexión
    host = config['oracle']['host']
    port = config['oracle']['port']
    service_name = config['oracle']['service_name']
    user = config['oracle']['user']
    password = config['oracle']['password']

    # Crear dsn
    dsn = cx_Oracle.makedsn(host, port, service_name=service_name)

    # Crear y retornar la conexión directa de cx_Oracle
    return cx_Oracle.connect(user, password, dsn)


if __name__ == '__main__':

    # df = pd.read_csv('consolidado_limpio.txt', dtype='str', sep='|')

    # insercion_datos_cohortes_oracle(df)

    # ejecutar_procedimiento_oracle()

    exportar_datos_oracle(periodo='202402')
