import sys
import os
from pathlib import Path
import FreeSimpleGUI as sg

APP_NAME = "MeuAppFiscal"

def get_app_data_path() -> Path:
    """
    Retorna o caminho para a pasta de dados do aplicativo em AppData\Roaming.
    Cria a pasta se ela não existir.
    """
    try:
        app_data_dir = Path(os.environ['APPDATA']) / APP_NAME
        app_data_dir.mkdir(parents=True, exist_ok=True)
        return app_data_dir
    except Exception as e:
        sg.popup_error(f"Erro Crítico: Não foi possível criar o diretório de dados em AppData.\n{e}", title="Erro de Permissão")
        sys.exit(1)

def get_resource_path(relative_path: str) -> Path:
    """
    Retorna o caminho para um recurso BUNDLED (read-only).
    Funciona em dev (.py) e no .exe --onefile.
    """
    try:
        if getattr(sys, 'frozen', False):
            base_path = Path(sys._MEIPASS)
        else:
            base_path = Path(__file__).resolve().parent.parent.parent

        return base_path / relative_path
    except Exception as e:
        sg.popup_error(f"Erro Crítico: Não foi possível localizar o caminho do recurso.\n{e}", title="Erro de Recurso")
        sys.exit(1)
