import flet as ft

def TelaMenu(page: ft.Page):

    print("tratamento de erro telaMenu 1")
    container = ft.Container(height=20)
    botaoAreaCliente = ft.ElevatedButton("meus pacientes", width=300, on_click=lambda e: e.page.go("/pacientes"), icon=ft.Icons.PEOPLE)
    botaoDecks = ft.ElevatedButton("meus decks", width=300, on_click=lambda e: e.page.go("/decks"), icon=ft.Icons.BOOK)
    sair = ft.ElevatedButton("sair", width=300, on_click=lambda e: e.page.go("/"))

    page.appbar = ft.AppBar(title=ft.Text("Tela Principal"))

    return[container ,botaoAreaCliente, botaoDecks, container, sair]


