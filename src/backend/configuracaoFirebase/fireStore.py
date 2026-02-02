import firebase_admin
from firebase_admin import credentials, firestore, storage
import os
from dotenv import load_dotenv
<<<<<<< HEAD
from datetime import datetime

pastaAtual = os.path.dirname(os.path.abspath(__file__))
caminhoCredencial = os.path.join(pastaAtual, 'serviceAccountKey.json')

caminhoEnv = os.path.join(pastaAtual, '.env')
load_dotenv(dotenv_path=caminhoEnv)
=======

caminhoAtual = os.path.dirname(os.path.abspath(__file__))
caminhoCredencial = os.path.join(caminhoAtual, 'serviceAccountKey.json')

pastaAtual = os.path.dirname(os.path.abspath(__file__))

caminhoEnv = os.path.join(pastaAtual, '.env')

load_dotenv(dotenv_path=caminhoEnv)

>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
projectId = os.getenv('PROJECT_ID')

if not firebase_admin._apps:
    cred = credentials.Certificate(caminhoCredencial)
    firebase_admin.initialize_app(cred, {
<<<<<<< HEAD
        'storageBucket': 'fonoproject-c4007.firebasestorage.app'
=======
        'storageBucket': f'{projectId}.appspot.com'
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
    })

db = firestore.client()
bucket = storage.bucket()

def salvarDadosUsuario(idU, dados):
    try:
<<<<<<< HEAD
        docRef = db.collection('usuarios').document(idU)
        docRef.set(dados, merge=True)
        return True
    except Exception as e:
        print(f'Erro FireStore 1: {e}')
=======
        docRef  = db.collection('usuarios').document(idU)
        docRef.set(dados, merge=True)
        return True
    except Exception as e:
        print(f'tratamento de erro fireStore 1: {e}')
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
        return False

def buscarDadosUsuario(idU):
    try:
        docRef = db.collection('usuarios').document(idU)
        doc = docRef.get()
        if doc.exists:
            return doc.to_dict()
        else:
            return None
    except Exception as e:
<<<<<<< HEAD
        print(f'Erro FireStore 2: {e}')
=======
        print(f'tratamento de erro fireStore 2: {e}')
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
        return None