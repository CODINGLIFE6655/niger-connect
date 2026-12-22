from fastapi import FastAPI, Request, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel, EmailStr
from app.database import (
    create_user,
    verify_password,
    get_user_by_id,
    update_user_balance,
    create_transaction,
    get_user_transactions
)
import secrets
import os
import sys
import time
from threading import Thread

# ==========================================
# INITIALISATION DE L'APPLICATION
# ==========================================

app = FastAPI(title="Niger Connect")

SECRET_KEY = secrets.token_urlsafe(32)

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY
)

templates = Jinja2Templates(directory="app/templates")


# ==========================================
# CONFIGURATION DES FICHIERS STATIQUES
# ==========================================

os.makedirs("app/static/js", exist_ok=True)
os.makedirs("app/static/css", exist_ok=True)
os.makedirs("app/static/images", exist_ok=True)

if os.path.exists("app/bootstrap-5.3.8-dist"):
    app.mount(
        "/static/bootstrap",
        StaticFiles(directory="app/bootstrap-5.3.8-dist"),
        name="bootstrap"
    )

app.mount(
    "/static/js",
    StaticFiles(directory="app/static/js"),
    name="js"
)

app.mount(
    "/static/images",
    StaticFiles(directory="app/static/images"),
    name="images"
)

app.mount(
    "/static/css",
    StaticFiles(directory="app/static/css"),
    name="css"
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)


# ==========================================
# GESTION DES UTILISATEURS ET DES SESSIONS
# ==========================================

def restart_app():
    """Redémarre l'application."""
    time.sleep(1)
    os.execv(sys.executable, [sys.executable] + sys.argv)


def get_current_user(request: Request):
    user_id = request.session.get("user_id")

    if not user_id:
        return None

    return get_user_by_id(user_id)


# ==========================================
# MODÈLES PYDANTIC
# ==========================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    nom: str = None
    prenom: str = None
    phone_number: str = None


class TransactionRequest(BaseModel):
    action: str
    amount: float
    recipient: str = None
    region: str = None


# ==========================================
# PAGE SPLASH
# ==========================================

@app.get("/splash")
def splash_page(request: Request):

    if request.session.get("user_id"):
        return RedirectResponse(url="/", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="splash.html"
    )


# ==========================================
# REDÉMARRAGE DE L'APPLICATION
# ==========================================

@app.get("/restart")
async def restart(request: Request):

    Thread(target=restart_app, daemon=True).start()

    return {
        "message": "Application redémarrée...",
        "status": "restarting"
    }


@app.get("/restart-auto")
async def restart_auto(request: Request):

    def restart_and_redirect():
        time.sleep(2)
        os.execv(sys.executable, [sys.executable] + sys.argv)

    Thread(target=restart_and_redirect, daemon=True).start()

    return RedirectResponse(url="/", status_code=302)


# ==========================================
# PAGE DE CONNEXION
# ==========================================

@app.get("/login")
def login_page(request: Request):

    if request.session.get("user_id"):
        return RedirectResponse(url="/", status_code=302)

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# ==========================================
# AUTHENTIFICATION
# ==========================================

@app.post("/auth/login")
async def login(request: Request, login_data: LoginRequest):

    user = verify_password(
        login_data.email,
        login_data.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect"
        )

    request.session["user_id"] = user["id"]

    return {
        "message": "Connexion réussie"
    }


@app.post("/auth/register")
async def register(request: Request, register_data: RegisterRequest):

    if len(register_data.password) < 6:
        raise HTTPException(
            status_code=400,
            detail="Le mot de passe doit contenir au moins 6 caractères"
        )

    user_id = create_user(
        register_data.email,
        register_data.password,
        register_data.nom,
        register_data.prenom,
        register_data.phone_number
    )

    if not user_id:
        raise HTTPException(
            status_code=400,
            detail="Cet email est déjà utilisé"
        )

    request.session["user_id"] = user_id

    return {
        "message": "Compte créé avec succès"
    }


@app.get("/auth/logout")
async def logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/login",
        status_code=302
    )


# ==========================================
# PAGE D'ACCUEIL
# ==========================================

@app.get("/")
def home(request: Request):

    user = get_current_user(request)

    if not user:
        return RedirectResponse(
            url="/splash",
            status_code=302
        )

    transactions = get_user_transactions(user["id"])

    return templates.TemplateResponse(
        request=request,
        name="accueil.html",
        context={
            "user": user,
            "transactions": transactions
        }
    )


# ==========================================
# GESTION DES TRANSACTIONS
# ==========================================

@app.post("/api/transaction")
async def perform_transaction(
    request: Request,
    tx_data: TransactionRequest
):

    user = get_current_user(request)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Non authentifié"
        )

    amount = tx_data.amount

    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Montant invalide"
        )

    # RECHARGE
    if tx_data.action == "recharge":

        update_user_balance(user["id"], amount)

        create_transaction(
            user["id"],
            "recharge",
            amount
        )

        return {
            "message": "Recharge effectuée avec succès"
        }

    # ACHAT DE CRÉDIT
    elif tx_data.action == "credit":

        if user["solde"] < amount:
            raise HTTPException(
                status_code=400,
                detail="Solde insuffisant"
            )

        update_user_balance(user["id"], -amount)

        create_transaction(
            user["id"],
            "credit",
            amount
        )

        return {
            "message": "Achat de crédit réussi"
        }

    # TRANSFERT
    elif tx_data.action == "transfert":

        if user["solde"] < amount:
            raise HTTPException(
                status_code=400,
                detail="Solde insuffisant"
            )

        if not tx_data.recipient or not tx_data.region:
            raise HTTPException(
                status_code=400,
                detail="Destinataire ou région manquants"
            )

        update_user_balance(user["id"], -amount)

        create_transaction(
            user["id"],
            "transfert",
            amount,
            tx_data.recipient,
            tx_data.region
        )

        return {
            "message": "Transfert effectué avec succès"
        }

    raise HTTPException(
        status_code=400,
        detail="Action inconnue"
    )