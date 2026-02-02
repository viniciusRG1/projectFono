import flet as ft
from src.backend.configuracaoFirebase import backendLogin
from src.backend.deck.backendDeck import listarDecks
from src.backend.paciente.backendPaciente import salvarPaciente, vincularListaDeDecks
import time


def telaCriarPaciente(page: ft.Page):
    decksSelecionados = []

    nomeInput = ft.TextField(label="Nome", border_radius=10)
    idadeInput = ft.TextField(label="Idade", width=100, keyboard_type=ft.KeyboardType.NUMBER, border_radius=10)
    responsavelInput = ft.TextField(label="Nome do Responsável", border_radius=10)

    observacaoInput = ft.TextField(
        label="Observações / Histórico",
        multiline=True,
        min_lines=3,
        max_lines=10,
        border_radius=10,
    )

    colunaDecks = ft.Column(spacing=10,
                            scroll=ft.ScrollMode.AUTO)

    def gerenciarSelecao(e, deck):
        if e.control.value:
            if deck not in decksSelecionados:
                decksSelecionados.append(deck)
        else:
            if deck in decksSelecionados:
                decksSelecionados.remove(deck)

    def carregarDecksDisponiveis():
        usuario = backendLogin.USUARIO_LOGADO
        if not usuario or 'uid' not in usuario:
            colunaDecks.controls.append(ft.Text("Erro: Usuário não logado", color="red"))
            return

        uid = usuario['uid']
        listaDecks = listarDecks(uid)

        if not listaDecks:
            colunaDecks.controls.append(ft.Text("Nenhum Deck encontrado. Crie um deck primeiro.", color="grey"))
            return

        for deck in listaDecks:
            titulo = deck.get('titulo', 'Sem Título')

            checkbox = ft.Checkbox(
                label=titulo,
                value=False,
                on_change=lambda e, d=deck: gerenciarSelecao(e, d)
            )
            colunaDecks.controls.append(checkbox)

        page.update()

    def acaoSalvar(e):
        usuario = backendLogin.USUARIO_LOGADO
        if not usuario or 'uid' not in usuario:
            page.snack_bar = ft.SnackBar(ft.Text("Erro de sessão. Faça login novamente."), bgcolor="red")
            page.snack_bar.open = True
            page.update()
            return

        uidProfissional = usuario['uid']

        loading = ft.ProgressRing()
        botaoSalvar.content = loading
        botaoSalvar.disabled = True
        page.update()

        sucesso, idOuErro = salvarPaciente(
            uidProfissional,
            nomeInput.value,
            idadeInput.value,
            responsavelInput.value,
            observacaoInput.value
        )

        if sucesso:
            idPacienteCriado = idOuErro

            if decksSelecionados:
                okVinculo, msgVinculo = vincularListaDeDecks(idPacienteCriado, decksSelecionados)
                if not okVinculo:
                    print(f"Aviso: {msgVinculo}")

            page.snack_bar = ft.SnackBar(ft.Text("Paciente salvo com sucesso!"), bgcolor="green")
            page.snack_bar.open = True
            page.update()

            nomeInput.value = ""
            idadeInput.value = ""
            responsavelInput.value = ""
            observacaoInput.value = ""
            decksSelecionados.clear()

            time.sleep(1)
            page.go("/pacientes")

        else:
            page.snack_bar = ft.SnackBar(ft.Text(f"Erro: {idOuErro}"), bgcolor="red")
            page.snack_bar.open = True

        botaoSalvar.content = ft.Text("Adicionar Paciente")
        botaoSalvar.disabled = False
        page.update()

    botaoSalvar = ft.ElevatedButton(
        content=ft.Text("Adicionar Paciente"),
        icon=ft.Icons.SAVE,
        bgcolor=ft.Colors.BLUE_600,
        color="white",
        height=50,
        width=200,
        on_click=acaoSalvar
    )

    botaoVoltar = ft.IconButton(
        icon=ft.Icons.ARROW_BACK_IOS,
        on_click=lambda e: page.go("/pacientes")
    )

    carregarDecksDisponiveis()

    page.appbar = ft.AppBar(
        title=ft.Text("Novo Paciente"),
        leading=botaoVoltar,
        bgcolor=ft.Colors.ON_SURFACE_VARIANT
    )

    layout = ft.Container(
        padding=20,
        content=ft.Column(
            controls=[
                ft.Text("Dados Pessoais", size=20, weight="bold"),
                nomeInput,
                ft.Row([idadeInput, ft.Container(width=20), responsavelInput], alignment=ft.MainAxisAlignment.START),
                ft.Divider(height=20),
                ft.Text("Informações Clínicas", size=20, weight="bold"),
                observacaoInput,
                ft.Divider(height=20),
                ft.Text("Atribuir Decks (Jogos)", size=20, weight="bold"),
                ft.Container(
                    content=colunaDecks,
                    height=300,
                    bgcolor=ft.Colors.GREY_100,
                    padding=10,
                    border_radius=10,

                ),
                ft.Container(height=20),
                ft.Row([botaoSalvar], alignment=ft.MainAxisAlignment.CENTER)
            ],
            scroll=ft.ScrollMode.AUTO
        )
    )

    return [layout]