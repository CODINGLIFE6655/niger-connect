from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
import uuid
from app.database import (
    get_all_doctors, 
    get_doctor_by_id, 
    add_doctor, 
    update_doctor, 
    delete_doctors
)

router = APIRouter(prefix="/doctors")

# Dossier pour stocker les photos
UPLOAD_DIR = "app/static/images/doctors"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class DoctorCreate(BaseModel):
    nom: str
    prenom: str
    specialite: str
    hospital: str
    horaires: List[str]
    etat: str

class DoctorUpdate(BaseModel):
    nom: str
    prenom: str
    specialite: str
    hospital: str
    horaires: List[str]
    etat: str

class DoctorDelete(BaseModel):
    ids: List[int]

@router.get("/")
def list_doctors():
    """Récupère tous les médecins"""
    return get_all_doctors()

@router.get("/{doctor_id}")
def get_doctor(doctor_id: int):
    """Récupère un médecin par son ID"""
    doctor = get_doctor_by_id(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Médecin non trouvé")
    return doctor

@router.post("/")
async def create_doctor(
    nom: str = Form(...),
    prenom: str = Form(...),
    specialite: str = Form(...),
    hospital: str = Form(...),
    horaires: str = Form(...),  # JSON string
    etat: str = Form(...),
    photo: Optional[UploadFile] = File(None)
):
    """Crée un nouveau médecin"""
    import json
    
    horaires_list = json.loads(horaires)
    photo_path = None
    
    # Gérer l'upload de la photo
    if photo and photo.filename:
        # Générer un nom unique pour le fichier
        file_ext = os.path.splitext(photo.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        photo_path = f"doctors/{unique_filename}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        # Sauvegarder le fichier
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo.file, buffer)
    
    doctor_id = add_doctor(
        nom=nom,
        prenom=prenom,
        specialite=specialite,
        hospital=hospital,
        horaires=horaires_list,
        etat=etat,
        photo=photo_path
    )
    return {"id": doctor_id, "message": "Médecin ajouté avec succès"}

@router.put("/{doctor_id}")
async def update_doctor_route(
    doctor_id: int,
    nom: str = Form(...),
    prenom: str = Form(...),
    specialite: str = Form(...),
    hospital: str = Form(...),
    horaires: str = Form(...),  # JSON string
    etat: str = Form(...),
    photo: Optional[UploadFile] = File(None),
    keep_photo: str = Form("false")  # "true" si on garde l'ancienne photo
):
    """Met à jour un médecin"""
    import json
    
    horaires_list = json.loads(horaires)
    photo_path = None
    
    # Si on garde l'ancienne photo, récupérer le chemin actuel
    if keep_photo == "true":
        current_doctor = get_doctor_by_id(doctor_id)
        if current_doctor:
            photo_path = current_doctor.get("photo")
    
    # Gérer l'upload d'une nouvelle photo
    if photo and photo.filename:
        # Supprimer l'ancienne photo si elle existe
        current_doctor = get_doctor_by_id(doctor_id)
        if current_doctor and current_doctor.get("photo"):
            old_photo_path = os.path.join("app/static/images", current_doctor["photo"])
            if os.path.exists(old_photo_path):
                os.remove(old_photo_path)
        
        # Générer un nom unique pour le fichier
        file_ext = os.path.splitext(photo.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_ext}"
        photo_path = f"doctors/{unique_filename}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        
        # Sauvegarder le fichier
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(photo.file, buffer)
    
    success = update_doctor(
        doctor_id=doctor_id,
        nom=nom,
        prenom=prenom,
        specialite=specialite,
        hospital=hospital,
        horaires=horaires_list,
        etat=etat,
        photo=photo_path
    )
    if not success:
        raise HTTPException(status_code=404, detail="Médecin non trouvé")
    return {"message": "Médecin modifié avec succès"}

@router.delete("/")
def delete_doctors_route(doctor_delete: DoctorDelete):
    """Supprime un ou plusieurs médecins"""
    deleted_count = delete_doctors(doctor_delete.ids)
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="Aucun médecin trouvé")
    return {"message": f"{deleted_count} médecin(s) supprimé(s) avec succès", "count": deleted_count}
