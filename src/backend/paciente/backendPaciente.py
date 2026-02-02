from firebase_admin import firestore
from src.backend.configuracaoFirebase.fireStore import db
from datetime import datetime


def salvarPaciente(uidProfissional, nome, idade, responsavel, observacao):
    if not nome:
        return False, "Nome obrigatório"

    try:
        novoPaciente = {
            "profissionalUid": uidProfissional,
            "nome": nome,
            "idade": idade,
            "responsavel": responsavel,
            "observacao": observacao,
            "dataCriacao": firestore.SERVER_TIMESTAMP,
            "fotoPerfil": None
        }

        _, docRef = db.collection('pacientes').add(novoPaciente)

        return True, docRef.id

    except Exception as e:
        print(f"Erro Backend Paciente: {e}")
        return False, str(e)


def vincularListaDeDecks(idPaciente, listaDecksSelecionados):
    try:
        batch = db.batch()

        count = 0
        for deck in listaDecksSelecionados:
            deckId = deck.get('id')
            if not deckId:
                continue

            docRef = db.collection('pacientes').document(idPaciente) \
                .collection('meusDecks').document(deckId)

            dadosVinculo = {
                "tituloDeck": deck.get('titulo', 'Sem Título'),
                "idDeckOriginal": deckId,
                "dataAtribuicao": firestore.SERVER_TIMESTAMP,
                "status": "A Fazer",
                "pontuacaoMaxima": 0
            }

            batch.set(docRef, dadosVinculo, merge=True)
            count += 1

        batch.commit()
        return True, f"{count} decks vinculados"

    except Exception as e:
        print(f"Erro ao vincular decks: {e}")
        return False, str(e)


def listarDecksDoPaciente(idPaciente):
    lista = []
    try:
        docs = db.collection('pacientes').document(idPaciente) \
            .collection('meusDecks').stream()

        for doc in docs:
            dado = doc.to_dict()
            dado['id'] = doc.id
            lista.append(dado)
        return lista
    except Exception as e:
        print(f"Erro ao listar decks do paciente: {e}")
        return []


def pegarDadosPaciente(idPaciente):
    try:
        doc = db.collection('pacientes').document(idPaciente).get()
        if doc.exists:
            return doc.to_dict()
        return None
    except Exception as e:
        print(e)
        return None


def pegarHistoricoDeck(idPaciente, idDeck):
    try:
        docs = db.collection('pacientes').document(idPaciente) \
            .collection('meusDecks').document(idDeck) \
            .collection('historico').order_by('data').stream()

        eixoDatas = []
        eixoPontos = []

        for doc in docs:
            dado = doc.to_dict()
            timestamp = dado.get('data')

            if timestamp:
                diaMes = timestamp.strftime('%d/%m %H:%M')
            else:
                diaMes = "?"

            acertos = dado.get('acertos', 0)

            eixoDatas.append(diaMes)
            eixoPontos.append(acertos)

        return eixoDatas, eixoPontos
    except Exception as e:
        print(f"Erro ao pegar histórico: {e}")
        return [], []