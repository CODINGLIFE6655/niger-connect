"""
Script pour ajouter des données d'exemple pour tester les statistiques
"""

from app.database import add_doctor, create_user, add_consultation
from datetime import datetime, timedelta
import random

def populate_example_data():
    """Ajoute des données d'exemple à la base de données"""
    
    print("Ajout des médecins...")
    doctors_data = [
        ("Diop", "Amadou", "Cardiologie", "Hôpital Aristide Le Dantec", ["08:00-12:00", "14:00-18:00"]),
        ("Sow", "Mariam", "Pédiatrie", "Hôpital Fann", ["08:00-12:00", "14:00-18:00"]),
        ("Ndiaye", "Ibrahima", "Neurologie", "Hôpital Général", ["09:00-13:00", "15:00-19:00"]),
        ("Fall", "Aïssatou", "Dermatologie", "Polyclinique du Plateau", ["10:00-14:00", "16:00-20:00"]),
        ("Ba", "Ousmane", "Gastroentérologie", "Hôpital Aristide Le Dantec", ["08:00-12:00", "14:00-18:00"]),
    ]
    
    doctors_ids = []
    for nom, prenom, specialite, hospital, horaires in doctors_data:
        doctor_id = add_doctor(nom, prenom, specialite, hospital, horaires, "disponible")
        doctors_ids.append(doctor_id)
        print(f"  ✓ Dr {nom} {prenom} ({specialite})")
    
    print("\nAjout des utilisateurs...")
    users_data = [
        ("user1@example.com", "password123"),
        ("user2@example.com", "password123"),
        ("user3@example.com", "password123"),
        ("user4@example.com", "password123"),
        ("user5@example.com", "password123"),
    ]
    
    users_ids = []
    for email, password in users_data:
        user_id = create_user(email, password)
        if user_id:
            users_ids.append(user_id)
            print(f"  ✓ {email}")
    
    print("\nAjout des consultations d'exemple...")
    specialties = ["Cardiologie", "Pédiatrie", "Neurologie", "Dermatologie", "Gastroentérologie"]
    symptoms_list = [
        "Douleurs thoraciques et essoufflement",
        "Fièvre et toux persistante",
        "Maux de tête et vertiges",
        "Éruption cutanée et démangeaisons",
        "Problèmes digestifs et nausées"
    ]
    
    consultation_count = 0
    
    # Ajouter des consultations sur les 12 derniers mois
    for i in range(50):
        user_id = random.choice(users_ids)
        doctor_id = random.choice(doctors_ids)
        specialty = random.choice(specialties)
        symptoms = random.choice(symptoms_list)
        diagnosis = f"Diagnostic pour {symptoms}"
        
        # Créer une date aléatoire dans les 12 derniers mois
        days_back = random.randint(0, 365)
        consultation_date = datetime.now() - timedelta(days=days_back)
        
        try:
            consultation_id = add_consultation(user_id, doctor_id, specialty, symptoms, diagnosis)
            consultation_count += 1
        except Exception as e:
            print(f"  Erreur lors de l'ajout de consultation: {e}")
    
    print(f"  ✓ {consultation_count} consultations ajoutées")
    
    print("\n✅ Données d'exemple ajoutées avec succès!")
    print(f"   - {len(doctors_ids)} médecins")
    print(f"   - {len(users_ids)} utilisateurs")
    print(f"   - {consultation_count} consultations")

if __name__ == "__main__":
    populate_example_data()
