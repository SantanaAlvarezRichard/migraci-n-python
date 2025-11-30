@echo off
TITLE Reporte Neo4j - Conciliacion
echo ==========================================
echo      INICIANDO REPORTE NEO4J...
echo ==========================================
echo.

:: La ruta del proyecto se asume como el directorio actual.
:: Si necesitas el path completo: cd /d "D:\SIOP_NEO4J\Prueba_Oracle_Conciliación"

:: Ejecutamos la app_neo.py usando el Python 3.10 que tiene streamlit instalado.
:: NOTA: Revisa que la ruta de Python 3.10 sea la correcta en tu máquina.
"C:\Users\santanarj\AppData\Local\Programs\Python\Python310\python.exe" -m streamlit run app_neo.py

pause