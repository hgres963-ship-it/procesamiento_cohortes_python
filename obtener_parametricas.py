import pandas as pd

from operaciones_base_oracle import coneccion_oracle


def obtener_us_finales(periodo:str) -> pd.DataFrame:
    """
    Obtiene las paramétricas de US finales.

    Args:
    None

    Returns:
    pd.DataFrame: DataFrame con las paramétricas de US finales.
    """
    chunksize = 100000
    engine = coneccion_oracle()
    # Obtener datos de US finales
    query = f"""
    SELECT 
    DISTINCT "tipo_id" || "num_id" AS USUARIO
    FROM TBL_OPE_US_FINALES_2025
    WHERE periodo = {periodo}
    """
    df = pd.concat([chunk for chunk in pd.read_sql(query, engine, chunksize=chunksize)])

    return df

def obtener_us_fallecidos() -> pd.DataFrame:
    chunksize = 100000
    engine = coneccion_oracle()
    
    query = """
    SELECT 
    DISTINCT TIPO_DOC || NUM_DOC AS USUARIO
    FROM TBL_OPE_US_FALLECIDOS
    """
    
    df = pd.concat([chunk for chunk in pd.read_sql(query, engine, chunksize=chunksize)])
    
    return df
