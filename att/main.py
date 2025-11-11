import sys
from pathlib import Path
import FreeSimpleGUI as sg
import json
import traceback
import logging

# Adiciona o diretório 'att' ao sys.path para importações absolutas
# Ex: from app.core.config import ConfigLoader
project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    from app.core.config import ConfigLoader
    from app.core.utils.logging_config import setup_logging
    from app.core.utils.path_utils import get_app_data_path, get_resource_path
    from app.core.utils.initialize_data import initialize_data_files
    from app.core.app_controller import AppController
    from app.core.logic import empresa_logic
except ImportError as e:
    # Mostra um erro compreensível se os módulos principais não forem encontrados
    sg.popup_error(f"Erro fatal: Não foi possível importar os módulos principais.\n"
                   f"Verifique se a estrutura de pastas está correta.\n\n"
                   f"Detalhe do erro: {e}\n{traceback.format_exc()}",
                   title="Erro de Importação")
    sys.exit(1)

def main():
    """Função principal que inicializa e executa a aplicação."""
    config_obj = None
    try:
        # 1. Configuração de Caminhos
        DATA_PATH = get_app_data_path()
        db_usuarios_path = DATA_PATH / 'database_usuarios.json'
        db_empresas_path = DATA_PATH / 'database.db'

        # O config.json e a pasta de assets/icons estão na raiz do projeto
        config_path = get_resource_path('config.json')
        icons_path = get_resource_path('assets/icons')

        # 2. Carregamento da Configuração
        config_obj = ConfigLoader(
            config_path=config_path,
            db_usuarios_path=db_usuarios_path,
            icons_path=icons_path,  # Passa o caminho dos ícones
            base_path=DATA_PATH,
            db_empresas_path=db_empresas_path
        )

        # 3. Configuração do Logging
        setup_logging(config_obj.log_directory_path, config_obj.log_level, "SYSTEM")
        logging.info("Aplicação 'MeuAppFiscal' iniciada.")

        # 4. Inicialização de Arquivos de Dados
        # Passa os caminhos necessários para a função
        initialize_data_files(
            data_path=DATA_PATH,
            db_usuarios_path=db_usuarios_path,
            db_empresas_path=db_empresas_path
        )

        # 5. Inicialização do Banco de Dados de Empresas
        empresa_logic.inicializar_banco(config_obj.db_empresas_path)

        # 6. Aplicação do Tema da UI
        theme_def = config_obj.theme_definition
        if theme_def and isinstance(theme_def, dict):
            sg.theme_add_new(config_obj.theme_name, theme_def)
            sg.theme(config_obj.theme_name)
        else:
            logging.warning(f"Definição do tema '{config_obj.theme_name}' inválida. Usando tema padrão.")

        # 7. Início do Controlador Principal da Aplicação
        controller = AppController(config_obj)
        controller.run()

    # Tratamento de Erros Críticos na Inicialização
    except FileNotFoundError as e:
        logging.critical(f"Erro fatal: Arquivo de recurso não encontrado: {e}", exc_info=True)
        sg.popup_error(f"Erro fatal: Arquivo de recurso não encontrado:\n{e}\n"
                       f"Verifique se o arquivo foi incluído no PyInstaller.\n"
                       f"O aplicativo será encerrado.", title="Erro de Recurso")
        sys.exit(1)
    except json.JSONDecodeError as e:
        config_path_str = str(config_obj.config_path) if config_obj else "config.json"
        logging.critical(f"Erro fatal ao ler o arquivo JSON: {config_path_str}\nDetalhe: {e}", exc_info=True)
        sg.popup_error(f"Erro fatal ao ler o arquivo JSON:\n{config_path_str}\n\n"
                       f"Verifique se o JSON está formatado corretamente.\nDetalhe: {e}",
                       title="Erro de Configuração")
        sys.exit(1)
    except Exception as e:
        logging.critical(f"Erro inesperado e fatal na inicialização: {e}", exc_info=True)
        sg.popup_error(f"Ocorreu um erro inesperado na inicialização:\n{e}\n\n"
                       f"Consulte os logs para mais detalhes.\n{traceback.format_exc()}",
                       title="Erro Fatal")
        sys.exit(1)

if __name__ == "__main__":
    main()
