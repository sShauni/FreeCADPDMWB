"""
install_pdm.py
Script de instalação automática do PDM Workbench para FreeCAD.

Como usar — cole no console Python do FreeCAD:
    exec(open('/caminho/para/install_pdm.py').read())

Ou execute diretamente via terminal:
    python install_pdm.py
"""

import os
import sys
import shutil
import platform


def get_freecad_mod_path():
    """Retorna o caminho da pasta Mod do FreeCAD para o sistema atual."""
    system = platform.system()
    home = os.path.expanduser("~")

    if system == "Windows":
        appdata = os.environ.get("APPDATA", os.path.join(home, "AppData", "Roaming"))
        return os.path.join(appdata, "FreeCAD", "Mod")
    elif system == "Darwin":  # macOS
        return os.path.join(home, "Library", "Application Support", "FreeCAD", "Mod")
    else:  # Linux e outros
        return os.path.join(home, ".local", "share", "FreeCAD", "Mod")


def install_workbench():
    """Instala o PDM Workbench na pasta de Mod do FreeCAD."""
    # Detecta o diretório atual do script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workbench_src = os.path.join(script_dir, "PDM_Workbench")

    # Verifica se a pasta fonte existe
    if not os.path.exists(workbench_src):
        # Tenta o diretório atual
        workbench_src = script_dir
        if not os.path.exists(os.path.join(workbench_src, "PDM_Workbench.py")):
            print("ERRO: Pasta PDM_Workbench não encontrada!")
            print(f"  Diretório atual: {script_dir}")
            return False

    mod_path = get_freecad_mod_path()
    dest_path = os.path.join(mod_path, "PDM_Workbench")

    print(f"Sistema: {platform.system()}")
    print(f"Origem: {workbench_src}")
    print(f"Destino: {dest_path}")

    # Cria a pasta Mod se não existir
    os.makedirs(mod_path, exist_ok=True)

    # Remove instalação anterior se existir
    if os.path.exists(dest_path):
        print("Removendo instalação anterior...")
        shutil.rmtree(dest_path)

    # Copia os arquivos
    try:
        if workbench_src == dest_path:
            print("Já está no local correto!")
        else:
            shutil.copytree(workbench_src, dest_path)
        print(f"\n✅  PDM Workbench instalado com sucesso em:\n   {dest_path}")
        print("\n🔄  Reinicie o FreeCAD para usar a bancada PDM.")
        return True
    except Exception as e:
        print(f"\n❌  Erro durante a instalação: {e}")
        return False


def install_from_freecad_console():
    """
    Para instalar diretamente do console Python do FreeCAD.
    Ajuste o caminho SOURCE_DIR para onde você descompactou os arquivos.
    """
    SOURCE_DIR = r"C:\caminho\para\PDM_Workbench"  # <-- AJUSTE ESTE CAMINHO

    import FreeCAD
    import shutil
    import os

    # Pega o caminho de Mod do FreeCAD
    user_data = FreeCAD.getUserAppDataDir()
    mod_dir = os.path.join(user_data, "Mod", "PDM_Workbench")

    if os.path.exists(mod_dir):
        shutil.rmtree(mod_dir)

    shutil.copytree(SOURCE_DIR, mod_dir)
    FreeCAD.Console.PrintMessage(f"PDM Workbench instalado em: {mod_dir}\nReinicie o FreeCAD.\n")


if __name__ == "__main__":
    print("=" * 50)
    print("  Instalador do PDM Workbench para FreeCAD")
    print("=" * 50)
    install_workbench()
