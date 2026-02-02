import requests
import os
from dotenv import load_dotenv

pastaAtual = os.path.dirname(os.path.abspath(__file__))

caminhoEnv = os.path.join(pastaAtual, '.env')

load_dotenv(dotenv_path=caminhoEnv)

FIREBASE_API_KEY = os.getenv("API_KEY")

<<<<<<< HEAD
USUARIO_LOGADO = None

=======
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
def validarLogin(login, password):

    if not FIREBASE_API_KEY:
        print("tratamento de erro backend 1")
        return False

    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"

    headers = {"Content-Type": "application/json"}
    payload = {
        "email": login,
        "password": password,
        "returnSecureToken": True,
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
<<<<<<< HEAD
        response.raise_for_status()
        if response.status_code == 200:
            print("tratamento de erro backend 4")
            print(response.json())
            return response.json()
        else:
            print(f"ERRO FIREBASE: {response.json()}")
            print("tratamento de erro backend 2")
            return None

    except Exception as e:
        print("tratamento de erro backend 3")
        return None
=======
        if response.status_code == 200:
            print("tratamento de erro backend 4")
            return True
        else:
            print(f"ERRO FIREBASE: {response.json()}")
            print("tratamento de erro backend 2")
            return False

    except Exception as e:
        print("tratamento de erro backend 3")
        return False
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c

