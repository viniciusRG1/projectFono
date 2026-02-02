from firebase_admin import storage
import os
import time

NOME_DO_BUCKET = "fonoproject-c4007.firebasestorage.app"

def uploadImagemResposta(caminhoArquivo):
    if not caminhoArquivo:
        return None
    try:
        bucket = storage.bucket(NOME_DO_BUCKET)
        extensao = os.path.splitext(caminhoArquivo)[1]
        nomeNaNuvem = f"imagemDeck/{int(time.time())}{extensao}"
        blob = bucket.blob(nomeNaNuvem)
        blob.upload_from_filename(caminhoArquivo)
        blob.make_public()
        print("Uploaded imagem")
        return blob.public_url
    except Exception as e:
        print(e)
        return None