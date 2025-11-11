import shutil
import logging
from pathlib import Path
import FreeSimpleGUI as sg
import sys

project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.core.utils.path_utils import get_resource_path

def initialize_data_files(data_path: Path, db_usuarios_path: Path, db_empresas_path: Path):
    """
    Verifica se os arquivos de dados existem em AppData.
    Se não existirem, copia a "versão mestre" (de dentro do .exe) para lá.
    """
    if not db_usuarios_path.exists():
        logging.info(f"'database_usuarios.json' não encontrado em AppData. Copiando versão mestre...")
        try:
            master_db_user = get_resource_path('database_usuarios.json')
            shutil.copy2(master_db_user, db_usuarios_path)
            logging.info("Cópia do 'database_usuarios.json' concluída.")
        except Exception as e:
            logging.critical(f"Erro fatal ao copiar 'database_usuarios.json' mestre: {e}", exc_info=True)
            sg.popup_error(f"Erro fatal ao copiar 'database_usuarios.json' mestre.\n{e}", title="Erro de Instalação")
            sys.exit(1)

    if not db_empresas_path.exists():
        logging.info(f"'database.db' não encontrado em AppData. Copiando versão mestre...")
        try:
            master_db = get_resource_path('database.db')
            shutil.copy2(master_db, db_empresas_path)
            logging.info("Cópia do 'database.db' concluída.")
        except Exception as e:
            logging.critical(f"Erro fatal ao copiar 'database.db' mestre: {e}", exc_info=True)
            sg.popup_error(f"Erro fatal ao copiar 'database.db' mestre.\n{e}", title="Erro de Instalação")
            sys.exit(1)
