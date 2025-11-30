# src/datos/neo_connection.py
import streamlit as st
from neo4j import GraphDatabase

def get_neo_driver():
    """Establece y retorna el driver de conexión a Neo4j."""
    try:
        uri = st.secrets["neo4j"]["uri"]
        user = st.secrets["neo4j"]["user"]
        password = st.secrets["neo4j"]["password"]
        database = st.secrets["neo4j"]["database"]
        
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        
        # Almacenamos los datos de la base de datos en la sesión para el session run
        st.session_state["neo4j_database"] = database 
        return driver
    except Exception as e:
        st.error(f"❗ Error de conexión con Neo4j. Verifica credenciales: {e}")
        st.stop()