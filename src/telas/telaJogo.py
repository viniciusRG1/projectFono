import flet as ft
import random
import os
import pygame
import requests
import io
import time
import threading
from src.backend.paciente.backendJogo import buscarDeckParaJogar, salvarTentativa

# Inicializa o mixer do Pygame
try:
    pygame.mixer.init()
except:
    print("Erro ao inicializar Pygame Mixer")


def telaJogo(page: ft.Page):
    idPaciente = None
    idDeck = None

    # --- Tratamento de URL ---
    try:
        rota = page.route
        if "?" in rota:
            params = rota.split("?")[1].split("&")
            for p in params:
                chave, valor = p.split("=")
                if chave == "idPaciente":
                    idPaciente = valor
                elif chave == "idDeck":
                    idDeck = valor
    except Exception as e:
        print(f"Erro URL: {e}")

    if not idPaciente or not idDeck:
        return [ft.Text("Erro: Jogo não iniciado corretamente (Faltam IDs).")]

    # --- Variáveis de Estado Global ---
    filaDePerguntas = []
    indiceAtual = 0
    pontuacao = 0

    # Variáveis da Rodada Atual
    selecoesNestaRodada = 0
    stopAudioFlag = False

    # --- Componentes Visuais ---
    tituloQuestao = ft.Text("", size=20, weight="bold", text_align=ft.TextAlign.CENTER)
    instrucaoTxt = ft.Text("", size=16, text_align=ft.TextAlign.CENTER)

    containerMidia = ft.Container(alignment=ft.Alignment(0, 0))
    colunaOpcoes = ft.Column(spacing=15, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    barraProgresso = ft.ProgressBar(width=400, value=0)
    textoProgresso = ft.Text("0/0")

    # --- Função camelCase para tocar Lista de Áudios ---
    def tocarAudioPygame(listaCaminhos):
        nonlocal stopAudioFlag
        stopAudioFlag = False

        try:
            if isinstance(listaCaminhos, str):
                listaCaminhos = [listaCaminhos]

            for i, caminho in enumerate(listaCaminhos):
                if stopAudioFlag: break

                pygame.mixer.music.stop()

                if str(caminho).startswith("http"):
                    response = requests.get(caminho)
                    arquivoNaMemoria = io.BytesIO(response.content)
                    pygame.mixer.music.load(arquivoNaMemoria)
                elif os.path.exists(caminho):
                    pygame.mixer.music.load(caminho)
                else:
                    print(f"Áudio não encontrado: {caminho}")
                    continue

                pygame.mixer.music.play()

                while pygame.mixer.music.get_busy():
                    if stopAudioFlag:
                        pygame.mixer.music.stop()
                        return
                    time.sleep(0.1)

                if i < len(listaCaminhos) - 1:
                    time.sleep(1)

        except Exception as ex:
            print(f"Erro na reprodução sequencial: {ex}")

    def acaoVoltar(e):
        nonlocal stopAudioFlag
        stopAudioFlag = True
        pygame.mixer.music.stop()

        if page.dialog:
            page.dialog.open = False
            page.update()
        page.go(f"/detalhesPaciente?id={idPaciente}")

    def finalizarJogo():
        nonlocal stopAudioFlag
        stopAudioFlag = True
        pygame.mixer.music.stop()

        # Calcula o total de itens possíveis no jogo inteiro
        totalItensPossiveis = 0
        for p in filaDePerguntas:
            totalItensPossiveis += len(p.get('repostaCerta', []))

        salvarTentativa(idPaciente, idDeck, pontuacao, totalItensPossiveis)
        page.go("/pacientes")
        dlg = ft.AlertDialog(
            title=ft.Text("Fim de Jogo!"),
            content=ft.Column([
                ft.Icon(ft.Icons.EMOJI_EVENTS, color="yellow", size=50),
                ft.Text(f"Parabéns!", size=18, weight="bold"),
                ft.Text(f"Sua pontuação: {pontuacao}"),
            ], tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            actions=[
                ft.TextButton("Voltar para Sessão", on_click=acaoVoltar)
            ],
            modal=True,
            on_dismiss=acaoVoltar
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    def verificarResposta(e):
        nonlocal indiceAtual, pontuacao, selecoesNestaRodada, stopAudioFlag

        # Para o áudio ao clicar
        stopAudioFlag = True
        pygame.mixer.music.stop()

        botaoClicado = e.control
        textoEscolhido = botaoClicado.data

        perguntaAtual = filaDePerguntas[indiceAtual]
        listaCertas = perguntaAtual.get('repostaCerta', [])
        midias = perguntaAtual.get('midias', [])

        # --- CORREÇÃO DO LIMITE DE TENTATIVAS ---
        # Regra: Se tem mídia (áudio/imagem), o limite é o nº de mídias.
        # Se for só texto, o limite é o nº de respostas certas cadastradas.
        if midias and len(midias) > 0:
            totalCliquesEsperados = len(midias)
        else:
            totalCliquesEsperados = len(listaCertas)

        selecoesNestaRodada += 1

        # Lógica de Acerto/Erro e Cores
        if textoEscolhido in listaCertas:
            botaoClicado.bgcolor = ft.Colors.GREEN_400
            pontuacao += 1
            if isinstance(botaoClicado.content, ft.Text):
                botaoClicado.content.value = f"{textoEscolhido} (Certo!)"
            elif isinstance(botaoClicado.content, ft.Container):
                botaoClicado.content.border = ft.border.all(3, ft.Colors.GREEN)
        else:
            botaoClicado.bgcolor = ft.Colors.RED_300
            if isinstance(botaoClicado.content, ft.Text):
                botaoClicado.content.value = f"{textoEscolhido} (Errado)"
            elif isinstance(botaoClicado.content, ft.Container):
                botaoClicado.content.border = ft.border.all(3, ft.Colors.RED)

        botaoClicado.disabled = True
        botaoClicado.update()

        # Verifica se acabou a rodada (Tentativas Esgotadas)
        if selecoesNestaRodada >= totalCliquesEsperados:
            page.snack_bar = ft.SnackBar(ft.Text("Próxima..."), bgcolor="blue", duration=500)
            page.snack_bar.open = True
            page.update()

            time.sleep(0.5)

            # --- CORREÇÃO DO FIM DE JOGO ---
            # Apenas incrementa o índice e chama a função de carregar.
            # A função de carregar (abaixo) é quem decide se acabou.
            indiceAtual += 1
            carregarPerguntaNaTela()

        else:
            faltam = totalCliquesEsperados - selecoesNestaRodada
            page.snack_bar = ft.SnackBar(ft.Text(f"Faltam {faltam} cliques."), bgcolor="grey", duration=500)
            page.snack_bar.open = True
            page.update()

    def carregarPerguntaNaTela():
        nonlocal selecoesNestaRodada
        selecoesNestaRodada = 0

        # --- AQUI ESTÁ A PROTEÇÃO CONTRA O ERRO DA ÚLTIMA PERGUNTA ---
        if indiceAtual >= len(filaDePerguntas):
            finalizarJogo()
            return

        pergunta = filaDePerguntas[indiceAtual]

        tituloQuestao.value = f"Questão {indiceAtual + 1}"
        instrucaoTxt.value = pergunta.get('instrucao', 'Sem instrução')

        total = len(filaDePerguntas)
        barraProgresso.value = (indiceAtual + 1) / total if total > 0 else 0
        textoProgresso.value = f"{indiceAtual + 1}/{total}"

        # --- Mídia ---
        midias = pergunta.get('midias', [])
        tipoJogo = pergunta.get('tipoDeJogo', 'imagem')

        containerMidia.content = None

        if midias and len(midias) > 0:
            primeiraMidia = str(midias[0]).lower()
            ehAudio = (tipoJogo == 'audio') or primeiraMidia.endswith(('.mp3', '.wav', '.ogg'))

            if ehAudio:
                def dispararSequencia(e):
                    threading.Thread(target=tocarAudioPygame, args=(midias,), daemon=True).start()

                containerMidia.content = ft.Column([
                    ft.IconButton(
                        icon=ft.Icons.PLAY_CIRCLE_FILL,
                        icon_size=80,
                        icon_color="blue",
                        tooltip=f"Ouvir Sequência ({len(midias)} áudios)",
                        on_click=dispararSequencia
                    ),
                    ft.Text(f"Clique para ouvir ({len(midias)} sons)", size=12, color="grey")
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            else:
                containerMidia.content = ft.Image(
                    src=midias[0],
                    width=300,
                    height=200,
                    fit="contain",
                    border_radius=10
                )
        else:
            icone = ft.Icons.HEADSET if tipoJogo == 'audio' else ft.Icons.IMAGE_NOT_SUPPORTED
            containerMidia.content = ft.Icon(icone, size=50, color="grey")

        # --- Opções ---
        colunaOpcoes.controls.clear()

        listaCertas = pergunta.get('repostaCerta', [])
        listaErradas = pergunta.get('respostaErrada', [])

        todasOpcoes = listaCertas + listaErradas
        random.shuffle(todasOpcoes)

        for opcao in todasOpcoes:
            textoOpcao = str(opcao).strip()
            ehImagemBtn = textoOpcao.startswith("http") or textoOpcao.lower().endswith(('.png', '.jpg', '.jpeg'))

            if ehImagemBtn:
                conteudoBtn = ft.Container(
                    content=ft.Image(src=textoOpcao, fit="contain", border_radius=8),
                    padding=5
                )
                alturaBtn = 120
            else:
                conteudoBtn = ft.Text(textoOpcao, size=18, weight="bold")
                alturaBtn = 50

            btn = ft.ElevatedButton(
                content=conteudoBtn,
                data=textoOpcao,
                width=300,
                height=alturaBtn,
                style=ft.ButtonStyle(
                    shape=ft.RoundedRectangleBorder(radius=10),
                    padding=0,
                ),
                on_click=verificarResposta
            )
            colunaOpcoes.controls.append(btn)

        page.update()

    def iniciar():
        dadosDeck = buscarDeckParaJogar(idDeck)
        if not dadosDeck:
            tituloQuestao.value = "Erro ao carregar Deck."
            page.update()
            return

        conteudo = dadosDeck.get('conteudo', {})
        niveisOrdenados = sorted(conteudo.keys(), key=lambda x: int(x))

        for nivel in niveisOrdenados:
            listaJogos = conteudo[nivel]
            for jogo in listaJogos:
                jogo['nivel_origem'] = nivel
                filaDePerguntas.append(jogo)

        if not filaDePerguntas:
            tituloQuestao.value = "Este deck está vazio!"
            page.update()
            return

        carregarPerguntaNaTela()

    iniciar()

    return [
        ft.Container(
            expand=True,
            padding=20,
            alignment=ft.Alignment(0, 0),
            content=ft.Column(
                controls=[
                    tituloQuestao,
                    barraProgresso,
                    textoProgresso,
                    ft.Divider(),
                    instrucaoTxt,
                    ft.Divider(height=10, color="transparent"),
                    containerMidia,
                    ft.Divider(height=20, color="transparent"),
                    ft.Text("Selecione as respostas:", weight="bold"),
                    colunaOpcoes,
                    ft.Divider(height=30, color="transparent"),
                    ft.TextButton(
                        content=ft.Text("Cancelar Jogo"),
                        icon=ft.Icons.CLOSE,
                        on_click=lambda _: page.go(f"/detalhesPaciente?id={idPaciente}")
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO
            )
        )
    ]