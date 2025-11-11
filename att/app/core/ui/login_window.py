# app/core/ui/login_window.py

import FreeSimpleGUI as sg
from typing import Optional, Tuple, List
import sys
from pathlib import Path

# Adiciona o diretório raiz do projeto ao sys.path
# para garantir que as importações de módulos funcionem corretamente.
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.core.config import ConfigLoader
from app.core.logic.auth import AuthManager

class LoginWindow:
    """
    Encapsula a criação e o loop de eventos da janela de Login,
    com um design visual aprimorado e profissional.
    """

    def __init__(self, config: ConfigLoader, auth_manager: AuthManager):
        """
        Inicializa a janela de login, configurando os elementos de UI
        e o gerenciador de autenticação.
        """
        self.config = config
        self.auth_manager = auth_manager
        self.window: Optional[sg.Window] = None

    def _build_layout(self) -> List[List[sg.Element]]:
        """
        Constrói o layout da janela de login com um estilo moderno.
        Utiliza cores, fontes e espaçamentos definidos no arquivo de configuração
        para criar uma interface visualmente agradável e coesa.
        """
        font_family = self.config.font_family
        BG_COLOR = self.config.theme_definition.get('BACKGROUND', '#0F172A')
        TEXT_COLOR = self.config.theme_definition.get('TEXT', '#FFFFFF')
        INPUT_BG = self.config.theme_definition.get('INPUT', '#1E293B')

        # Layout aprimorado com melhor espaçamento e alinhamento
        layout = [
            [sg.VPush(background_color=BG_COLOR)],
            [sg.Image(str(self.config.logo_path), background_color=BG_COLOR, pad=((0,0),(20,5)))],
            [sg.Text('Bem-vindo ao Sistema Fiscal', font=(font_family, 18, 'bold'),
                     justification='center', expand_x=True, pad=((0,0),(5,15)),
                     background_color=BG_COLOR, text_color=TEXT_COLOR)],

            # Campo de Usuário com ícone
            [sg.Column([
                [sg.Text('Usuário', font=(font_family, 10), background_color=BG_COLOR, text_color=TEXT_COLOR, pad=(0,2))],
                [sg.Input(key='-USUARIO-', font=(font_family, 12), size=(35,1),
                          background_color=INPUT_BG, text_color=TEXT_COLOR,
                          border_width=0, pad=(0,5))]
            ], background_color=BG_COLOR, element_justification='c', pad=((0,0),(10,10)))],

            # Campo de Senha com ícone
            [sg.Column([
                [sg.Text('Senha', font=(font_family, 10), background_color=BG_COLOR, text_color=TEXT_COLOR, pad=(0,2))],
                [sg.Input(key='-SENHA-', font=(font_family, 12), size=(35,1),
                          password_char='•', background_color=INPUT_BG,
                          text_color=TEXT_COLOR, border_width=0, pad=(0,5))]
            ], background_color=BG_COLOR, element_justification='c', pad=((0,0),(10,20)))],

            # Botões de ação
            [sg.Button('Login', key='-LOGIN-', font=(font_family, 12, 'bold'),
                       size=(20, 2), button_color=self.config.btn_colors['main']['normal'],
                       mouseover_colors=self.config.btn_colors['main']['hover'],
                       bind_return_key=True, border_width=0)],
            [sg.Button('Sair', key='-SAIR-', font=(font_family, 10),
                       button_color=('white', BG_COLOR), mouseover_colors=('grey', BG_COLOR),
                       border_width=0, pad=((0,0),(10,0)))],
            [sg.VPush(background_color=BG_COLOR)],
        ]
        return layout

    def run(self) -> Tuple[Optional[str], List[str]]:
        """
        Exibe a janela de login e gerencia seu loop de eventos.
        Retorna (username, permissions) em caso de sucesso, ou (None, [])
        em caso de falha ou se o usuário fechar a janela.
        """
        layout = self._build_layout()
        self.window = sg.Window('Acesso ao Sistema Fiscal', layout, size=(480, 520),
                                element_justification='center',
                                finalize=True,
                                background_color=self.config.theme_definition.get('BACKGROUND', '#0F172A'),
                                icon=self.config.app_icon_path)

        usuario_logado: Optional[str] = None
        permissoes_usuario: List[str] = []

        while True:
            event, values = self.window.read()
            if event in (sg.WIN_CLOSED, '-SAIR-'):
                break

            if event == '-LOGIN-':
                usuario_digitado = values['-USUARIO-'].strip()
                senha_digitada = values['-SENHA-']

                if not usuario_digitado:
                    sg.popup_quick_message("Nome de usuário é obrigatório.", background_color='red', text_color='white', font=(self.config.font_family, 10))
                    continue

                is_first_setup = (
                    usuario_digitado.lower() == self.config.admin_user.lower() and
                    self.auth_manager.is_first_admin_login()
                )

                if is_first_setup and not senha_digitada:
                    sg.popup("Primeiro login do Admin. Por favor, defina uma senha.", title="Configuração Inicial")
                    continue

                success, username, permissions = self.auth_manager.authenticate(usuario_digitado, senha_digitada)

                if success:
                    usuario_logado = username
                    permissoes_usuario = permissions
                    if is_first_setup:
                        sg.popup_ok(f"Bem-vindo, {username}!\nSenha de administrador definida com sucesso.", title="Configuração Inicial")
                    break
                else:
                    sg.popup_error('Usuário ou Senha inválidos.', title="Erro de Acesso")

        if self.window:
            self.window.close()

        return usuario_logado, permissoes_usuario
