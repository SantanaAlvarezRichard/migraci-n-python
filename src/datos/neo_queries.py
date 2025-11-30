import pandas as pd
from src.datos.neo_connection import get_neo_driver
import streamlit as st

# 1. CARGADOR DE FILTROS
def obtener_valores_unicos(driver, label_nodo, propiedad):
    query = f"MATCH (n:{label_nodo}) WHERE n.{propiedad} IS NOT NULL RETURN DISTINCT toString(n.{propiedad}) AS valor ORDER BY valor"
    try:
        db_name = st.session_state.get("neo4j_database", "neo4j")
        with driver.session(database=db_name) as session:
            result = session.run(query)
            return [record["valor"] for record in result]
    except: return []

def cargar_filtros_neo():
    driver = get_neo_driver()
    filtros = {}
    try:
        cab = "USRSIOP_OACT_CON_ING_ANUL_CAB"
        filtros["mapa_plataformas"] = obtener_mapa_plataformas(driver) # Cargamos el mapa
        filtros["tipos_proceso"] = ["-- Todo --"] + obtener_valores_unicos(driver, cab, "CIACV_PROCESO_DES")
        filtros["tipos_pago"] = ["-- Todo --"] + obtener_valores_unicos(driver, cab, "CIACV_TIPO_PAGO_DES")
        filtros["monedas"] = ["-- Todo --"] + obtener_valores_unicos(driver, "USRSIOP_OACT_CON_ING_ANUL_DET", "CIADV_MONEDA")
    except:
        filtros = {
            "mapa_plataformas": {}, 
            "tipos_proceso": ["-- Todo --"], 
            "tipos_pago": ["-- Todo --"], 
            "monedas": ["-- Todo --"]
        }
    finally:
        if driver: driver.close()
    return filtros

# Función auxiliar para el mapa (Nombre -> Código)
def obtener_mapa_plataformas(driver):
    query = """
    MATCH (p:USRSIOP_CPAGT_PARAMETRO_DET)
    WHERE toString(p.PARDI_COD_PARAMETRO) = '150' 
    RETURN p.PARDV_DESCRIPCION AS Nombre, toString(p.PARDI_COD_PARAMETRO_DET) AS Codigo
    ORDER BY Nombre
    """
    try:
        db_name = st.session_state.get("neo4j_database", "neo4j")
        with driver.session(database=db_name) as session:
            result = session.run(query)
            return {record["Nombre"]: record["Codigo"] for record in result}
    except: return {}

# 2. CONSULTA PRINCIPAL (ESTRUCTURA SEGURA)
def ejecutar_consulta_cypher(params_in):
    driver = get_neo_driver()
    
    # Parámetros Base
    f_val = params_in['fecha'].strftime('%Y-%m-%d')
    lote_val = str(params_in['lote']).strip()
    cypher_params = { "fecha": f_val, "lote": lote_val }
    
    # --- CONSTRUCCIÓN DE FILTROS ---
    filters = []
    # Filtros Base (Cabecera)
    filters.append("toString(c.CIACD_FEC_CARGA) CONTAINS $fecha")
    filters.append("toString(c.CIACI_LOTE) = $lote")

    # Filtros Opcionales (Cabecera)
    # Plataforma (Ya viene como código "1", "2" gracias a app_neo.py)
    plat = str(params_in.get('plataforma', '')).strip()
    if plat not in ["", "-- Todo --"]:
        cypher_params["plat"] = plat
        filters.append("toString(c.CIACV_CANAL) = $plat")

    proc = str(params_in.get('tipo_proceso', '')).strip()
    if proc not in ["", "-- Todo --"]:
        cypher_params["proc"] = proc
        filters.append("c.CIACV_PROCESO_DES = $proc")

    pago = str(params_in.get('tipo_pago', '')).strip()
    if pago not in ["", "-- Todo --"]:
        cypher_params["pago"] = pago
        filters.append("c.CIACV_TIPO_PAGO_DES = $pago")

    orig = str(params_in.get('origen', '')).strip()
    if orig:
        cypher_params["orig"] = orig
        filters.append("toLower(c.CIACV_ENTIDAD_DES) CONTAINS toLower($orig)")

    # Filtro de Moneda (Este va en el Detalle, ojo!)
    filter_moneda = ""
    mon = str(params_in.get('moneda', '')).strip()
    if mon not in ["", "-- Todo --"]:
        cypher_params["mon"] = mon
        filter_moneda = "WHERE d.CIADV_MONEDA = $mon"

    # Unimos filtros de cabecera
    where_clause_cab = "WHERE " + " AND ".join(filters)

    # --- QUERY FINAL (ORDEN CORRECTO: MATCH -> WHERE -> OPTIONAL MATCH -> RETURN) ---
    query_final = f"""
    // 1. Buscar y Filtrar CABECERA (Primero filtramos lo gordo)
    MATCH (c:USRSIOP_OACT_CON_ING_ANUL_CAB)
    {where_clause_cab}
    
    // 2. Buscar y Filtrar DETALLE
    MATCH (c)-[:HAS_DETAIL]->(d:USRSIOP_OACT_CON_ING_ANUL_DET)
    {filter_moneda}
    
    // 3. Buscar Nombres (Solo para los que pasaron el filtro)
    OPTIONAL MATCH (p_plat:USRSIOP_CPAGT_PARAMETRO_DET)
    WHERE toString(p_plat.PARDI_COD_PARAMETRO) = '150' 
      AND toString(p_plat.PARDI_COD_PARAMETRO_DET) = toString(c.CIACV_CANAL)
      
    OPTIONAL MATCH (p_orig:USRSIOP_CPAGT_PARAMETRO_DET)
    WHERE toString(p_orig.PARDI_COD_PARAMETRO) = '146' 
      AND toString(p_orig.PARDI_COD_PARAMETRO_DET) = toString(c.CIACI_ENTIDAD_COD)

    RETURN
        coalesce(p_orig.PARDV_DESCRIPCION, toString(c.CIACI_ENTIDAD_COD)) AS Origen_Recaudacion,
        c.CIACV_TIPO_PAGO_DES AS Tipo_Pago,
        coalesce(p_plat.PARDV_DESCRIPCION, toString(c.CIACV_CANAL)) AS Plataforma,
        d.CIADV_MONEDA AS Moneda,
        
        sum(coalesce(d.CIADN_IMPORTE, 0)) AS Total_Recaudacion,
        count(d) AS Cantidad_Recaudacion,
        
        sum(coalesce(d.CIADN_IMPORTE_PROC, 0)) AS Total_Plataforma,
        count(d) AS Cantidad_Plataforma,
        
        sum(coalesce(d.CIADN_IMPORTE, 0)) - sum(coalesce(d.CIADN_IMPORTE_PROC, 0)) AS Diferencia,
        'Confirmar' AS Recaudacion

    ORDER BY Origen_Recaudacion
    """
    
    st.session_state['debug_cypher_query'] = query_final
    st.session_state['debug_cypher_params'] = cypher_params

    df_data = pd.DataFrame()
    try:
        db_name = st.session_state.get("neo4j_database", "neo4j")
        with driver.session(database=db_name) as session:
            result = session.run(query_final, cypher_params)
            data = [record.data() for record in result]
            if data: df_data = pd.DataFrame(data)
    except Exception as e:
        st.error(f"Error Cypher: {e}")
        
    driver.close()
    return df_data