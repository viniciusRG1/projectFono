import flet as ft
from src.backend.configuracaoFirebase import backendLogin

def TelaLogin(page):
    emailU = ft.TextField(label="email", width=250)
    senhaU = ft.TextField(label="senha", width=250, password=True)
    print("tratamento de erro telaLogin 3")
    def botaoLogin(e):
        email = emailU.value
        senha = senhaU.value
<<<<<<< HEAD
        data = backendLogin.validarLogin(email,senha)
        if data:

            backendLogin.USUARIO_LOGADO={
                "uid": data.get("localId"),
                "token": data.get("idToken"),
                "email": data.get("email")
            }
=======

        if backendLogin.validarLogin(email,senha):
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
            page.go("/menu")
            print("tratamento de erro telaLogin 1")
        else:
            page.overlay.clear()
            def fecharPop(e):
                print("tratamento de erro TelaLogin 3")
                popUp.open = False
                page.overlay.remove(popUp)
<<<<<<< HEAD
                page.go("/")
=======
                page.go("/login")
>>>>>>> e80c19f1b05b110a5ac2ba4235271151778ba45c
                page.update()
            popUp = ft.AlertDialog(title= ft.Text("erro de acesso", color=ft.Colors.RED_900),
                content = ft.Text("login ou senha invalida", size=20, color=ft.Colors.RED_900),
                actions = [ft.TextButton("OK", on_click=fecharPop, style=ft.ButtonStyle(color=ft.Colors.RED_900)),],
                actions_alignment = ft.MainAxisAlignment.END,
                bgcolor = ft.Colors.RED_100,
            )
            page.overlay.append(popUp)
            popUp.open = True
            page.update()
            print("tratamento de erro telaLogin 2")

    print("tratamento de erro telaLogin 4"),

    botaoParaLogin = ft.ElevatedButton(ft.Text("Login"),
                                       width=250,
                                       height=50,
                                       on_click=botaoLogin,
                                    )

    textoLogin = ft.Text(value='Login',
                         size=32,
                         weight='bold',
                         color='black',
                         )

    return[textoLogin,emailU, senhaU, botaoParaLogin]

