def analyze_symptoms(text: str) -> str:
    t = text.lower()

    if any(word in t for word in ["sang", "saignement", "coma", "évanoui"]):
        return "⚠️ URGENCE : Allez immédiatement au centre de santé le plus proche."

    if "fièvre" in t or "fievre" in t:
        return "🤒 Fièvre détectée. Hydratez-vous et consultez si >39°C."

    if "toux" in t:
        return "😷 Toux détectée. Repos conseillé. Consultez si persistante."

    return "Merci. Pouvez-vous décrire plus précisément vos symptômes ?"
