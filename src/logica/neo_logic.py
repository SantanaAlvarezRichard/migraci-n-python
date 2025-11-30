import pandas as pd
from io import BytesIO
from src.datos import neo_queries

def procesar_reporte_neo(filtros):
    # 1. Ejecutar consulta
    df_final = neo_queries.ejecutar_consulta_cypher(filtros)

    if df_final.empty:
        return pd.DataFrame()
    
    # 2. Limpieza Estética (Quitar nulos en textos)
    df_final['Origen_Recaudacion'] = df_final['Origen_Recaudacion'].fillna('')
    df_final['Plataforma'] = df_final['Plataforma'].fillna('')
    
    # 3. Renombrar Columnas para el Reporte Final
    # Los nombres vienen de la query con guiones bajos
    df_final = df_final.rename(columns={
        'Origen_Recaudacion': 'Origen Recaudación',
        'Tipo_Pago': 'Tipo Pago',
        'Total_Recaudacion': 'Total Recaudación',
        'Cantidad_Recaudacion': 'Cantidad Recaudación',
        'Total_Plataforma': 'Total Plataforma',
        'Cantidad_Plataforma': 'Cantidad Plataforma'
    })

    # 4. Agregar Columna de Acción
    df_final['Recaudación'] = 'Confirmar'

    # 5. Ordenar Columnas
    cols_order = [
        'Origen Recaudación', 'Tipo Pago', 'Plataforma', 'Moneda', 
        'Total Recaudación', 'Cantidad Recaudación', 
        'Total Plataforma', 'Cantidad Plataforma', 
        'Diferencia', 'Recaudación'
    ]
    
    # Relleno de seguridad por si alguna columna falta
    for c in cols_order:
        if c not in df_final.columns: df_final[c] = 0

    return df_final[cols_order]

def crear_archivo_excel(df):
    output = BytesIO()
    cols = [c for c in df.columns if c != 'Recaudación']
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df[cols].to_excel(writer, index=False, sheet_name="Conciliacion")
    return output.getvalue()