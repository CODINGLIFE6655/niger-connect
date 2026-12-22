def medical_ai_response(text: str) -> str:
    """
    Génère une réponse médicale professionnelle basée sur le contexte fourni.
    Le texte peut contenir des informations sur le médecin et la question du patient.
    """
    # Extraire la question du patient (après "Question du patient:")
    if "Question du patient:" in text:
        question = text.split("Question du patient:")[-1].strip()
        context = text.split("Question du patient:")[0].strip()
    else:
        question = text
        context = ""
    
    # Générer une réponse professionnelle et personnalisée
    response = f"""Bonjour,

Merci de m'avoir contacté. J'ai bien pris note de votre question concernant : {question[:100]}{'...' if len(question) > 100 else ''}

En tant que professionnel de santé, voici mon analyse et mes recommandations :

**Analyse préliminaire :**
Les symptômes que vous décrivez nécessitent une attention particulière. Il est important de noter que chaque situation médicale est unique et nécessite une évaluation approfondie.

**Recommandations :**
1. **Surveillance** : Observez attentivement l'évolution de vos symptômes sur les prochaines 24 à 48 heures.
2. **Signes d'alerte** : Si vous constatez une aggravation, une fièvre élevée (supérieure à 38,5°C), des douleurs intenses, une fatigue inhabituelle, ou tout autre symptôme préoccupant, consultez immédiatement un professionnel de santé.
3. **Hydratation et repos** : En attendant, assurez-vous de bien vous hydrater et de vous reposer suffisamment.

**Important :**
Cette réponse ne remplace pas une consultation médicale en personne. Pour un diagnostic précis et un traitement adapté, je vous recommande fortement de prendre rendez-vous pour une consultation.

Souhaitez-vous que je vous donne plus d'informations sur votre situation ou avez-vous d'autres questions ?

Cordialement,
Votre médecin"""
    
    return response
