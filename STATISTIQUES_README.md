# 📊 Système de Statistiques - GariLafia

## Description

Un système complet de statistiques et de rapports pour la plateforme médicale GariLafia, offrant des graphiques professionnels et des informations détaillées sur les activités de la plateforme.

## Fonctionnalités

### 📈 Graphiques et Visualisations

1. **Consultations par Mois** - Graphique linéaire montrant l'évolution des consultations sur les 12 derniers mois
2. **Consultations par Spécialité** - Graphique en donut montrant la distribution par domaine médical
3. **Médecins les Plus Consultés** - Tableau ranking les 5 meilleurs médecins par nombre de consultations

### 📊 Cartes de Statistiques

- **Consultations Totales** - Nombre total de consultations effectuées
- **Utilisateurs Enregistrés** - Nombre total d'utilisateurs inscrits
- **Médecins Disponibles** - Nombre de médecins dans le système

### 🎨 Design Professionnel

- Interface moderne et responsive
- Animations fluides et transitions
- Palette de couleurs cohérente avec le reste de l'application
- Adapté aux appareils mobiles

## Installation & Configuration

### 1. Dépendances

Les dépendances nécessaires sont:
- `Chart.js 4.4.0` - Pour les graphiques (chargé via CDN)
- `Bootstrap 5.3.8` - Pour le styling (déjà disponible)

### 2. Base de Données

La table `consultations` est automatiquement créée lors du démarrage de l'application:

```sql
CREATE TABLE IF NOT EXISTS consultations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    doctor_id INTEGER,
    specialite TEXT,
    symptoms TEXT,
    diagnosis TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
)
```

### 3. Ajouter des Données d'Exemple

Pour tester le système avec des données d'exemple:

```bash
python populate_data.py
```

Cela va:
- Ajouter 5 médecins avec leurs spécialités
- Créer 5 utilisateurs de test
- Générer 50 consultations distribuées sur les 12 derniers mois

## Utilisation

### Accéder aux Statistiques

1. **Via le modal d'administration:**
   - Cliquer sur le bouton "Panneau d'administration" dans l'accueil
   - Cliquer sur "Voir les statistiques"

2. **Via URL directe:**
   - `http://localhost:8000/statistiques`

### Enregistrer une Consultation

Pour enregistrer une consultation, utilisez l'API:

```python
from app.database import add_consultation

add_consultation(
    user_id=1,
    doctor_id=2,
    specialite="Cardiologie",
    symptoms="Douleurs thoraciques",
    diagnosis="Hypertension artérielle"
)
```

## Architecture

### Routes FastAPI

```
GET  /statistiques         - Page des statistiques
GET  /api/statistiques     - API pour les données JSON
```

### Fonctions Base de Données

```python
add_consultation()              # Ajouter une consultation
get_all_consultations()         # Récupérer toutes les consultations
get_consultations_by_user()     # Consultations d'un utilisateur
get_statistics()                # Récupérer les statistiques agrégées
```

### Template

- `app/templates/statistiques.html` - Page complète avec tous les graphiques

## Format des Données

### Consultations

```json
{
  "id": 1,
  "user_id": 1,
  "doctor_id": 2,
  "specialite": "Cardiologie",
  "symptoms": "Douleurs thoraciques",
  "diagnosis": "Hypertension",
  "created_at": "2024-01-21 10:30:00",
  "email": "user@example.com",
  "nom": "Diop",
  "prenom": "Amadou"
}
```

### Statistiques Agrégées

```json
{
  "total_consultations": 50,
  "total_users": 5,
  "total_doctors": 5,
  "consultations_by_specialty": [
    {"specialite": "Cardiologie", "count": 10},
    {"specialite": "Pédiatrie", "count": 8}
  ],
  "consultations_by_month": [
    {"month": "2024-01", "count": 5},
    {"month": "2024-02", "count": 7}
  ],
  "top_doctors": [
    {
      "id": 1,
      "nom": "Diop",
      "prenom": "Amadou",
      "specialite": "Cardiologie",
      "consultations_count": 12
    }
  ]
}
```

## Personnalisation

### Modifier les Couleurs

Éditez les styles dans `statistiques.html`:

```html
<!-- Graphique par mois -->
borderColor: '#28a745',  <!-- Vert -->
backgroundColor: 'rgba(40, 167, 69, 0.1)',

<!-- Couleurs donut -->
colors = [
    '#28a745',  // Vert
    '#0d6efd',  // Bleu
    '#ffc107',  // Orange
    '#dc3545',  // Rouge
]
```

### Changer la Fréquence de Rafraîchissement

Par défaut, les statistiques se rafraîchissent toutes les 30 secondes:

```javascript
// Changer l'intervalle (en millisecondes)
setInterval(loadStatistics, 30000);  // 30 secondes
setInterval(loadStatistics, 60000);  // 1 minute
```

## Sécurité

- ✅ Authentification requise pour accéder aux statistiques
- ✅ Vérification des droits d'accès
- ✅ Données JSON sécurisées via API

## Performance

- Les statistiques sont calculées à la demande
- Les données sont chargées via AJAX pour une meilleure UX
- Graphiques optimisés avec Chart.js

## 🚀 Prochaines Améliorations Possibles

- [ ] Filtrage par plage de dates
- [ ] Export des données en PDF/Excel
- [ ] Graphiques personnalisables
- [ ] Alertes pour métriques clés
- [ ] Comparaison périodes
- [ ] Dashboard personnalisés par rôle

## Support

Pour toute question ou problème, consultez la documentation principale de GariLafia.
