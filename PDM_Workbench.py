"""
PDM Workbench - Bancada de Gerenciamento de Dados de Produto
Integrada ao FreeCAD para geração e controle de números de parte.
"""

import FreeCAD
import FreeCADGui


class PDMWorkbench(FreeCADGui.Workbench):
    """Bancada PDM para gerenciamento de números de parte."""

    MenuText = "PDM"
    ToolTip = "Bancada de Gerenciamento de Dados de Produto"
    Icon = """
/* XPM */
static char * pdm_xpm[] = {
"16 16 5 1",
"  c None",
". c #1A73E8",
"+ c #FFFFFF",
"@ c #0D47A1",
"# c #E3F2FD",
"................",
".++++++++++++++.",
".+@@@@@@@@@@@@+.",
".+@##########@+.",
".+@##########@+.",
".+@###PDM####@+.",
".+@##########@+.",
".+@##########@+.",
".+@##[====]##@+.",
".+@##[====]##@+.",
".+@##[====]##@+.",
".+@##########@+.",
".+@@@@@@@@@@@@+.",
".++++++++++++++.",
"................",
"................"};
"""

    def Initialize(self):
        """Inicializa a bancada e carrega os comandos."""
        import PDM_Commands
        import PDM_Panel

        self.list = [
            "PDM_OpenPanel",
            "PDM_GenerateNumber",
            "PDM_SavePart",
            "PDM_SetDatabase",
            "PDM_ViewDatabase",
        ]

        self.appendToolbar("PDM Tools", self.list)
        self.appendMenu("PDM", self.list)

    def Activated(self):
        """Chamado quando a bancada é ativada."""
        FreeCAD.Console.PrintMessage("PDM Workbench ativado.\n")
        import PDM_Panel
        PDM_Panel.show_pdm_panel()

    def Deactivated(self):
        """Chamado quando a bancada é desativada."""
        FreeCAD.Console.PrintMessage("PDM Workbench desativado.\n")

    def ContextMenu(self, recipient):
        """Menu de contexto."""
        self.appendContextMenu("PDM", ["PDM_GenerateNumber", "PDM_SavePart"])

    def GetClassName(self):
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(PDMWorkbench())
