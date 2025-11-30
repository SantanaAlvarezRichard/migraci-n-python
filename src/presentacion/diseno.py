import streamlit as st

def configurar_pagina():
    st.set_page_config(page_title="Reporte Neo4j", layout="wide")

def cargar_css():
    st.markdown("""
    <style>
    /* 1. FONDO Y FUENTE GENERAL */
    .stApp {
        background-color: #FFFFFF;
        font-family: Arial, Helvetica, sans-serif;
    }
    #MainMenu, footer, header {visibility: hidden;}

    /* 2. BARRA AZUL */
    .blue-bar {
        background-color: #E6F2FF;
        border-top: 1px solid #A9CCE3;
        border-bottom: 1px solid #A9CCE3;
        color: #003366;
        padding: 5px;
        text-align: center;
        font-weight: bold;
        font-size: 14px;
        margin-bottom: 20px;
    }

    /* 3. ETIQUETAS (LABELS) */
    .filter-label {
        text-align: right;
        font-weight: bold;
        color: #003366;
        padding-top: 6px; 
        padding-right: 15px;
        font-size: 11px;
        white-space: nowrap;
    }

    /* 4. INPUTS Y SELECTS */
    div[data-baseweb="input"], 
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #767676 !important;
        border-radius: 0px !important;
        box-shadow: none !important;
        padding: 0px !important;
        min-height: 26px !important; 
        height: 26px !important;
    }

    div[data-baseweb="input"] > div > input,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div {
        color: #000000 !important;
        font-family: Arial, sans-serif !important;
        font-size: 11px !important;
        min-height: 26px !important;
        height: 26px !important;
        line-height: 26px !important;
        padding: 0px 4px !important; 
        display: flex !important;
        align-items: center !important;
    }
    
    /* ICONO DEL CALENDARIO (CLICKEABLE) */
    div[data-testid="stDateInput"] svg { display: none !important; }
    
    div[data-testid="stDateInput"] input {
        background-image: url('https://img.icons8.com/office/16/calendar.png') !important;
        background-repeat: no-repeat !important;
        background-position: right 5px center !important;
        background-size: 16px !important;
        padding-right: 25px !important;
        cursor: pointer !important;
    }

    div[data-baseweb="select"] svg {
        fill: #000000 !important;
        height: 12px !important;
        width: 12px !important;
        margin-right: 5px !important;
    }

    div[data-baseweb="input"]:focus-within, 
    div[data-baseweb="select"] > div:focus-within {
        border: 1px solid #000000 !important;
        box-shadow: none !important;
        outline: none !important;
    }

    /* 5. BOTONES */
    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(to bottom, #E8F0FF 0%, #B0C4DE 100%) !important;
        border: 1px solid #7093C9 !important;
        color: #003366 !important;
        font-family: Arial, sans-serif !important;
        font-weight: bold !important;
        font-size: 11px !important;
        height: 26px !important;
        min-height: 26px !important;
        padding: 0px 5px !important;
        border-radius: 3px !important;
        white-space: nowrap !important;
        width: 100% !important;
        display: block !important;
        line-height: 24px !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: #DCE6F5 !important;
        border-color: #003366 !important;
        color: #000000 !important;
    }
    
    div[data-testid="stVerticalBlock"] > div {
        gap: 0.3rem !important;
    }

    /* 6. ESTILOS PARA LA TABLA HTML (HEADER AZUL Y FILAS ZEBRA) */
    th {
        background-color: #B8DBFE !important; 
        color: #003366 !important;            
        font-weight: bold !important;
        border: 1px solid #A9CCE3 !important; 
        text-align: center !important;
        font-size: 12px !important;
    }
    td {
        border: 1px solid #A9CCE3 !important;
        padding: 5px !important;
        text-align: center !important;
        color: #000000 !important;
        font-size: 12px !important;
    }
    table {
        width: 100% !important;
        border-collapse: collapse !important;
        font-family: Arial, sans-serif !important;
    }
    </style>
    """, unsafe_allow_html=True)

def mostrar_titulo_azul():
    st.markdown('<div class="blue-bar">NEO4J - REPORTE CONSOLIDADO DE CONCILIACIÓN</div>', unsafe_allow_html=True)