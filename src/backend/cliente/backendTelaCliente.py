import flet as ft
<<<<<<< HEAD
from google.cloud.firestore import FieldFilter
from src.backend.configuracaoFirebase.fireStore import db
from src.backend.configuracaoFirebase import backendLogin

dadosPacienteGeral = []


def excluirPaciente(idPaciente):
    try:
        db.collection('pacientes').document(idPaciente).delete()
        db.collection('paciente').document(idPaciente).delete()
        global dadosPacienteGeral
        dadosPacienteGeral = [p for p in dadosPacienteGeral if p['id'] != idPaciente]
        return True
    except Exception as e:
        print(f"Erro ao excluir: {e}")
        return False


def criarCardPaciente(page, idPaciente, nome, sobrenome, srcFoto, listaUI):
    if srcFoto:
        avatar = ft.CircleAvatar(radius=25, foreground_image_src=srcFoto)
    else:
        nomeStr = str(nome) if nome else "?"
        iniciais = nomeStr[0:2].upper()
        avatar = ft.CircleAvatar(radius=25, content=ft.Text(iniciais))

    def irParaSessao(e):
        rota = f"/detalhesPaciente?id={idPaciente}"
        page.go(rota)

    botaoDetalhes = ft.TextButton(
        "Iniciar Seção",
        icon=ft.Icons.PLAY_ARROW,
        data=idPaciente,
        on_click=irParaSessao
    )

    def acaoExcluir(e):
        sucesso = excluirPaciente(idPaciente)
        if sucesso:
            if containerPrincipal in listaUI.controls:
                listaUI.controls.remove(containerPrincipal)
                page.update()
            page.snack_bar = ft.SnackBar(ft.Text("Paciente excluído!"), bgcolor="green")
        else:
            page.snack_bar = ft.SnackBar(ft.Text("Erro ao excluir."), bgcolor="red")

        page.snack_bar.open = True
        page.update()
=======
import requests
import traceback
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

