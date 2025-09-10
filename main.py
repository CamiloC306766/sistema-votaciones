from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import sessionmaker
from sqlalchemy import func
from ConexionDB import engine
from models import Base

#Crear las tablas automáticamente si no existen
Base.metadata.create_all(bind=engine)

# Modelos de la DB
Voter = Base.classes.Voter
Candidate = Base.classes.Candidate
Vote = Base.classes.votes

# Crear sesión de base de datos
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

app = FastAPI(title="Sistema de Votaciones")


# ESQUEMAS DE VALIDACIÓN
class VoterCreate(BaseModel):
    name: str
    email: str

class CandidateCreate(BaseModel):
    name: str
    party: str | None = None
    email: str | None = None  # opcional, para evitar duplicidad con votantes

class VoteCreate(BaseModel):
    voter_id: int
    candidate_id: int


# ENDPOINTS DE VOTANTES
@app.post("/voters")
def create_voter(voter: VoterCreate):
    session = SessionLocal()

    # Validación: email ya registrado como votante
    db_voter = session.query(Voter).filter(Voter.email == voter.email).first()
    if db_voter:
        session.close()
        raise HTTPException(status_code=400, detail="El email ya está registrado como votante")

    # Validación: email ya registrado como candidato
    db_candidate = session.query(Candidate).filter(Candidate.name == voter.name).first()
    if db_candidate:
        session.close()
        raise HTTPException(status_code=400, detail="Este nombre ya está registrado como candidato")

    new_voter = Voter(name=voter.name, email=voter.email, has_voted=False)
    session.add(new_voter)
    session.commit()
    session.refresh(new_voter)
    session.close()
    return {"message": "Votante registrado", "voter": {"id": new_voter.id, "name": new_voter.name, "email": new_voter.email}}

@app.get("/voters")
def get_voters():
    session = SessionLocal()
    voters = session.query(Voter).all()
    session.close()
    return voters

@app.get("/voters/{voter_id}")
def get_voter(voter_id: int):
    session = SessionLocal()
    voter = session.query(Voter).filter(Voter.id == voter_id).first()
    session.close()
    if not voter:
        raise HTTPException(status_code=404, detail="Votante no encontrado")
    return voter

@app.delete("/voters/{voter_id}")
def delete_voter(voter_id: int):
    session = SessionLocal()
    voter = session.query(Voter).filter(Voter.id == voter_id).first()
    if not voter:
        session.close()
        raise HTTPException(status_code=404, detail="Votante no encontrado")
    session.delete(voter)
    session.commit()
    session.close()
    return {"message": f"Votante con id {voter_id} eliminado"}


# ENDPOINTS DE CANDIDATOS
@app.post("/candidates")
def create_candidate(candidate: CandidateCreate):
    session = SessionLocal()

    # Validar que no exista un votante con el mismo email
    if candidate.email:
        db_voter = session.query(Voter).filter(Voter.email == candidate.email).first()
        if db_voter:
            session.close()
            raise HTTPException(status_code=400, detail="No puede registrar un candidato que ya es votante")

    # Validar que no exista un candidato con el mismo nombre
    db_candidate = session.query(Candidate).filter(Candidate.name == candidate.name).first()
    if db_candidate:
        session.close()
        raise HTTPException(status_code=400, detail="Ya existe un candidato con este nombre")

    new_candidate = Candidate(name=candidate.name, party=candidate.party, votes=0)
    session.add(new_candidate)
    session.commit()
    session.refresh(new_candidate)
    session.close()
    return {"message": "Candidato registrado", "candidate": {"id": new_candidate.id, "name": new_candidate.name}}

@app.get("/candidates")
def get_candidates():
    session = SessionLocal()
    candidates = session.query(Candidate).all()
    session.close()
    return candidates

@app.get("/candidates/{candidate_id}")
def get_candidate(candidate_id: int):
    session = SessionLocal()
    candidate = session.query(Candidate).filter(Candidate.id == candidate_id).first()
    session.close()
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    return candidate

@app.delete("/candidates/{candidate_id}")
def delete_candidate(candidate_id: int):
    session = SessionLocal()
    candidate = session.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        session.close()
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    session.delete(candidate)
    session.commit()
    session.close()
    return {"message": f"Candidato con id {candidate_id} eliminado"}


# ENDPOINTS DE VOTOS
@app.post("/votes")
def create_vote(vote: VoteCreate):
    session = SessionLocal()

    # Validar votante
    voter = session.query(Voter).filter(Voter.id == vote.voter_id).first()
    if not voter:
        session.close()
        raise HTTPException(status_code=404, detail="Votante no encontrado")
    if voter.has_voted:
        session.close()
        raise HTTPException(status_code=400, detail="El votante ya emitió su voto")

    # Validar candidato
    candidate = session.query(Candidate).filter(Candidate.id == vote.candidate_id).first()
    if not candidate:
        session.close()
        raise HTTPException(status_code=404, detail="Candidato no encontrado")

    # Registrar voto y actualizar integridad
    new_vote = Vote(voter_id=vote.voter_id, candidate_id=vote.candidate_id)
    voter.has_voted = True
    candidate.votes += 1
    session.add(new_vote)
    session.commit()
    session.refresh(new_vote)
    session.close()
    return {"message": "Voto registrado", "vote": {"id": new_vote.id, "voter_id": new_vote.voter_id, "candidate_id": new_vote.candidate_id}}

@app.get("/votes")
def get_votes():
    session = SessionLocal()
    votes = session.query(Vote).all()
    session.close()
    return votes

@app.get("/votes/statistics")
def get_vote_statistics():
    session = SessionLocal()

    total_votes = session.query(func.count(Vote.id)).scalar()
    total_voters_voted = session.query(func.count(Voter.id)).filter(Voter.has_voted == True).scalar()
    candidates = session.query(Candidate).all()

    stats = []
    for c in candidates:
        percentage = (c.votes / total_votes * 100) if total_votes > 0 else 0
        stats.append({"candidate": c.name, "votes": c.votes, "percentage": round(percentage, 2)})

    session.close()
    return {"total_votes": total_votes, "total_voters_voted": total_voters_voted, "results": stats}