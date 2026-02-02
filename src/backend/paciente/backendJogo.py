from firebase_admin import firestore
from src.backend.configuracaoFirebase.fireStore import db
import datetime


def buscarDeckParaJogar(idDeck):
    try:
        doc = db.collection('decks').document(idDeck).get()
        if doc.exists:
            dados = doc.to_dict()
            dados['id'] = doc.id
            return dados
        return None
    except Exception as e:
        print(f"Erro ao buscar deck: {e}")
        return None


def salvarTentativa(idPaciente, idDeck, acertos, totalQuestoes):
    try:
        ref_historico = db.collection('pacientes').document(idPaciente) \
            .collection('meusDecks').document(idDeck) \
            .collection('historico')

        nova_tentativa = {
            "data": firestore.SERVER_TIMESTAMP,
            "acertos": acertos,
            "total": totalQuestoes,
            "percentual": (acertos / totalQuestoes) * 100 if totalQuestoes > 0 else 0
        }

        ref_historico.add(nova_tentativa)
        print("Tentativa salva com sucesso!")
        return True
    except Exception as e:
        print(f"Erro ao salvar tentativa: {e}")
        return False