def criarCardPaciente(page, id, nome, sobreNome, srcFoto, listaPacientes):
    print("tratamento de erro backend Tela Cliente 0")
    avatar = ft.CircleAvatar(
        content=ft.Icon(ft.Icons.PERSON_OUTLINE),
        radius=25,
        foreground_image_src=srcFoto,
    )

    botaoDetalhes = ft.TextButton(
        "Ver Detalhes",
        icon=ft.Icons.VISIBILITY,
        data=id,
        on_click=lambda e: page.go(f"/paciente/{e.control.data}")
    )
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c

    botaoExcluir = ft.IconButton(
        icon=ft.Icons.DELETE_FOREVER,
        icon_color=ft.Colors.RED_900,
        tooltip="Excluir",
<<<<<<< HEAD
        on_click=acaoExcluir
    )

    nomeExibir = nome if nome else "Sem Nome"
    sobrenomeExibir = sobrenome if sobrenome else ""
    nomeCompleto = f"{nomeExibir} {sobrenomeExibir}".strip()

    linhaCard = ft.Row(
        controls=[
            avatar,
            ft.Text(nomeCompleto, size=18, weight=ft.FontWeight.BOLD, expand=True),
=======
        on_click=lambda e: page.run_thread(excluirPaciente, page, e.control.data, listaPacientes)
    )

    pacienteCard = ft.Row(
        controls=[
            avatar,
            ft.Text(
                f"{nome} {sobreNome}".strip(),
                size=20,
                weight=ft.FontWeight.BOLD,
                expand=True
            ),
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
            botaoDetalhes,
            botaoExcluir
        ],
        alignment=ft.MainAxisAlignment.START,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

<<<<<<< HEAD
    containerPrincipal = ft.Container(
        content=linhaCard,
        padding=10,
        border=ft.border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=10,
        margin=ft.margin.only(bottom=5),
        bgcolor=ft.Colors.WHITE
    )

    return containerPrincipal


def listarPacientes(uidProfissional):
    global dadosPacienteGeral
    dadosPacienteGeral = []
    listaRetorno = []
    ids_processados = set()

    try:
        docs_novos = db.collection('pacientes') \
            .where(filter=FieldFilter("profissionalUid", "==", uidProfissional)) \
            .stream()

        for doc in docs_novos:
            dado = doc.to_dict()
            paciente = {
                'id': doc.id,
                'nome': dado.get('nome', dado.get('name', 'Sem Nome')),
                'sobrenome': dado.get('sobrenome', dado.get('sobreNome', '')),
                'srcFoto': dado.get('fotoPerfil', None)
            }
            if doc.id not in ids_processados:
                dadosPacienteGeral.append(paciente)
                listaRetorno.append(paciente)
                ids_processados.add(doc.id)

        docs_antigos = db.collection('paciente') \
            .where(filter=FieldFilter("profissionalUid", "==", uidProfissional)) \
            .stream()

        for doc in docs_antigos:
            dado = doc.to_dict()
            paciente = {
                'id': doc.id,
                'nome': dado.get('nome', dado.get('name', 'Sem Nome')),
                'sobrenome': dado.get('sobrenome', dado.get('sobreNome', '')),
                'srcFoto': dado.get('fotoPerfil', None)
            }
            if doc.id not in ids_processados:
                dadosPacienteGeral.append(paciente)
                listaRetorno.append(paciente)
                ids_processados.add(doc.id)

        return listaRetorno

    except Exception as e:
        print(f"Erro ao listar pacientes: {e}")
        return []


def carregarListaNaTela(page, listaUI):
    listaUI.controls.clear()

    usuario = backendLogin.USUARIO_LOGADO
    if not usuario or 'uid' not in usuario:
        listaUI.controls.append(ft.Text("Erro: Usuário não logado.", color="red"))
        page.update()
        return

    uid = usuario['uid']

    loading = ft.ProgressRing()
    listaUI.controls.append(loading)
    page.update()

    pacientes = listarPacientes(uid)

    listaUI.controls.remove(loading)

    if not pacientes:
        listaUI.controls.append(ft.ListTile(title=ft.Text("Nenhum paciente encontrado.")))
    else:
        for p in pacientes:
            card = criarCardPaciente(
                page,
                p['id'],
                p['nome'],
                p['sobrenome'],
                p['srcFoto'],
                listaUI
            )
            listaUI.controls.append(card)

    page.update()


def filtrarPaciente(e, page, listaUI):
    textoBusca = e.control.value.lower()
    listaUI.controls.clear()
=======
    return ft.Container(
        content=pacienteCard,
        padding=10,
        border=ft.border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=10,
        margin=ft.margin.only(bottom=5)
    )



def filtrarPaciente(e, page, lista):
    textoBusca = e.control.value.lower()
    lista.controls.clear()
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c

    encontrados = 0

    for paciente in dadosPacienteGeral:
<<<<<<< HEAD
        n = str(paciente['nome']).lower()
        s = str(paciente['sobrenome']).lower()
        nomeCompleto = f"{n} {s}".strip()

        if textoBusca in nomeCompleto:
            encontrados += 1
            card = criarCardPaciente(
                page,
                paciente['id'],
                paciente['nome'],
                paciente['sobrenome'],
                paciente['srcFoto'],
                listaUI
            )
            listaUI.controls.append(card)

    if encontrados == 0:
        listaUI.controls.append(ft.ListTile(title=ft.Text("Nenhum paciente encontrado.")))

    page.update()
=======
        print("tratamento de erro backend Tela Cliente 2")
        nomeCompleto = f"{paciente['nome']} {paciente['sobreNome'].lower()}"
        if textoBusca == nomeCompleto:
            print("tratamento de erro backend Tela Cliente 3")
            encontrados += 1
            card = criarCardPaciente(page, paciente['id'], paciente['nome'], paciente['sobrenome'], paciente['srcFoto'], lista)
            lista.controls.append(card)

    if encontrados == 0:
        print("tratamento de erro backend Tela Cliente 4")
        lista.controls.append(ft.ListTile(title=ft.Text("Não foi encontrado esse paciente")))
    page.update()

def excluirPaciente(page, pacienteId, listaPacientes):
    try:
        uidProfissional = page.session["uid"]
        token = page.session["idToken"]
    except:
        uidProfissional = None
        token = None


    if not uidProfissional or not token:
        print("tratamento de erro backend Tela Cliente 1")
        return
    try:
        url = f"https://firestore.googleapis.com/v1/projects/{projectId}/databases/(default)/documents/paciente/{pacienteId}"
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.delete(url, headers=headers)
        response.raise_for_status()
        print("paciente excluido")
        for control in listaPacientes.control[:]:
            print("tratamento de erro backend Tela Cliente 5")
            if isinstance(control, ft.Container) and isinstance(control.content, ft.Row):
                coluna = control.content
                print("tratamento de erro backend Tela Cliente 6")
                for item in coluna.controls:
                    print("tratamento de erro backend Tela Cliente 7")
                    if isinstance(item, ft.IconButton) and item.icon == ft.Icons.DELETE_FOREVER:
                        print("tratamento de erro backend Tela Cliente 8")
                        if item.data == pacienteId:
                            print("tratamento de erro backend Tela Cliente 9")
                            listaPacientes.controls.remove(control)
                            break
                else:
                    continue
                break
            global dadosPacienteGeral
            dadosPacienteGeral = [paciente for paciente in dadosPacienteGeral if paciente['id'] != pacienteId]
    except Exception:
        print("tratamento de erro backend Tela Cliente 10")
        traceback.print_exc()
    finally:
        page.update()

def carregarPaciente(page, listaPaciente):
    global dadosPacienteGeral
    dadosPacienteGeral = []

    try:
        uidProfissional = page.session["uid"]
        token = page.session["idToken"]
    except:
        uidProfissional = None
        token = None

    listaPaciente.controls.clear()
    listaPaciente.controls.append(ft.ProgressRing())
    page.update()
    print("tratamento de erro backend Tela Cliente 11")
    if not uidProfissional or not token:
        print("tratamento de erro backend Tela Cliente 12")
        listaPaciente.controls.clear()
        listaPaciente.controls.append(ft.ListTile(title=ft.Text("Nenhum Paciente foi encontrado")))
        page.update()
        return
    try:
        print("tratamento de erro backend Tela Cliente 13")
        url = f"https://firestore.googleapis.com/v1/projects/{projectId}/databases/(default)/documents:runQuery"
        headers = {"Authorization": f"Bearer {token}", "Content-type": "application/json"}
        queryBody = {"structuredQuery": {
            "from":[{"collectionId":"paciente"}],
            "where":{
                "fieldFilter":{
                    "field":{
                        "fieldPath":"profissionalUid"
                    },
                    "op":"EQUAL",
                    "value":{"stringValue":uidProfissional}
                }
            }
        }}
        response = requests.post(url, headers=headers, json=queryBody)
        response.raise_for_status()
        data = response.json()
        print("tratamento de erro backend Tela Cliente 14")
        listaPaciente.controls.clear()
        documentosEncontrados = 0
        for item in data:
            doc = item.get("document")
            if doc:
                print("tratamento de erro backend Tela Cliente 15")
                documentosEncontrados += 1
                pacienteDocPath = doc.get("name", "")
                pacienteId = pacienteDocPath.split("/")[-1] if pacienteDocPath else None
                fields = doc.get("fields", {})
                nome = fields.get("name", {}).get("stringValue", "N/A")
                sobreNome = fields.get("sobrenome", {}).get("stringValue", "")
                srcFoto = fields.get("fotoPerfil", {}).get("stringValue", None)
                dadosPacienteGeral.append({'id': pacienteId, 'nome': nome, 'sobrenome': sobreNome, 'foto': srcFoto})
                card= criarCardPaciente(page, pacienteId, nome, sobreNome, srcFoto, listaPaciente)
                listaPaciente.controls.append(card)
        if documentosEncontrados == 0:
            print("tratamento de erro backend Tela Cliente 16")
            listaPaciente.controls.append(ft.ListTile(title=ft.Text("Nenhum Cliente Cadastrado")))
    except Exception:
        print("tratamento de erro backend Tela Cliente 17")
        traceback.print_exc()
    finally:
        print("tratamento de erro backend Tela Cliente 16")
        page.update()

>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
