import firebase_admin
from firebase_admin import credentials, firestore, storage
import os
from dotenv import load_dotenv

caminhoAtual = os.path.dirname(os.path.abspath(__file__))
caminhoCredencial = os.path.join(caminhoAtual, 'serviceAccountKey.json')

pastaAtual = os.path.dirname(os.path.abspath(__file__))

caminhoEnv = os.path.join(pastaAtual, '.env')

load_dotenv(dotenv_path=caminhoEnv)

projectId = os.getenv('PROJECT_ID')

if not firebase_admin._apps:
    cred = credentials.Certificate(caminhoCredencial)
    firebase_admin.initialize_app(cred, {
        'storageBucket': f'{projectId}.appspot.com'
    })

db = firestore.client()
bucket = storage.bucket()

def salvarDadosUsuario(idU, dados):
    try:
        docRef  = db.collection('usuarios').document(idU)
        docRef.set(dados, merge=True)
        return True
    except Exception as e:
        print(f'tratamento de erro fireStore 1: {e}')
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
        print(f'tratamento de erro fireStore 2: {e}')
        return None