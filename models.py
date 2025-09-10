from sqlalchemy.ext.automap import automap_base
from sqlalchemy.orm import Session
from ConexionDB import engine

#  Cargar el esquema existente
Base = automap_base()
Base.prepare(autoload_with=engine)

#  Ahora mapeamos las clases según los nombres de tablas existentes
Voter = Base.classes.Voter
Candidate = Base.classes.Candidate
Vote = Base.classes.votes