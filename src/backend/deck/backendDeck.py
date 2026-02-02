import firebase_admin
from firebase_admin import firestore, storage
import os
import uuid
import time
from src.backend.configuracaoFirebase.fireStore import db

MeusDecks = []
Bucket = None

try:
    if firebase_admin._apps:
        Bucket = storage.bucket()
    else:
        print("Aviso: Firebase não parece estar inicializado corretamente.")
except Exception as E:
    print(f"Erro ao conectar no Storage: {E}")


def fazerUploadMidia(CaminhoLocal):
    global Bucket
    if not Bucket or not CaminhoLocal:
        return None

    if not isinstance(CaminhoLocal, str) or not CaminhoLocal.strip():
        return None

    if not os.path.exists(CaminhoLocal):
        print(f"Arquivo não encontrado no PC: {CaminhoLocal}")
        return None

    try:
        Extensao = os.path.splitext(CaminhoLocal)[1]
        NomeNuvem = f"midias_decks/{int(time.time())}_{uuid.uuid4()}{Extensao}"

        Blob = Bucket.blob(NomeNuvem)
        Blob.upload_from_filename(CaminhoLocal)
        Blob.make_public()

        print(f"Upload OK: {NomeNuvem}")
        return Blob.public_url

    except Exception as E:
        print(f"Erro no upload da mídia {CaminhoLocal}: {E}")
        return None


def salvarODeck(UidProfissional, Titulo, Descricao, NumberLevels, ConteudoNivel):
    if not Titulo:
        return False, "O título do Deck é obrigatório."
    if not ConteudoNivel:
        return False, "O Deck precisa ter conteúdo."

    print("--- INICIANDO SALVAMENTO DO DECK ---")

    try:
        NovoDeck = {
            "profissionalUid": UidProfissional,
            "titulo": Titulo,
            "descricao": Descricao,
            "numeroNiveis": int(NumberLevels),
            "dataCriacao": firestore.SERVER_TIMESTAMP,
            "conteudo": {}
        }

        ConteudoFinal = {}

        for Nivel, ListaJogos in ConteudoNivel.items():
            ConteudoFinal[str(Nivel)] = []
            print(f"Processando Nível {Nivel}...")

            for index, Jogo in enumerate(ListaJogos):
                Tipo = Jogo.get('tipoDeJogo', '').lower()
                CaminhosLocais = Jogo.get('midias')

                if 'audio' in Tipo or 'imagem' in Tipo:
                    TemMidiaValida = False
                    if CaminhosLocais and isinstance(CaminhosLocais, list):
                        for c in CaminhosLocais:
                            if c and isinstance(c, str) and c.strip():
                                TemMidiaValida = True
                                break

                    if not TemMidiaValida:
                        msg = f"Erro no Nível {Nivel}, Jogo {index + 1}: O tipo '{Jogo.get('tipoDeJogo')}' exige o envio de uma imagem ou áudio."
                        return False, msg

                JogoProcessado = {
                    "tipoDeJogo": Jogo.get('tipoDeJogo', ''),
                    "instrucao": Jogo.get('instrucao', ''),
                    "repostaCerta": Jogo.get('repostaCerta', []),
                    "respostaErrada": Jogo.get('respostaErrada', []),
                    "midias": []
                }

                if CaminhosLocais and isinstance(CaminhosLocais, list):
                    for Caminho in CaminhosLocais:
                        if Caminho and isinstance(Caminho, str) and Caminho.strip() != "":
                            print(f" -> Subindo: {Caminho}")
                            Url = fazerUploadMidia(Caminho)
                            if Url:
                                JogoProcessado["midias"].append(Url)
                            else:
                                print("    [!] Falha ao subir arquivo. Ignorando.")

                ConteudoFinal[str(Nivel)].append(JogoProcessado)

        NovoDeck["conteudo"] = ConteudoFinal

        _, DocRef = db.collection('decks').add(NovoDeck)

        print(f"Sucesso! Deck ID: {DocRef.id}")
        return True, f"Deck salvo com sucesso! (ID: {DocRef.id})"

    except Exception as E:
        Erro = str(E)
        print(f"Erro Crítico ao Salvar: {Erro}")
        return False, f"Erro no servidor: {Erro}"


def excluirDeck(DeckId):
    try:
        DocRef = db.collection('decks').document(DeckId)
        DocRef.delete()
        return True
    except Exception as E:
        print(E)
        return False


def listarDecks(UidProfissional):
    global MeusDecks
    MeusDecks = []
    ListaDecks = []
    try:
        Docs = db.collection('decks').where("profissionalUid", "==", UidProfissional).stream()
        for Doc in Docs:
            Dado = Doc.to_dict()
            Dado['id'] = Doc.id
            MeusDecks.append(Dado)
            ListaDecks.append(Dado)
        return ListaDecks
    except Exception as E:
        print(E)
        return []