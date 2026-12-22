from fastapi import APIRouter, Request

router = APIRouter(prefix="/ussd")

@router.post("/")
async def ussd_handler(request: Request):
    data = await request.form()
    text = data.get("text", "")

    if text == "":
        return "CON Bienvenue GariLafia\n1. Fièvre\n2. Toux"

    if text == "1":
        return "END Fièvre détectée. Rendez-vous au centre de santé."

    if text == "2":
        return "END Toux détectée. Consultez si persistante."

    return "END Choix invalide"
