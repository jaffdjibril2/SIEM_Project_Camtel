\# SIEM CAMTEL



Outil de supervision de sécurité pour serveurs Windows — projet de stage académique CAMTEL.



\## Description



Ce SIEM collecte les événements de sécurité Windows (connexions, échecs de connexion, créations de comptes, changements de privilèges, etc.), les centralise dans une base de données, les affiche dans un tableau de bord web avec filtres, et génère des alertes automatiques sur les événements critiques.



\## Architecture



\- \*\*agent/agent.ps1\*\* : script PowerShell exécuté sur la machine Windows surveillée. Lit le journal d'événements Windows Security via `Get-WinEvent`, filtre les IDs d'événements prioritaires, extrait le nom d'utilisateur et l'IP source, et envoie chaque événement au collecteur via une requête HTTP POST en JSON. Le script mémorise la date du dernier événement traité dans `last\_position.txt` pour ne jamais perdre ni dupliquer un événement, même après un redémarrage.



\- \*\*main.py\*\* : point d'entrée de l'API FastAPI (le collecteur). Reçoit les événements envoyés par l'agent, les enregistre en base de données, applique les règles d'alerte, et sert les pages du tableau de bord et des alertes.



\- \*\*database/\*\* : configuration de la connexion à la base de données SQLite via SQLAlchemy.



\- \*\*models/\*\* : modèles de données SQLAlchemy (`Event` pour les événements, `Alert` pour les alertes générées).



\- \*\*schemas/\*\* : schémas Pydantic définissant la structure des données échangées avec l'API (validation des événements reçus).



\- \*\*templates/dashboard.html\*\* : tableau de bord web affichant la liste des événements avec filtres par serveur, utilisateur, et ID d'événement. Rafraîchissement automatique.



\- \*\*templates/alerts.html\*\* : page listant les alertes déclenchées, avec possibilité de les acquitter (acknowledge).



\- \*\*auth.py\*\* : module d'authentification HTTP Basic protégeant l'accès au dashboard et aux alertes.



\## Flux de données





Machine Windows (journal Security)

│

▼

agent.ps1 (PowerShell)

│  HTTP POST /events (JSON)

▼

main.py (FastAPI)

│

├──► Base SQLite (stockage événements + alertes)

│

└──► /dashboard et /alerts (affichage web, authentifié)





\## Installation



Prérequis : Python 3.11+ installé, PowerShell (déjà présent sur Windows).



```powershell

python -m venv venv

venv\\Scripts\\activate

pip install -r requirements.txt





###### **lancer le collecteur** 

python -m uvicorn main:app --reload

Le serveur démarre sur http://127.0.0.1:8000



###### 

###### **Lancer l'agent**

⚠️ L'agent doit être lancé dans un terminal PowerShell en tant qu'Administrateur, car le journal d'événements Security est protégé.



cd agent

.\\agent.ps1





**Accès aux interfaces**

Page d'accueil (statut) : http://127.0.0.1:8000/



Tableau de bord : http://127.0.0.1:8000/dashboard



Alertes : http://127.0.0.1:8000/alerts



Identifiants d'accès (authentification basique) :

Utilisateur : admin

Mot de passe : camtel2026



**Événements de sécurité surveillés**



|ID|Signification|
|-|-|
|4624<br />|Connexion de compte réussie|
|4625|<br />Tentative de connexion échouée|
|4634 / 4647|<br />Déconnexion|
|4672|<br />Privilèges spéciaux attribués|
|4688|<br />Nouveau processus créé|
|4720|<br />Compte utilisateur créé|
|4722 / 4725 / 4726|<br />Compte activé / désactivé / supprimé|
|4732 / 4728|<br />Ajout à un groupe de sécurité|
|4740|<br />Compte verrouillé|
|4776|Validation des identifiants NTLM|
|4778 / 4779|<br />Session RDP reconnectée / déconnectée|
|4719|Politique d'audit modifiée|
|1102|<br />Journal d'audit effacé|





Règles d'alerte automatiques



|Événement|Message|Sévérité|
|-|-|-|
|1102|<br />Journal d'audit effacé|Critique|
|4720|<br />Nouveau compte créé|Élevée|
|4732|<br />Ajout au groupe Administrateurs|Élevée|
|4625|<br />Échec de connexion|moyennes|
|4672|<br />Privilèges administrateur attribués|Élevée|





**Équipe**

Projet réalisé en binôme dans le cadre du stage académique CAMTEL — Division de la Sécurité.



**Limites connues**

Authentification basique en clair (HTTP), à renforcer en HTTPS pour un déploiement réel.

Testé actuellement sur une seule machine Windows ; l'architecture supporte plusieurs agents envoyant vers le même collecteur.

Données de test uniquement, aucune donnée de production utilisée.



