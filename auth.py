from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import secrets

security = HTTPBasic()

UTILISATEUR_VALIDE = "admin"
MOT_DE_PASSE_VALIDE = "camtel2026"


def verifier_identifiants(credentials: HTTPBasicCredentials = Depends(security)):
    utilisateur_ok = secrets.compare_digest(credentials.username, UTILISATEUR_VALIDE)
    mdp_ok = secrets.compare_digest(credentials.password, MOT_DE_PASSE_VALIDE)

    if not (utilisateur_ok and mdp_ok):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants incorrects",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username