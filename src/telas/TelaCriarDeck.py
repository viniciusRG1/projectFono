import flet as ft
import tkinter as tk
from tkinter import filedialog
import os
from src.backend.deck.backendDeck import salvarODeck
from src.backend.configuracaoFirebase import backendLogin
from src.backend.utils.uploadImage import uploadImagemResposta


def telaCriarDeck(page: ft.Page):
    conteudoPorNivel = {}
    arquivosJogoAtual = []
    respostasCertasTemp = []
    respostasErradasTemp = []
    nivelSendoEditado = 0

    nomeDeck = ft.TextField(label="Título do Deck")
    espaco = ft.Container(height=20)

    descricao = ft.TextField(
        label="Descrição (max 200)",
        multiline=True,
        max_length=200,
        height=100
    )

    numberLevels = ft.TextField(
        label="Número de níveis neste deck",
        value="1",
        keyboard_type=ft.KeyboardType.NUMBER,
        width=200,
        text_align=ft.TextAlign.CENTER,
    )

    colunaNivel = ft.Column(spacing=20)
    listaArquivosVisuais = ft.Column(spacing=5)

    def removerMidia(caminho, botaoClickado):
        if caminho in arquivosJogoAtual:
            arquivosJogoAtual.remove(caminho)
        listaArquivosVisuais.controls.remove(botaoClickado.parent.parent)
        page.update()

    def abrirJanelaArquivos(e):
        try:
            root = tk.Tk()
            root.withdraw()
            root.wm_attributes('-topmost', 1)

            caminhos = filedialog.askopenfilenames(
                title="Selecione as mídias do jogo",
                filetypes=[("Imagens e Áudio", "*.png;*.jpg;*.jpeg;*.mp3;*.wav;*.ogg")]
            )
            root.destroy()

            if caminhos:
                for caminho in caminhos:
                    caminho_normalizado = os.path.normpath(caminho)
                    arquivosJogoAtual.append(caminho_normalizado)
                    nome_arquivo = os.path.basename(caminho_normalizado)

                    listaArquivosVisuais.controls.append(
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.ATTACH_FILE),
                                ft.Text(nome_arquivo, size=12, weight="bold", expand=True),
                                ft.IconButton(
                                    ft.Icons.DELETE_OUTLINE,
                                    icon_color="red",
                                    tooltip="Remover",
                                    on_click=lambda e, c=caminho_normalizado: removerMidia(c, e.control)
                                )
                            ]),
                            bgcolor=ft.Colors.BLUE_50, padding=5, border_radius=5
                        )
                    )
                page.update()
        except Exception as ex:
            print(f"Erro ao abrir arquivos: {ex}")

    def adicionarImagemResposta(campoTexto):
        try:
            root = tk.Tk()
            root.withdraw()
            root.wm_attributes('-topmost', 1)

            caminho = filedialog.askopenfilename(
                title="Selecione uma Imagem para a Resposta",
                filetypes=[("Imagens", "*.png;*.jpg;*.jpeg")]
            )
            root.destroy()

            if caminho:
                page.snack_bar = ft.SnackBar(ft.Text("Enviando imagem para nuvem... Aguarde."), bgcolor="blue")
                page.snack_bar.open = True
                page.update()

                linkPublico = uploadImagemResposta(caminho)

                if linkPublico:
                    campoTexto.value = linkPublico
                    page.snack_bar = ft.SnackBar(ft.Text("Imagem carregada! Clique no + para adicionar."),
                                                 bgcolor="green")
                else:
                    page.snack_bar = ft.SnackBar(ft.Text("Erro ao fazer upload da imagem."), bgcolor="red")

                page.snack_bar.open = True
                page.update()

        except Exception as ex:
            print(f"Erro no upload de resposta: {ex}")

    inputRespCerta = ft.TextField(label="Respostas Corretas", expand=True, height=40)
    listaVisivelCertas = ft.Column(spacing=5)

    inputRespErrada = ft.TextField(label="Respostas Erradas", expand=True, height=40)
    listaVisivelErradas = ft.Column(spacing=5)

    def removeCerta(val, botao):
        if val in respostasCertasTemp: respostasCertasTemp.remove(val)
        listaVisivelCertas.controls.remove(botao.parent.parent.parent)
        page.update()

    def addCerta(e):
        if inputRespCerta.value:
            val = inputRespCerta.value
            respostasCertasTemp.append(val)

            eh_link = str(val).startswith("http")
            icone = ft.Icons.IMAGE if eh_link else ft.Icons.CHECK
            texto_display = "Imagem (Link)" if eh_link else val

            listaVisivelCertas.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(icone, color="green", size=16),
                        ft.Text(f"{len(respostasCertasTemp)}. {texto_display}", expand=True),
                        ft.IconButton(
                            ft.Icons.CLOSE,
                            icon_size=20,
                            icon_color="red",
                            on_click=lambda e, v=val: removeCerta(v, e.control)
                        )
                    ]), bgcolor=ft.Colors.GREEN_50, padding=5, border_radius=5
                )
            )
            inputRespCerta.value = ""
            page.update()

    def removeErrada(val, botao):
        if val in respostasErradasTemp: respostasErradasTemp.remove(val)
        listaVisivelErradas.controls.remove(botao.parent.parent.parent)
        page.update()

    def addErrada(e):
        if inputRespErrada.value:
            val = inputRespErrada.value
            respostasErradasTemp.append(val)

            eh_link = str(val).startswith("http")
            icone = ft.Icons.IMAGE if eh_link else ft.Icons.CLOSE
            texto_display = "Imagem (Link)" if eh_link else val

            listaVisivelErradas.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(icone, color="red", size=16),
                        ft.Text(f"{texto_display}", expand=True),
                        ft.IconButton(
                            ft.Icons.CLOSE,
                            icon_size=20,
                            icon_color="red",
                            on_click=lambda e, v=val: removeErrada(v, e.control)
                        )
                    ]), bgcolor=ft.Colors.RED_50, padding=5, border_radius=5
                )
            )
            inputRespErrada.value = ""
            page.update()

    pergunta = ft.TextField(label="Instrução do Jogo", multiline=True)
    tipoDeJogo = ft.Dropdown(
        label="Tipo de jogo",
        options=[
            ft.dropdown.Option("imagem", "Associação de Imagem"),
            ft.dropdown.Option("audio", "Identificação de Áudio"),
            ft.dropdown.Option("texto", "Apenas Texto"),
        ],
        value="imagem",
    )

    nivelDestePopup = ft.TextField(label="Nivel", disabled=True, value="1", width=100)

    def salvarJogo(e):
        nonlocal nivelSendoEditado

        numeroMidias = len(arquivosJogoAtual)
        numeroCertas = len(respostasCertasTemp)

        if tipoDeJogo.value == "texto":
            if numeroCertas == 0 and len(respostasErradasTemp) == 0:
                page.snack_bar = ft.SnackBar(ft.Text("Tudo Vazio."), bgcolor="red")
                page.snack_bar.open = True
                page.update()
                return
            if numeroCertas == 0 or len(respostasErradasTemp) == 0:
                page.snack_bar = ft.SnackBar(ft.Text("Falta opção"), bgcolor="red")
                page.snack_bar.open = True
                page.update()
                return
        else:
            if numeroMidias != numeroCertas:
                page.snack_bar = ft.SnackBar(
                    ft.Text("Erro: O número de arquivos deve ser igual ao de respostas corretas (clique no +)."),
                    bgcolor="red")
                page.snack_bar.open = True
                page.update()
                return

            if numeroMidias == 0:
                page.snack_bar = ft.SnackBar(ft.Text("Adicione pelo menos uma mídia e uma resposta."), bgcolor="red")
                page.snack_bar.open = True
                page.update()
                return

        novoJogo = {
            "nivel": nivelSendoEditado,
            "tipoDeJogo": tipoDeJogo.value,
            "instrucao": pergunta.value,
            "repostaCerta": list(respostasCertasTemp),
            "respostaErrada": list(respostasErradasTemp),
            "midias": list(arquivosJogoAtual)
        }

        if nivelSendoEditado not in conteudoPorNivel:
            conteudoPorNivel[nivelSendoEditado] = []

        conteudoPorNivel[nivelSendoEditado].append(novoJogo)

        dialogCriarJogo.open = False
        gerarContainerNivel(None)

        page.snack_bar = ft.SnackBar(ft.Text(f"Jogo salvo no Nível {nivelSendoEditado}!"), bgcolor="green")
        page.snack_bar.open = True
        page.update()

    def fecharJanela(e):
        dialogCriarJogo.open = False
        page.update()

    dialogCriarJogo = ft.AlertDialog(
        title=ft.Text("Novo Jogo"),
        content=ft.Column(
            width=500,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Row([nivelDestePopup, tipoDeJogo]),
                pergunta,
                ft.Divider(),
                ft.Text("Arquivos (Imagens/Áudio)", weight="bold"),
                ft.ElevatedButton("Selecionar Arquivos", icon=ft.Icons.UPLOAD_FILE,
                                  on_click=abrirJanelaArquivos),
                listaArquivosVisuais,
                ft.Divider(),
                ft.Text("Respostas Certas (Na ordem dos arquivos)", weight="bold", color="green"),
                ft.Text("Digite ou clique no ícone de imagem", size=10, italic=True),
                ft.Row([
                    inputRespCerta,
                    ft.IconButton(ft.Icons.IMAGE, tooltip="Usar Imagem",
                                  on_click=lambda _: adicionarImagemResposta(inputRespCerta)),
                    ft.IconButton(ft.Icons.ADD_CIRCLE, icon_color="green", on_click=addCerta)
                ]),
                listaVisivelCertas,
                ft.Divider(),
                ft.Text("Distratores / Erradas (Opcional)", weight="bold", color="red"),
                ft.Row([
                    inputRespErrada,
                    ft.IconButton(ft.Icons.IMAGE, tooltip="Usar Imagem",
                                  on_click=lambda _: adicionarImagemResposta(inputRespErrada)),
                    ft.IconButton(ft.Icons.ADD_CIRCLE, icon_color="red", on_click=addErrada)
                ]),
                listaVisivelErradas,
            ]
        ),
        actions=[
            ft.TextButton("Cancelar", on_click=fecharJanela),
            ft.ElevatedButton("Salvar Jogo", on_click=salvarJogo, bgcolor="blue", color="white")
        ]
    )

    def abrirCriarJogo(nivelClicado):
        nonlocal nivelSendoEditado
        nivelSendoEditado = nivelClicado

        nivelDestePopup.value = str(nivelClicado)
        arquivosJogoAtual.clear()
        respostasCertasTemp.clear()
        respostasErradasTemp.clear()
        listaArquivosVisuais.controls.clear()
        listaVisivelCertas.controls.clear()
        listaVisivelErradas.controls.clear()
        pergunta.value = ""
        inputRespCerta.value = ""
        inputRespErrada.value = ""
        if dialogCriarJogo not in page.overlay:
            page.overlay.append(dialogCriarJogo)

        dialogCriarJogo.open = True
        page.update()

    def gerarContainerNivel(e):
        try:
            number = int(numberLevels.value)
            if number < 1: number = 1
        except:
            number = 1
            numberLevels.value = "1"

        colunaNivel.controls.clear()

        for level in range(1, number + 1):
            nivelAtual = level

            if nivelAtual not in conteudoPorNivel:
                conteudoPorNivel[nivelAtual] = []

            qtd_jogos = len(conteudoPorNivel[nivelAtual])
            texto_status = f"{qtd_jogos} jogo(s) adicionado(s)" if qtd_jogos > 0 else "Nenhum jogo adicionado"
            cor_status = ft.Colors.BLUE if qtd_jogos > 0 else ft.Colors.GREY

            botaoAddJogo = ft.ElevatedButton(
                "Adicionar jogo",
                icon=ft.Icons.GAMES,
                on_click=lambda e, lvl=nivelAtual: abrirCriarJogo(lvl)
            )

            containerNivel = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.LAYERS, color=ft.Colors.BLUE_GREY),
                                ft.Text(f"Nível {nivelAtual}", weight="bold", size=20, color=ft.Colors.BLUE_GREY),
                            ],
                        ),
                        ft.Divider(),
                        ft.Text(texto_status, size=14, color=cor_status, weight="bold"),
                        ft.Container(height=5),
                        botaoAddJogo
                    ]
                ),
                padding=15,
                border=ft.border.all(1, ft.Colors.OUTLINE),
                border_radius=10,
                bgcolor=ft.Colors.WHITE,
            )
            colunaNivel.controls.append(containerNivel)
        page.update()

    botaoGerarNiveis = ft.ElevatedButton("Atualizar Níveis", on_click=gerarContainerNivel)

    def acaoSalvarDeck(e):
        profissional = backendLogin.USUARIO_LOGADO
        if not profissional or "uid" not in profissional:
            page.snack_bar = ft.SnackBar(ft.Text("Erro: Usuário não logado"), bgcolor="red")
            page.snack_bar.open = True
            page.update()
            return

        uidProfissional = profissional["uid"]

        total_jogos = sum(len(jogos) for jogos in conteudoPorNivel.values())

        if total_jogos == 0:
            page.snack_bar = ft.SnackBar(ft.Text("O Deck precisa ter pelo menos um jogo salvo!"), bgcolor="red")
            page.snack_bar.open = True
            page.update()
            return

        retorno = salvarODeck(uidProfissional, nomeDeck.value, descricao.value, numberLevels.value, conteudoPorNivel)

        if isinstance(retorno, (tuple, list)) and len(retorno) >= 2:
            sucesso = retorno[0]
            msg = retorno[1]
        else:
            sucesso = retorno
            msg = "Deck salvo (sem mensagem detalhada)."

        if sucesso:
            page.snack_bar = ft.SnackBar(ft.Text(f"Sucesso! {msg}"), bgcolor="green")
        else:
            page.snack_bar = ft.SnackBar(ft.Text(f"Erro: {msg}"), bgcolor="red")

        page.snack_bar.open = True
        page.go('/decks')
        page.update()

    botaoSalvar = ft.ElevatedButton(
        "Finalizar e Criar Deck",
        bgcolor=ft.Colors.BLUE_700,
        color="white",
        height=50,
        width=250,
        on_click=acaoSalvarDeck
    )

    botaoVoltar = ft.IconButton(icon=ft.Icons.ARROW_BACK_IOS, on_click=lambda e: page.go("/decks"))

    page.appbar = ft.AppBar(
        title=ft.Text("Criar Novo Deck"),
        leading=botaoVoltar,
        bgcolor=ft.Colors.ON_SURFACE_VARIANT
    )

    layout = ft.ListView(
        expand=True,
        padding=20,
        controls=[
            ft.Text("Informações Básicas", size=20, weight="bold"),
            nomeDeck,
            espaco,
            descricao,
            ft.Divider(),
            ft.Text("Estrutura", weight="bold"),
            ft.Row([
                ft.Text("Quantos níveis?"),
                numberLevels,
                botaoGerarNiveis
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            colunaNivel,
            ft.Divider(height=30, color="transparent"),
            ft.Row([botaoSalvar], alignment=ft.MainAxisAlignment.CENTER),
        ],
        spacing=10
    )

    return [layout]