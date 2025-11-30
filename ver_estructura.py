from neo4j import GraphDatabase

# TUS CREDENCIALES (Las que usas en app_neo.py)
URI = "bolt://172.19.78.107:7687"
AUTH = ("neo4j", "password") # <--- Pon tu contraseña real aquí

def obtener_esquema():
    driver = GraphDatabase.driver(URI, auth=AUTH)
    try:
        with driver.session(database="neo4j") as session:
            print("\n=== 1. LISTA DE ETIQUETAS (Tipos de Nodos) ===")
            # Obtener todos los tipos de nodos
            result = session.run("CALL db.labels()")
            labels = [r["label"] for r in result]
            
            for label in labels:
                print(f"\n---> NODO: :{label}")
                # Para cada etiqueta, obtenemos las propiedades de un nodo de ejemplo
                query_props = f"MATCH (n:{label}) RETURN keys(n) AS props LIMIT 1"
                res_props = session.run(query_props).single()
                if res_props:
                    print(f"     PROPIEDADES: {res_props['props']}")
                else:
                    print("     (Sin datos para mostrar propiedades)")
                    
    except Exception as e:
        print(f"ERROR: {e}")
    finally:
        driver.close()

if __name__ == "__main__":
    obtener_esquema()