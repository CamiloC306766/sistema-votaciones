from sqlalchemy import create_engine, text

#  URL de conexión a SQL Server
DATABASE_URL = (
    r"mssql+pyodbc://@DESKTOP-JE6CD5O\MSSQLSERVER01/votaciones"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
        #Usa text() para ejecutar SQL plano
        result = connection.execute(text("SELECT @@VERSION"))
        for row in result:
            print("Conexión exitosa a SQL Server")
            print("Versión del servidor:", row[0])
except Exception as e:
    print("Error de conexión:", e)