"""
PDM_Commands.py
Definição dos comandos da bancada PDM para FreeCAD.
"""

import FreeCAD
import FreeCADGui


class PDM_OpenPanel:
    """Abre o painel PDM."""

    def GetResources(self):
        return {
            "Pixmap": "Part_Box",
            "MenuText": "Abrir PDM",
            "ToolTip": "Abre o painel de gerenciamento PDM",
            "Accel": "Shift+P",
        }

    def Activated(self):
        import PDM_Panel
        PDM_Panel.show_pdm_panel()

    def IsActive(self):
        return True


class PDM_GenerateNumber:
    """Gera um número de parte."""

    def GetResources(self):
        return {
            "Pixmap": "Draft_Clone",
            "MenuText": "Gerar Número de Parte",
            "ToolTip": "Gera um novo número de parte único",
        }

    def Activated(self):
        import PDM_Panel
        PDM_Panel.show_pdm_panel()

    def IsActive(self):
        return True


class PDM_SavePart:
    """Salva os dados da peça no PDM."""

    def GetResources(self):
        return {
            "Pixmap": "Std_Save",
            "MenuText": "Salvar no PDM",
            "ToolTip": "Salva o número de parte atual no banco de dados PDM",
        }

    def Activated(self):
        import PDM_Panel
        PDM_Panel.show_pdm_panel()

    def IsActive(self):
        return True


class PDM_SetDatabase:
    """Define o local do banco de dados."""

    def GetResources(self):
        return {
            "Pixmap": "Std_Open",
            "MenuText": "Configurar Banco de Dados",
            "ToolTip": "Seleciona a pasta onde o banco de dados PDM será salvo",
        }

    def Activated(self):
        import PDM_Panel
        PDM_Panel.show_pdm_panel()

    def IsActive(self):
        return True


class PDM_ViewDatabase:
    """Visualiza o banco de dados."""

    def GetResources(self):
        return {
            "Pixmap": "Std_ViewHome",
            "MenuText": "Visualizar Banco de Dados",
            "ToolTip": "Abre a visualização do banco de dados PDM",
        }

    def Activated(self):
        import PDM_Panel
        PDM_Panel.show_pdm_panel()

    def IsActive(self):
        return True


# Registrar todos os comandos
FreeCADGui.addCommand("PDM_OpenPanel", PDM_OpenPanel())
FreeCADGui.addCommand("PDM_GenerateNumber", PDM_GenerateNumber())
FreeCADGui.addCommand("PDM_SavePart", PDM_SavePart())
FreeCADGui.addCommand("PDM_SetDatabase", PDM_SetDatabase())
FreeCADGui.addCommand("PDM_ViewDatabase", PDM_ViewDatabase())
