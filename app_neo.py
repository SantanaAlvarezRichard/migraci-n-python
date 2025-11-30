import sys
import os
sys.path.append(os.path.dirname(__file__)) 

import streamlit as st
from datetime import datetime
from src.presentacion import diseno
from src.logica import neo_logic as exportacion 
from src.datos.neo_queries import cargar_filtros_neo as cargar_filtros_db 

diseno.configurar_pagina()
diseno.cargar_css()
diseno.mostrar_titulo_azul()

# 1. Cargar Filtros (Ahora trae el mapa_plataformas)
opciones = cargar_filtros_db()

if "error_fecha_neo" not in st.session_state: st.session_state.error_fecha_neo = False
if "error_lote_neo" not in st.session_state: st.session_state.error_lote_neo = False

if st.session_state.error_fecha_neo:
    st.markdown("""<style>div[data-baseweb="input"] { border: 2px solid red !important; }</style>""", unsafe_allow_html=True)

def crear_fila_filtro(etiqueta, widget_function, key_name, opciones_lista=None, extra_args=None):
    c1, c2, c3 = st.columns([1.5, 2.0, 6.5]) 
    with c1:
        st.markdown(f'<div class="filter-label">{etiqueta}</div>', unsafe_allow_html=True)
    with c2:
        args = {"label": "hidden", "key": key_name, "label_visibility": "collapsed"}
        if opciones_lista: args["options"] = opciones_lista
        if extra_args: args.update(extra_args)
        return widget_function(**args)

# Fecha
c_f1, c_f2, c_f3 = st.columns([1.5, 2.0, 6.5])
with c_f1:
    st.markdown('<div class="filter-label">Fecha de Proceso:</div>', unsafe_allow_html=True)
with c_f2:
    fecha_dt = st.date_input("hidden", value=datetime.now(), key="in_fecha_neo", format="DD/MM/YYYY", label_visibility="collapsed")

# Lote
lote = crear_fila_filtro("Lote:", st.text_input, "in_lote_neo")
if st.session_state.error_lote_neo:
    st.markdown('<div style="color:red; font-size:11px; margin-left: 140px;">Seleccione Lote</div>', unsafe_allow_html=True)

# --- PLATAFORMA (LÓGICA ESPECIAL: Nombre -> Código) ---
mapa_plat = opciones.get("mapa_plataformas", {})
# Lista para el combo: "-- Todo --" + Nombres Ordenados
lista_visual_plat = ["-- Todo --"] + sorted(list(mapa_plat.keys()))

# El usuario ve NOMBRES ("OAC", "APP")
plat_seleccionada = crear_fila_filtro("Plataforma:", st.selectbox, "in_plat_neo", lista_visual_plat)

# Nosotros obtenemos el CÓDIGO ("1", "2")
plat_codigo = "-- Todo --"
if plat_seleccionada != "-- Todo --":
    plat_codigo = mapa_plat.get(plat_seleccionada, "")
# ------------------------------------------------------

tipo_proceso = crear_fila_filtro("Tipo Proceso:", st.selectbox, "in_proc_neo", opciones["tipos_proceso"])
origen = crear_fila_filtro("Origen de Recaudación:", st.text_input, "in_orig_neo")
tipo_pago = crear_fila_filtro("Tipo Pago:", st.selectbox, "in_pago_neo", opciones["tipos_pago"])
moneda = crear_fila_filtro("Moneda:", st.selectbox, "in_moneda_neo", opciones["monedas"])

st.write("") 

# Botones
col_pad, col_b1, col_b2, col_b3, col_b4, col_b5, col_end = st.columns([1.5, 0.9, 0.9, 0.9, 1.6, 1.6, 4.0])

with col_b1:
    btn_consultar = st.button("Consultar")
with col_b2:
    btn_limpiar = st.button("Limpiar")
with col_b3:
    if "excel_blob_neo" in st.session_state and st.session_state["excel_blob_neo"]:
        st.download_button("Exportar", data=st.session_state["excel_blob_neo"], file_name="Reporte_Neo4j.xlsx", mime="application/vnd.ms-excel")
    else:
        st.button("Exportar", disabled=True)
with col_b4:
    st.button("Consolidado Fecha Pago")
with col_b5:
    mostrar_hoja = False
    if "datos_reporte_neo" in st.session_state and not st.session_state["datos_reporte_neo"].empty:
        mostrar_hoja = True
    if mostrar_hoja:
        st.button("Hoja de Trabajo")
    else:
        st.empty()

if btn_consultar:
    st.session_state.error_fecha_neo = False
    st.session_state.error_lote_neo = False
    
    if not fecha_dt: st.session_state.error_fecha_neo = True; st.rerun()
    if not lote.strip(): st.session_state.error_lote_neo = True; st.error("⚠️ Seleccione Lote"); st.stop()

    filtros = {
        "fecha": fecha_dt, 
        "lote": lote, 
        "plataforma": plat_codigo, # ¡ENVIAMOS EL CÓDIGO!
        "tipo_proceso": tipo_proceso, 
        "origen": origen.strip() if origen else "",
        "tipo_pago": tipo_pago, 
        "moneda": moneda
    }

    with st.spinner("Procesando consulta Cypher..."):
        df_res = exportacion.procesar_reporte_neo(filtros)

    st.session_state["datos_reporte_neo"] = df_res
    
    if not df_res.empty:
        st.session_state["excel_blob_neo"] = exportacion.crear_archivo_excel(df_res)
    else:
        st.session_state["excel_blob_neo"] = None
        st.warning("No existe información en Neo4j para mostrar.")

    st.rerun()

if "datos_reporte_neo" in st.session_state and not st.session_state["datos_reporte_neo"].empty:
    df = st.session_state["datos_reporte_neo"]
    st.markdown("<br>", unsafe_allow_html=True)

    def aplicar_estilos_grid(df_input):
        COLOR_ROW_ALT = "#E2F0FE"
        styler = df_input.style.set_table_attributes('class="dataframe"')
        try: styler.hide(axis="index") 
        except: styler.hide_index()
        
        def color_alterno(row):
            return [f'background-color: {COLOR_ROW_ALT}' if row.name % 2 != 0 else 'background-color: white'] * len(row)
        styler.apply(color_alterno, axis=1)

        styler.map(lambda x: 'font-weight: bold; color: #003366; background-color: #DEEBF7; cursor: pointer;', subset=['Recaudación'])
        styler.format("{:.2f}", subset=["Total Recaudación", "Diferencia", "Total Plataforma"])
        styler.set_properties(subset=["Origen Recaudación", "Tipo Pago"], **{'text-align': 'left'})
        return styler

    html_table = aplicar_estilos_grid(df).to_html(escape=False)
    st.markdown(html_table, unsafe_allow_html=True)

if btn_limpiar:
    st.session_state.clear()
    st.rerun()