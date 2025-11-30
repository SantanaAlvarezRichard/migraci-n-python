import streamlit as st
from neo4j import GraphDatabase
import os

uri = "bolt://172.19.78.107:7687"
user = "neo4j"
password = "password"
database = "neo4j"

output_file = "schema_output.txt"

try:
    with open(output_file, "w") as f:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        f.write("Connected to Neo4j\n")
        
        with driver.session(database=database) as session:
            result = session.run("CALL db.labels()")
            labels = [r["label"] for r in result]
            f.write(f"Labels found: {labels}\n")
            
            for label in labels:
                query = f"MATCH (n:{label}) RETURN keys(n) AS props LIMIT 1"
                res = session.run(query)
                props = [r["props"] for r in res]
                f.write(f"Label: {label}, Properties: {props}\n")
                
        driver.close()
    st.write("Schema written to schema_output.txt")
except Exception as e:
    with open(output_file, "w") as f:
        f.write(f"Error: {e}")
    st.write(f"Error: {e}")

os._exit(0)
