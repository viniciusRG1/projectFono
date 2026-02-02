import flet as ft
from src.backend.deck.backendDeck import listarDecks, excluirDeck
from src.backend.configuracaoFirebase import backendLogin


def criarCardVisual(page, deckId, titulo, descricao, listaUI):
    cardContainer = None

    def acaoExcluir(e):
        sucesso = excluirDeck(deckId)

        if sucesso:
            if cardContainer in listaUI.controls:
                listaUI.controls.remove(cardContainer)
                page.update()

            page.snack_bar = ft.SnackBar(ft.Text("Deck excluído com sucesso!"), bgcolor="green")
            page.snack_bar.open = True
            page.update()
        else:
            page.snack_bar = ft.SnackBar(ft.Text("Erro ao excluir o Deck"), bgcolor="red")
            page.snack_bar.open = True
            page.update()

    cardContainer = ft.Container(
        content=ft.Row(
            controls=[
                ft.Icon(ft.Icons.FOLDER_SPECIAL, size=40, color=ft.Colors.BLUE_GREY_400),
                ft.Column(
                    controls=[
                        ft.Text(titulo, weight="bold", size=20),
                        ft.Text(descricao, size=16, color="grey"),
                    ],
                    expand=True,
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE,
                    icon_color="red",
                    tooltip="Excluir Deck",
                    on_click=acaoExcluir,
                )
            ]
        ),
        padding=10,
        border=ft.border.all(0.5, ft.Colors.OUTLINE_VARIANT),
        border_radius=10,
        bgcolor=ft.Colors.WHITE,
        margin=ft.margin.only(bottom=5)
    )
    return cardContainer


def carregarInterfaceDecks(page, listaUI):
    uid = None

    try:
        if page.session.get("uid"):
            uid = page.session.get("uid")
    except:
        pass

    if not uid:
        try:
            if backendLogin.USUARIO_LOGADO and 'uid' in backendLogin.USUARIO_LOGADO:
                uid = backendLogin.USUARIO_LOGADO['uid']
        except:
            pass

    if not uid:
        listaUI.controls.clear()
        mensagemErro = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text("Erro: Usuário não identificado. Faça login novamente.",
                            size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.RED_800)
                ]
            ),
            padding=20,
            margin=ft.margin.only(top=10)
        )
        listaUI.controls.append(mensagemErro)
        page.update()
        return

    listaUI.controls.clear()
    loading = ft.ProgressRing()
    listaUI.controls.append(loading)
    page.update()

    dadosDecks = listarDecks(uid)

    listaUI.controls.remove(loading)

    if not dadosDecks:
        listaUI.controls.append(ft.ListTile(title=ft.Text("Nenhum deck encontrado! Crie um novo.")))
    else:
        for deck in dadosDecks:
            card = criarCardVisual(
                page,
                deck.get('id'),
                deck.get('titulo', 'Sem Título'),
                deck.get('descricao', ''),
                listaUI
            )
            listaUI.controls.append(card)

    page.update()


def telaDeck(page: ft.Page):
    listaDeckUI = ft.ListView(expand=True, spacing=20, padding=10)

    carregarInterfaceDecks(page, listaDeckUI)

    botaoVoltar = ft.IconButton(icon=ft.Icons.ARROW_BACK_IOS, on_click=lambda e: page.go("/menu"))

    botaoAdicionar = ft.FloatingActionButton(
        icon=ft.Icons.ADD,
        on_click=lambda e: page.go("/criarDeck"),
        bgcolor=ft.Colors.BLUE_600
    )

    page.appbar = ft.AppBar(
        title=ft.Text("Meus Decks"),
        leading=botaoVoltar,
        bgcolor=ft.Colors.ON_SURFACE_VARIANT
    )

    return [
        ft.Column(controls=[listaDeckUI], expand=True),
        botaoAdicionar
    ]