Sistema de Votaciones con FastAPI

En este proyecto implemente un sistema de votaciones utilizando FastAPI, SQLAlchemy y una base de datos (SQL Server o MySQL).
Permite gestionar votantes, candidatos y registrar votos de manera sencilla mediante una API REST.

Características

CRUD de votantes (crear, listar, ver y eliminar)

CRUD de candidatos (crear, listar, ver y eliminar)

Registro de votos con validaciones:

Verifica que el votante no sea candidato.

Evita que un votante vote más de una vez.

Actualiza automáticamente el campo has_voted en la base de datos.

Incrementa el contador de votos del candidato seleccionado.

Estadísticas en tiempo real de los votos emitidos.



Requisitos

Python 3.10+

Instalar dependencias necesarias:

pip install fastapi uvicorn sqlalchemy pydantic pymysql


Si usas SQL Server, instala también:

pip install pyodbc


Configuración de Base de Datos

Este proyecto soporta SQL Server y MySQL.
Solo edita el archivo ConexionDB.py para usar el motor de tu preferencia.

Ejemplo conexión SQL Server (Mi caso)
DATABASE_URL = (
    r"mssql+pyodbc://@DESKTOP-JE6CD5O\MSSQLSERVER01/votaciones"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

Ejemplo conexión MySQL
DATABASE_URL = "mysql+pymysql://usuario:contraseña@localhost/votaciones"


Ejecución del Proyecto

Clona el repositorio o copia los archivos a tu PC.

Asegúrate de que la base de datos votaciones exista en tu servidor.

Ejecuta el servidor con el siguiente comando en el powershell:

python -m uvicorn main:app --reload


Abre en tu navegador:
http://127.0.0.1:8000/docs

Aquí podrás probar los endpoints usando la interfaz de Swagger UI.


o por otro lado puedes probar los endpoints usando postman abre en row para ingresar datos con la estructura que estipulo

http://127.0.0.1:8000/voters esta direccion para votantes

donde la estructura para anadirlos es la siguiente
{
  "name": "Checo Perez",
  "email": "Checo@gmai.com"
}

http://127.0.0.1:8000/candidates esta es para candidatos

donde la estructura para anadirlos es la siguiente

{ 
    "name": "María López",
    "party": "Partido Azul"
}

http://127.0.0.1:8000/votes esta es para los votos

donde la estructura de asignacion de votos es la siguiente

{ 
    "voter_id": 1, 
    "candidate_id": 1 
}

http://127.0.0.1:8000/votes/statistics esta es para los votos, se pueden ver desde el get, con el porcentaje etc..

Los endpoints siguen patrones RESTful para facilitar su uso e integración.


👨‍💻 Autor

Camilo Andrés Castrillón
Proyecto desarrollado como práctica de FastAPI + SQLAlchemy + Base de Datos.