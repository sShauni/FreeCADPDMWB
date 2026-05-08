"""
PDM_Panel.py
Painel gráfico principal do PDM Workbench para FreeCAD / AstoCAD.
Suporte a tema claro e escuro automático.
"""

import os
import FreeCAD
import FreeCADGui

# Importação robusta — PySide2, PySide6 ou PySide1
try:
    from PySide2 import QtGui, QtCore, QtWidgets
    from PySide2.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
        QPushButton, QComboBox, QTextEdit, QGroupBox, QFileDialog,
        QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
        QMessageBox, QFrame, QSizePolicy, QScrollArea, QDockWidget, QApplication
    )
    from PySide2.QtCore import Qt, QTimer
    from PySide2.QtGui import QFont, QColor, QPalette
except ImportError:
    try:
        from PySide6 import QtGui, QtCore, QtWidgets
        from PySide6.QtWidgets import (
            QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
            QPushButton, QComboBox, QTextEdit, QGroupBox, QFileDialog,
            QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
            QMessageBox, QFrame, QSizePolicy, QScrollArea, QDockWidget, QApplication
        )
        from PySide6.QtCore import Qt, QTimer
        from PySide6.QtGui import QFont, QColor, QPalette
    except ImportError:
        from PySide import QtGui, QtCore
        import PySide.QtGui as QtWidgets
        from PySide.QtGui import (
            QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
            QPushButton, QComboBox, QTextEdit, QGroupBox, QFileDialog,
            QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
            QMessageBox, QFrame, QSizePolicy, QFont, QColor, QPalette,
            QDockWidget, QApplication
        )
        from PySide.QtCore import Qt, QTimer

from PDM_Database import PDMDatabase, MANUFACTURING_SUFFIXES

_db = PDMDatabase()
_panel_instance = None


def is_dark_theme():
    """Retorna o tema salvo pelo usuario (padrao: tenta detectar automaticamente)."""
    try:
        pref = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/PDMWorkbench")
        saved = pref.GetString("theme", "auto")
        if saved == "dark":
            return True
        if saved == "light":
            return False
        # "auto": tenta detectar pela luminancia
        app = QApplication.instance()
        if app:
            bg = app.palette().color(QPalette.Window)
            lum = 0.299 * bg.red() + 0.587 * bg.green() + 0.114 * bg.blue()
            return lum < 128
    except Exception:
        pass
    return False


def set_theme(dark):
    """Salva a preferencia de tema."""
    try:
        pref = FreeCAD.ParamGet("User parameter:BaseApp/Preferences/PDMWorkbench")
        pref.SetString("theme", "dark" if dark else "light")
    except Exception:
        pass


def build_stylesheet(dark):
    """Gera stylesheet adaptado ao tema claro ou escuro."""
    if dark:
        bg_base        = "#1e1e2e"
        bg_widget      = "#2a2a3e"
        bg_input       = "#313145"
        bg_header      = "#12121f"
        border_color   = "#4a9eff"
        accent         = "#4a9eff"
        accent_hover   = "#6ab4ff"
        accent_pressed = "#2277cc"
        text_main      = "#e0e0f0"
        text_label     = "#b0b8d0"
        btn_save_bg    = "#27ae60"
        btn_save_hov   = "#2ecc71"
        btn_db_bg      = "#8e44ad"
        btn_db_hov     = "#9b59b6"
        btn_clr_bg     = "#4a4a60"
        btn_clr_hov    = "#5a5a75"
        tab_bg         = "#2a2a3e"
        tab_sel        = "#4a9eff"
        tab_sel_txt    = "#ffffff"
        tab_txt        = "#b0b8d0"
        pn_display_bg  = "#1a2a3a"
        pn_display_brd = "#4a9eff"
        pn_display_txt = "#4a9eff"
        row_alt        = "#252535"
        grp_title_bg   = "#2a2a3e"
        grp_title_txt  = "#4a9eff"
        combo_arrow    = "#e0e0f0"
    else:
        bg_base        = "#f4f6fb"
        bg_widget      = "#ffffff"
        bg_input       = "#ffffff"
        bg_header      = "#2c3e50"
        border_color   = "#3498db"
        accent         = "#3498db"
        accent_hover   = "#2980b9"
        accent_pressed = "#1f618d"
        text_main      = "#2c3e50"
        text_label     = "#34495e"
        btn_save_bg    = "#27ae60"
        btn_save_hov   = "#229954"
        btn_db_bg      = "#8e44ad"
        btn_db_hov     = "#7d3c98"
        btn_clr_bg     = "#95a5a6"
        btn_clr_hov    = "#7f8c8d"
        tab_bg         = "#ecf0f1"
        tab_sel        = "#3498db"
        tab_sel_txt    = "#ffffff"
        tab_txt        = "#2c3e50"
        pn_display_bg  = "#ebf5fb"
        pn_display_brd = "#3498db"
        pn_display_txt = "#2980b9"
        row_alt        = "#f5f8fa"
        grp_title_bg   = "#ffffff"
        grp_title_txt  = "#2980b9"
        combo_arrow    = "#2c3e50"

    return f"""
QWidget {{
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
    color: {text_main};
    background-color: {bg_base};
}}
QGroupBox {{
    font-weight: bold;
    font-size: 12px;
    border: 2px solid {border_color};
    border-radius: 6px;
    margin-top: 10px;
    padding-top: 8px;
    color: {grp_title_txt};
    background-color: {bg_widget};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 8px;
    background-color: {grp_title_bg};
    color: {grp_title_txt};
}}
QLineEdit, QTextEdit {{
    border: 1px solid {border_color};
    border-radius: 4px;
    padding: 5px 8px;
    background: {bg_input};
    color: {text_main};
    selection-background-color: {accent};
    selection-color: #ffffff;
}}
QComboBox {{
    border: 1px solid {border_color};
    border-radius: 4px;
    padding: 5px 8px;
    background: {bg_input};
    color: {text_main};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox::down-arrow {{
    width: 10px;
    height: 10px;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid {combo_arrow};
}}
QComboBox QAbstractItemView {{
    background: {bg_input};
    color: {text_main};
    border: 1px solid {border_color};
    selection-background-color: {accent};
    selection-color: #ffffff;
    outline: none;
}}
QComboBox QAbstractItemView::item {{
    padding: 5px 8px;
    min-height: 24px;
    color: {text_main};
    background: {bg_input};
}}
QComboBox QAbstractItemView::item:selected {{
    background: {accent};
    color: #ffffff;
}}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus {{
    border: 2px solid {accent};
}}
QLabel {{
    color: {text_label};
    background: transparent;
}}
QPushButton {{
    border-radius: 5px;
    padding: 7px 16px;
    font-weight: bold;
    font-size: 12px;
    border: none;
    color: #ffffff;
}}
QPushButton#btn_generate {{
    background-color: {accent};
}}
QPushButton#btn_generate:hover {{ background-color: {accent_hover}; }}
QPushButton#btn_generate:pressed {{ background-color: {accent_pressed}; }}
QPushButton#btn_save {{
    background-color: {btn_save_bg};
    font-size: 13px;
    padding: 10px 20px;
}}
QPushButton#btn_save:hover {{ background-color: {btn_save_hov}; }}
QPushButton#btn_db {{
    background-color: {btn_db_bg};
}}
QPushButton#btn_db:hover {{ background-color: {btn_db_hov}; }}
QPushButton#btn_refresh {{
    background-color: #e67e22;
}}
QPushButton#btn_refresh:hover {{ background-color: #d35400; }}
QPushButton#btn_clear {{
    background-color: {btn_clr_bg};
}}
QPushButton#btn_clear:hover {{ background-color: {btn_clr_hov}; }}
QLabel#part_number_display {{
    font-size: 18px;
    font-weight: bold;
    color: {pn_display_txt};
    border: 2px solid {pn_display_brd};
    border-radius: 6px;
    padding: 10px;
    background-color: {pn_display_bg};
    qproperty-alignment: AlignCenter;
}}
QLabel#label_header {{
    font-size: 14px;
    font-weight: bold;
    color: {text_main};
    background: transparent;
}}
QTableWidget {{
    border: 1px solid {border_color};
    border-radius: 4px;
    gridline-color: {bg_widget};
    selection-background-color: {accent};
    selection-color: #ffffff;
    alternate-background-color: {row_alt};
    background-color: {bg_input};
    color: {text_main};
}}
QTableWidget::item {{
    padding: 4px 8px;
    color: {text_main};
}}
QHeaderView::section {{
    background-color: {bg_header};
    color: #ffffff;
    padding: 6px 8px;
    border: none;
    font-weight: bold;
}}
QTabWidget::pane {{
    border: 1px solid {border_color};
    border-radius: 4px;
    background: {bg_base};
}}
QTabBar::tab {{
    background: {tab_bg};
    color: {tab_txt};
    padding: 7px 16px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    margin-right: 2px;
    font-weight: bold;
}}
QTabBar::tab:selected {{
    background: {tab_sel};
    color: {tab_sel_txt};
}}
QTabBar::tab:hover:!selected {{
    background: {accent_hover};
    color: #ffffff;
}}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{
    background: {bg_widget};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {border_color};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""

PREF_PATH = "User parameter:BaseApp/Preferences/PDMWorkbench"

def _prefs():
    return FreeCAD.ParamGet(PREF_PATH)

def save_setting(key, value):
    try:
        _prefs().SetString(key, str(value))
    except Exception:
        pass

def load_setting(key, default=""):
    try:
        return _prefs().GetString(key, default)
    except Exception:
        return default


class PDMPanel(QWidget):
    """Painel principal do PDM integrado ao FreeCAD/AstoCAD."""

    def __init__(self, parent=None):
        super(PDMPanel, self).__init__(parent)
        self.current_part_number = ""
        self.current_numeric_id = ""
        self.generated = False
        self._current_records = []
        self.setStyleSheet(build_stylesheet(is_dark_theme()))
        self._build_ui()
        self._restore_settings()
        self._update_db_status()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(10, 10, 10, 10)

        header_row = QHBoxLayout()
        header = QLabel("PDM \u2014 Gerenciador de N\u00fameros de Parte")
        header.setObjectName("label_header")
        header.setAlignment(Qt.AlignCenter)
        header_row.addWidget(header, 1)
        self.btn_theme = QPushButton("\U0001f319")
        self.btn_theme.setFixedSize(32, 32)
        self.btn_theme.setToolTip("Alternar tema claro/escuro")
        self.btn_theme.setStyleSheet(
            "QPushButton { border-radius: 16px; border: 1px solid #888;"
            " font-size: 16px; padding: 0; background: transparent; }"
            "QPushButton:hover { background: rgba(128,128,128,0.2); }"
        )
        self.btn_theme.clicked.connect(self._toggle_theme)
        self._update_theme_btn()
        header_row.addWidget(self.btn_theme)
        main_layout.addLayout(header_row)

        self.lbl_db_status = QLabel("\u26a0 Banco de dados n\u00e3o configurado")
        self.lbl_db_status.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.lbl_db_status)

        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        tab_gen = QWidget()
        self.tabs.addTab(tab_gen, "\U0001f4cb  Novo N\u00famero de Parte")
        self._build_generation_tab(tab_gen)

        tab_db = QWidget()
        self.tabs.addTab(tab_db, "\U0001f5c4  Banco de Dados")
        self._build_database_tab(tab_db)

    def _build_generation_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setSpacing(10)
        layout.setContentsMargins(8, 12, 8, 8)

        grp_db = QGroupBox("Configura\u00e7\u00e3o do Banco de Dados")
        grp_db_layout = QHBoxLayout(grp_db)
        self.txt_db_path = QLineEdit()
        self.txt_db_path.setPlaceholderText("Selecione a pasta do banco de dados...")
        self.txt_db_path.setReadOnly(True)
        grp_db_layout.addWidget(self.txt_db_path)
        btn_browse = QPushButton("\U0001f4c1  Selecionar Pasta")
        btn_browse.setObjectName("btn_db")
        btn_browse.setFixedWidth(160)
        btn_browse.clicked.connect(self._browse_database)
        grp_db_layout.addWidget(btn_browse)
        layout.addWidget(grp_db)

        grp_pn = QGroupBox("Gera\u00e7\u00e3o do N\u00famero de Parte")
        grp_pn_layout = QVBoxLayout(grp_pn)

        row1 = QHBoxLayout()
        col_prefix = QVBoxLayout()
        col_prefix.addWidget(QLabel("Prefixo do Projeto:"))
        self.txt_prefix = QLineEdit()
        self.txt_prefix.setPlaceholderText("Ex: ABC")
        self.txt_prefix.setMaxLength(10)
        self.txt_prefix.textChanged.connect(self._on_prefix_changed)
        col_prefix.addWidget(self.txt_prefix)

        col_suffix = QVBoxLayout()
        col_suffix.addWidget(QLabel("Tipo de Fabrica\u00e7\u00e3o (Sufixo):"))
        self.cmb_suffix = QComboBox()
        for mfg_type in MANUFACTURING_SUFFIXES.keys():
            self.cmb_suffix.addItem(mfg_type)
        self.cmb_suffix.currentIndexChanged.connect(self._on_suffix_changed)
        col_suffix.addWidget(self.cmb_suffix)

        row1.addLayout(col_prefix, 1)
        row1.addSpacing(10)
        row1.addLayout(col_suffix, 2)
        grp_pn_layout.addLayout(row1)

        self.lbl_format_preview = QLabel("Formato: ???-XXXXXX-???")
        self.lbl_format_preview.setAlignment(Qt.AlignCenter)
        self.lbl_format_preview.setStyleSheet("font-style: italic;")
        grp_pn_layout.addWidget(self.lbl_format_preview)

        btn_generate = QPushButton("\U0001f504  Gerar N\u00famero de Parte")
        btn_generate.setObjectName("btn_generate")
        btn_generate.setMinimumHeight(38)
        btn_generate.clicked.connect(self._generate_number)
        grp_pn_layout.addWidget(btn_generate)

        self.lbl_part_number = QLabel("\u2014")
        self.lbl_part_number.setObjectName("part_number_display")
        self.lbl_part_number.setMinimumHeight(50)
        grp_pn_layout.addWidget(self.lbl_part_number)
        layout.addWidget(grp_pn)

        grp_data = QGroupBox("Dados do Item")
        grp_data_layout = QVBoxLayout(grp_data)

        def labeled_row(lbl_text, widget):
            row = QHBoxLayout()
            lbl = QLabel(lbl_text)
            lbl.setFixedWidth(90)
            row.addWidget(lbl)
            row.addWidget(widget)
            return row

        self.txt_project = QLineEdit()
        self.txt_project.setPlaceholderText("Nome ou c\u00f3digo do projeto")
        grp_data_layout.addLayout(labeled_row("Projeto:", self.txt_project))

        self.txt_title = QLineEdit()
        self.txt_title.setPlaceholderText("T\u00edtulo do componente")
        grp_data_layout.addLayout(labeled_row("T\u00edtulo:", self.txt_title))

        self.txt_author = QLineEdit()
        self.txt_author.setPlaceholderText("Nome do respons\u00e1vel")
        try:
            import getpass
            self.txt_author.setText(getpass.getuser())
        except Exception:
            pass
        grp_data_layout.addLayout(labeled_row("Criado por:", self.txt_author))

        row_rev = QHBoxLayout()
        lbl_rev = QLabel("Revis\u00e3o:")
        lbl_rev.setFixedWidth(90)
        row_rev.addWidget(lbl_rev)
        self.cmb_revision = QComboBox()
        for rev in ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]:
            self.cmb_revision.addItem(rev)
        row_rev.addWidget(self.cmb_revision)
        row_rev.addSpacing(16)
        row_rev.addWidget(QLabel("Status:"))
        self.cmb_status = QComboBox()
        for st in ["Em Desenvolvimento", "Em Revis\u00e3o", "Aprovado", "Obsoleto", "Em Espera"]:
            self.cmb_status.addItem(st)
        row_rev.addWidget(self.cmb_status)
        grp_data_layout.addLayout(row_rev)

        grp_data_layout.addWidget(QLabel("Descri\u00e7\u00e3o:"))
        self.txt_description = QTextEdit()
        self.txt_description.setPlaceholderText("Descri\u00e7\u00e3o detalhada do componente...")
        self.txt_description.setMaximumHeight(70)
        grp_data_layout.addWidget(self.txt_description)
        layout.addWidget(grp_data)

        btn_layout = QHBoxLayout()
        btn_clear = QPushButton("\U0001f5d1  Limpar")
        btn_clear.setObjectName("btn_clear")
        btn_clear.clicked.connect(self._clear_form)
        btn_layout.addWidget(btn_clear)
        btn_layout.addStretch()

        self.btn_save_file = QPushButton("\U0001f4e5  Salvar Pe\u00e7a no PDM")
        self.btn_save_file.setObjectName("btn_db")
        self.btn_save_file.setMinimumHeight(42)
        self.btn_save_file.setToolTip("Salva o arquivo .FCStd atual na pasta 3D do PDM e registra no banco")
        self.btn_save_file.clicked.connect(self._save_piece_to_pdm)
        btn_layout.addWidget(self.btn_save_file)

        self.btn_save = QPushButton("\U0001f4be  Salvar no PDM")
        self.btn_save.setObjectName("btn_save")
        self.btn_save.setMinimumHeight(42)
        self.btn_save.setMinimumWidth(160)
        self.btn_save.setToolTip("Registra o n\u00famero de parte no banco de dados sem mover o arquivo")
        self.btn_save.clicked.connect(self._save_record)
        btn_layout.addWidget(self.btn_save)
        layout.addLayout(btn_layout)
        layout.addStretch()

        self._update_format_preview()

    def _build_database_tab(self, parent):
        layout = QVBoxLayout(parent)
        layout.setSpacing(8)
        layout.setContentsMargins(8, 12, 8, 8)

        # Barra de busca
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("\U0001f50d  Buscar:"))
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Buscar por n\u00famero, projeto, t\u00edtulo...")
        self.txt_search.textChanged.connect(self._search_records)
        search_layout.addWidget(self.txt_search)
        btn_refresh = QPushButton("\u21bb  Atualizar")
        btn_refresh.setObjectName("btn_refresh")
        btn_refresh.clicked.connect(self._refresh_table)
        search_layout.addWidget(btn_refresh)
        layout.addLayout(search_layout)

        # Tabela
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "N\u00famero de Parte", "Projeto", "T\u00edtulo",
            "Fabrica\u00e7\u00e3o", "Revis\u00e3o", "Status", "Criado por", "Data"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.ExtendedSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSortingEnabled(True)
        self.table.itemSelectionChanged.connect(self._on_table_selection_changed)
        layout.addWidget(self.table)

        # Painel de detalhes da peça selecionada
        self.grp_detail = QGroupBox("Pe\u00e7a Selecionada")
        grp_detail_layout = QVBoxLayout(self.grp_detail)

        self.lbl_selected_pn = QLabel("\u2014")
        self.lbl_selected_pn.setObjectName("part_number_display")
        self.lbl_selected_pn.setMinimumHeight(38)
        grp_detail_layout.addWidget(self.lbl_selected_pn)

        # Caminho do arquivo
        file_row = QHBoxLayout()
        self.lbl_file_path = QLabel("Sem arquivo vinculado")
        self.lbl_file_path.setStyleSheet("font-size: 11px; font-style: italic;")
        self.lbl_file_path.setWordWrap(True)
        file_row.addWidget(self.lbl_file_path, 1)
        grp_detail_layout.addLayout(file_row)

        # Botões de ação
        btn_row = QHBoxLayout()

        self.btn_open_file = QPushButton("\U0001f4c2  Abrir Pe\u00e7a")
        self.btn_open_file.setObjectName("btn_generate")
        self.btn_open_file.setMinimumHeight(36)
        self.btn_open_file.setEnabled(False)
        self.btn_open_file.clicked.connect(self._open_selected_file)
        btn_row.addWidget(self.btn_open_file)

        self.btn_link_file = QPushButton("\U0001f517  Vincular Arquivo .FCStd")
        self.btn_link_file.setObjectName("btn_db")
        self.btn_link_file.setMinimumHeight(36)
        self.btn_link_file.setEnabled(False)
        self.btn_link_file.clicked.connect(self._link_file_to_selected)
        btn_row.addWidget(self.btn_link_file)

        self.btn_link_current = QPushButton("\u2b07  Vincular Documento Atual")
        self.btn_link_current.setObjectName("btn_refresh")
        self.btn_link_current.setMinimumHeight(36)
        self.btn_link_current.setEnabled(False)
        self.btn_link_current.clicked.connect(self._link_current_document)
        btn_row.addWidget(self.btn_link_current)

        grp_detail_layout.addLayout(btn_row)

        # Segunda linha: montagem
        asm_row = QHBoxLayout()

        self.btn_insert_assembly = QPushButton("\U0001f9e9  Inserir na Montagem Ativa")
        self.btn_insert_assembly.setObjectName("btn_generate")
        self.btn_insert_assembly.setMinimumHeight(36)
        self.btn_insert_assembly.setEnabled(False)
        self.btn_insert_assembly.setToolTip("Insere a pe\u00e7a selecionada na montagem atualmente aberta")
        self.btn_insert_assembly.clicked.connect(self._insert_into_active_assembly)
        asm_row.addWidget(self.btn_insert_assembly)

        self.btn_new_assembly = QPushButton("\U0001f3d7  Nova Montagem")
        self.btn_new_assembly.setObjectName("btn_db")
        self.btn_new_assembly.setMinimumHeight(36)
        self.btn_new_assembly.setToolTip("Cria uma nova montagem e insere as pe\u00e7as selecionadas")
        self.btn_new_assembly.clicked.connect(self._new_assembly)
        asm_row.addWidget(self.btn_new_assembly)

        grp_detail_layout.addLayout(asm_row)

        # Terceira linha: exportação Sheet Metal
        dxf_row = QHBoxLayout()

        self.btn_export_dxf = QPushButton("📐  Exportar Montagem para DXF")
        self.btn_export_dxf.setObjectName("btn_save")
        self.btn_export_dxf.setMinimumHeight(36)
        self.btn_export_dxf.setToolTip(
            "Varre a montagem ativa recursivamente, desdobra componentes Sheet Metal "
            "e exporta cada um como DXF na pasta PDM/DXF/"
        )
        self.btn_export_dxf.clicked.connect(self._export_assembly_dxf)
        dxf_row.addWidget(self.btn_export_dxf)

        grp_detail_layout.addLayout(dxf_row)
        layout.addWidget(self.grp_detail)

        self.lbl_stats = QLabel("Total de registros: 0")
        self.lbl_stats.setStyleSheet("font-size: 11px; font-style: italic;")
        layout.addWidget(self.lbl_stats)

        # Guarda os registros atuais para acessar dados completos pela linha selecionada
        self._current_records = []

    # ---------------------------------------------------------------

    def _update_theme_btn(self):
        """Atualiza o icone do botao de tema conforme o estado atual."""
        dark = is_dark_theme()
        self.btn_theme.setText("\U00002600" if dark else "\U0001f319")
        self.btn_theme.setToolTip(
            "Mudar para tema claro" if dark else "Mudar para tema escuro"
        )

    def _toggle_theme(self):
        """Alterna entre tema claro e escuro, salva e reaplica."""
        dark = is_dark_theme()
        set_theme(not dark)
        self.setStyleSheet(build_stylesheet(not dark))
        self._update_theme_btn()
        # Reaplica cores da tabela se ela ja tiver dados
        if hasattr(self, "_current_records") and self._current_records:
            self._populate_table(self._current_records)

    def _restore_settings(self):
        """Restaura configurações salvas (pasta do BD, projeto padrão)."""
        db_path = load_setting("db_path")
        if db_path and os.path.isdir(db_path):
            _db.set_database_path(db_path)
            self.txt_db_path.setText(db_path)
            self._refresh_table()
        project = load_setting("last_project")
        if project:
            self.txt_project.setText(project)

    def _browse_database(self):
        start = _db.db_path or os.path.expanduser("~")
        folder = QFileDialog.getExistingDirectory(
            self, "Selecionar Pasta do Banco de Dados PDM",
            start, QFileDialog.ShowDirsOnly
        )
        if folder:
            self.txt_db_path.setText(folder)
            _db.set_database_path(folder)
            save_setting("db_path", folder)
            self._update_db_status()
            self._refresh_table()
            FreeCAD.Console.PrintMessage(f"PDM: Banco configurado em: {folder}\n")

    def _update_db_status(self):
        if _db.is_configured():
            self.lbl_db_status.setText(
                f"\u2705  {os.path.basename(_db.db_file)}  \u2014  {os.path.dirname(_db.db_file)}"
            )
            self.lbl_db_status.setStyleSheet("color: #27ae60; font-size: 11px; font-style: italic;")
            if _db.db_path:
                self.txt_db_path.setText(_db.db_path)
        else:
            self.lbl_db_status.setText("\u26a0  Banco de dados n\u00e3o configurado \u2014 selecione uma pasta")
            self.lbl_db_status.setStyleSheet("color: #e74c3c; font-size: 11px; font-style: italic;")

    def _on_prefix_changed(self, text):
        self._update_format_preview()
        if self.generated:
            self.lbl_part_number.setText("\u2014")
            self.generated = False

    def _on_suffix_changed(self, index):
        self._update_format_preview()
        if self.generated:
            self.lbl_part_number.setText("\u2014")
            self.generated = False

    def _update_format_preview(self):
        prefix = self.txt_prefix.text().upper().strip() or "???"
        suffix = MANUFACTURING_SUFFIXES.get(self.cmb_suffix.currentText(), "???")
        self.lbl_format_preview.setText(f"Formato: {prefix}-XXXXXX-{suffix}")

    def _generate_number(self):
        if not _db.is_configured():
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "Configure o banco de dados primeiro!\nClique em 'Selecionar Pasta'.")
            return
        prefix = self.txt_prefix.text().upper().strip()
        if not prefix:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Informe o prefixo do projeto!")
            self.txt_prefix.setFocus()
            return
        suffix = MANUFACTURING_SUFFIXES.get(self.cmb_suffix.currentText(), "MAC")
        try:
            part_number, numeric_id = _db.generate_unique_number(prefix, suffix)
            self.current_part_number = part_number
            self.current_numeric_id = numeric_id
            self.generated = True
            self.lbl_part_number.setText(part_number)
            FreeCAD.Console.PrintMessage(f"PDM: N\u00famero gerado: {part_number}\n")
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro", str(e))

    def _get_3d_folder(self):
        """Retorna (criando se necessário) a pasta 3D dentro do banco de dados."""
        if not _db.is_configured():
            return None
        folder_3d = os.path.join(_db.db_path, "3D")
        os.makedirs(folder_3d, exist_ok=True)
        return folder_3d

    def _rename_bodies(self, doc, part_number):
        """
        Renomeia corpos (Body/Part) do documento para o número de parte.
        1 corpo  → ABC-123456-MAC
        N corpos → ABC-123456-MAC_1, ABC-123456-MAC_2 ...
        Retorna lista de nomes aplicados.
        """
        bodies = [obj for obj in doc.Objects
                  if obj.TypeId in ("PartDesign::Body", "App::Part", "Part::Feature")
                  and not obj.TypeId.startswith("PartDesign::Feature")]
        # Fallback: qualquer objeto que pareça um sólido raiz
        if not bodies:
            bodies = [obj for obj in doc.Objects
                      if hasattr(obj, "Shape") and obj.TypeId not in
                      ("PartDesign::Feature",)]

        renamed = []
        for i, body in enumerate(bodies):
            new_label = part_number if len(bodies) == 1 else f"{part_number}_{i+1}"
            body.Label = new_label
            renamed.append(new_label)
            FreeCAD.Console.PrintMessage(f"PDM: Corpo renomeado para '{new_label}'\n")

        if renamed:
            doc.recompute()
        return renamed

    def _save_piece_to_pdm(self):
        """
        Renomeia corpos, salva o .FCStd na pasta 3D e registra no banco.
        """
        if not _db.is_configured():
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Configure o banco de dados primeiro!")
            return
        if not self.generated or not self.current_part_number:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "Gere um n\u00famero de parte antes de salvar a pe\u00e7a!")
            return

        project = self.txt_project.text().strip()
        title   = self.txt_title.text().strip()
        if not project:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Informe o projeto!")
            self.txt_project.setFocus()
            return
        if not title:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Informe o t\u00edtulo do componente!")
            self.txt_title.setFocus()
            return

        # Usa montagem pendente se existir, senão documento ativo
        pending_doc  = getattr(self, "_pending_asm_doc", None)
        pending_temp = getattr(self, "_pending_asm_temp_path", None)
        try:
            doc = pending_doc or FreeCAD.ActiveDocument
        except Exception:
            doc = None

        if not doc:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "Nenhum documento aberto no AstoCAD.\n"
                "Abra ou crie uma pe\u00e7a antes de salvar no PDM.")
            return

        folder_3d = self._get_3d_folder()
        dest_path = os.path.join(folder_3d, f"{self.current_part_number}.FCStd")

        if os.path.exists(dest_path):
            resp = QMessageBox.question(self, "PDM \u2014 Arquivo j\u00e1 existe",
                f"J\u00e1 existe um arquivo:\n{dest_path}\n\nDeseja substituir?",
                QMessageBox.Yes | QMessageBox.No)
            if resp != QMessageBox.Yes:
                return

        # ── Renomeia corpos (apenas para peças, não montagens) ──
        renamed = []
        if pending_doc is None:
            renamed = self._rename_bodies(doc, self.current_part_number)

        try:
            if pending_temp and os.path.exists(pending_temp):
                # Montagem temp: salva com novo nome e move para pasta 3D
                doc.saveAs(dest_path)
                try:
                    os.remove(pending_temp)
                except Exception:
                    pass
            else:
                doc.saveAs(dest_path)
            FreeCAD.Console.PrintMessage(f"PDM: Arquivo salvo em {dest_path}\n")
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro ao Salvar",
                f"N\u00e3o foi poss\u00edvel salvar o arquivo:\n{e}")
            return

        suffix_key = self.cmb_suffix.currentText()
        suffix     = MANUFACTURING_SUFFIXES.get(suffix_key, "MAC")
        data = {
            "part_number":      self.current_part_number,
            "prefix":           self.txt_prefix.text().upper().strip(),
            "numeric_id":       self.current_numeric_id,
            "suffix":           suffix,
            "project":          project,
            "title":            title,
            "description":      self.txt_description.toPlainText().strip(),
            "manufacturing_type": suffix_key,
            "created_by":       self.txt_author.text().strip(),
            "revision":         self.cmb_revision.currentText(),
            "status":           self.cmb_status.currentText(),
            "freecad_file":     dest_path,
        }
        try:
            _db.save_record(data)
            save_setting("last_project", project)
            bodies_info = "\n".join(f"    • {n}" for n in renamed) if renamed else "    (nenhum corpo encontrado)"
            QMessageBox.information(self, "PDM \u2014 Pe\u00e7a Salva!",
                f"Pe\u00e7a registrada com sucesso!\n\n"
                f"  N\u00famero : {self.current_part_number}\n"
                f"  Arquivo  : {dest_path}\n"
                f"  Projeto  : {project}\n"
                f"  T\u00edtulo   : {title}\n\n"
                f"Corpos renomeados:\n{bodies_info}")
            FreeCAD.Console.PrintMessage(f"PDM: Registrado \u2014 {self.current_part_number}\n")
            self._pending_asm_doc = None
            self._pending_asm_temp_path = None
            self._refresh_table()
            self._clear_form()
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro ao Registrar", str(e))

    def _save_record(self):
        if not _db.is_configured():
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Configure o banco de dados antes de salvar!")
            return
        if not self.generated or not self.current_part_number:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Gere um n\u00famero de parte antes de salvar!")
            return
        project = self.txt_project.text().strip()
        title = self.txt_title.text().strip()
        if not project:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Informe o projeto!")
            self.txt_project.setFocus()
            return
        if not title:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Informe o t\u00edtulo do componente!")
            self.txt_title.setFocus()
            return

        freecad_file = ""
        try:
            doc = FreeCAD.ActiveDocument
            if doc and doc.FileName:
                freecad_file = doc.FileName
        except Exception:
            pass

        suffix_key = self.cmb_suffix.currentText()
        suffix = MANUFACTURING_SUFFIXES.get(suffix_key, "MAC")
        data = {
            "part_number": self.current_part_number,
            "prefix": self.txt_prefix.text().upper().strip(),
            "numeric_id": self.current_numeric_id,
            "suffix": suffix,
            "project": project,
            "title": title,
            "description": self.txt_description.toPlainText().strip(),
            "manufacturing_type": suffix_key,
            "created_by": self.txt_author.text().strip(),
            "revision": self.cmb_revision.currentText(),
            "status": self.cmb_status.currentText(),
            "freecad_file": freecad_file,
        }
        try:
            _db.save_record(data)
            QMessageBox.information(self, "PDM \u2014 Salvo!",
                f"Registro salvo com sucesso:\n\n  {self.current_part_number}\n\n"
                f"  Projeto: {project}\n  T\u00edtulo: {title}")
            FreeCAD.Console.PrintMessage(f"PDM: Salvo \u2014 {self.current_part_number}\n")
            save_setting("last_project", project)
            self._refresh_table()
            self._clear_form()
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro ao Salvar", str(e))

    def _clear_form(self):
        self.txt_prefix.clear()
        self.txt_project.clear()
        self.txt_title.clear()
        self.txt_description.clear()
        self.cmb_suffix.setCurrentIndex(0)
        self.cmb_revision.setCurrentIndex(0)
        self.cmb_status.setCurrentIndex(0)
        self.lbl_part_number.setText("\u2014")
        self.current_part_number = ""
        self.current_numeric_id = ""
        self.generated = False
        self._update_format_preview()

    def _refresh_table(self):
        query = self.txt_search.text() if hasattr(self, "txt_search") else ""
        records = _db.search_records(query) if _db.is_configured() else []
        self._populate_table(records)
        stats = _db.get_stats() if _db.is_configured() else {"total": 0}
        self.lbl_stats.setText(
            f"Total de registros: {stats.get('total', 0)}  |  "
            f"Arquivo: {os.path.basename(_db.db_file) if _db.db_file else 'N/A'}"
        )

    def _search_records(self, query):
        records = _db.search_records(query) if _db.is_configured() else []
        self._populate_table(records)

    def _on_table_selection_changed(self):
        """Atualiza o painel de detalhes ao selecionar uma linha."""
        selected = self.table.selectedItems()
        if not selected:
            self.lbl_selected_pn.setText("\u2014")
            self.lbl_file_path.setText("Sem arquivo vinculado")
            self.btn_open_file.setEnabled(False)
            self.btn_link_file.setEnabled(False)
            self.btn_link_current.setEnabled(False)
            return

        row = self.table.currentRow()
        if row < 0 or row >= len(self._current_records):
            return

        record = self._current_records[row]
        pn = record.get("part_number", "")
        self.lbl_selected_pn.setText(pn)

        file_path = record.get("freecad_file", "").strip()
        if file_path and os.path.exists(file_path):
            self.lbl_file_path.setText(f"\U0001f4c4  {file_path}")
            self.lbl_file_path.setStyleSheet("font-size: 11px; color: #27ae60;")
            self.btn_open_file.setEnabled(True)
        elif file_path:
            self.lbl_file_path.setText(f"\u26a0  Arquivo n\u00e3o encontrado:\n{file_path}")
            self.lbl_file_path.setStyleSheet("font-size: 11px; color: #e67e22;")
            self.btn_open_file.setEnabled(False)
        else:
            self.lbl_file_path.setText("Sem arquivo vinculado")
            self.lbl_file_path.setStyleSheet("font-size: 11px; font-style: italic;")
            self.btn_open_file.setEnabled(False)

        self.btn_link_file.setEnabled(True)
        self.btn_link_current.setEnabled(True)
        # Habilita inserir na montagem se arquivo existe
        self.btn_insert_assembly.setEnabled(
            bool(file_path and os.path.exists(file_path))
        )

    def _get_selected_record(self):
        """Retorna o registro completo da linha selecionada ou None."""
        row = self.table.currentRow()
        if row < 0 or row >= len(self._current_records):
            return None
        return self._current_records[row]

    def _open_selected_file(self):
        """Abre o arquivo .FCStd vinculado ao registro selecionado."""
        record = self._get_selected_record()
        if not record:
            return

        file_path = record.get("freecad_file", "").strip()
        if not file_path:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Nenhum arquivo vinculado a esta pe\u00e7a.")
            return

        if not os.path.exists(file_path):
            QMessageBox.warning(
                self, "PDM \u2014 Arquivo n\u00e3o encontrado",
                f"O arquivo abaixo n\u00e3o foi encontrado:\n\n{file_path}\n\n"
                "Use 'Vincular Arquivo' para atualizar o caminho."
            )
            return

        try:
            FreeCAD.Console.PrintMessage(f"PDM: Abrindo {file_path}\n")
            # Abre o documento no FreeCAD/AstoCAD
            doc = FreeCAD.openDocument(file_path)
            if doc:
                FreeCADGui.ActiveDocument = FreeCADGui.getDocument(doc.Name)
                FreeCADGui.SendMsgToActiveView("ViewFit")
        except Exception as e:
            # Fallback: tenta via subprocess do sistema operacional
            try:
                import subprocess, sys
                if sys.platform == "win32":
                    os.startfile(file_path)
                else:
                    subprocess.Popen(["xdg-open", file_path])
            except Exception as e2:
                QMessageBox.critical(self, "PDM \u2014 Erro ao Abrir",
                    f"Erro principal: {e}\nErro alternativo: {e2}")

    def _link_file_to_selected(self):
        """Abre diálogo para selecionar um .FCStd e vincula ao registro selecionado."""
        record = self._get_selected_record()
        if not record:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Selecione uma pe\u00e7a na tabela primeiro.")
            return

        start_dir = os.path.dirname(record.get("freecad_file", "") or os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"Vincular arquivo a {record['part_number']}",
            start_dir,
            "FreeCAD / AstoCAD (*.FCStd);;Todos os arquivos (*)"
        )

        if not file_path:
            return

        try:
            _db.update_freecad_file(record["part_number"], file_path)
            FreeCAD.Console.PrintMessage(
                f"PDM: Vinculado {record['part_number']} -> {file_path}\n"
            )
            self._refresh_table()
            QMessageBox.information(
                self, "PDM \u2014 Vinculado!",
                f"Arquivo vinculado com sucesso:\n\n"
                f"  {record['part_number']}\n  {file_path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro", str(e))

    def _link_current_document(self):
        """Vincula o documento atualmente aberto no AstoCAD ao registro selecionado."""
        record = self._get_selected_record()
        if not record:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o", "Selecione uma pe\u00e7a na tabela primeiro.")
            return

        try:
            doc = FreeCAD.ActiveDocument
            if not doc or not doc.FileName:
                QMessageBox.warning(
                    self, "PDM \u2014 Aten\u00e7\u00e3o",
                    "Nenhum documento aberto ou documento ainda n\u00e3o foi salvo.\n"
                    "Salve o arquivo primeiro (Ctrl+S) e tente novamente."
                )
                return

            file_path = doc.FileName
            _db.update_freecad_file(record["part_number"], file_path)
            FreeCAD.Console.PrintMessage(
                f"PDM: Vinculado {record['part_number']} -> {file_path}\n"
            )
            self._refresh_table()
            QMessageBox.information(
                self, "PDM \u2014 Vinculado!",
                f"Documento atual vinculado com sucesso:\n\n"
                f"  {record['part_number']}\n  {file_path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro", str(e))


    def _get_selected_files(self):
        """Retorna lista de (part_number, file_path) das linhas selecionadas com arquivo válido."""
        result = []
        for idx in self.table.selectionModel().selectedRows():
            row = idx.row()
            if row < len(self._current_records):
                rec = self._current_records[row]
                fp  = rec.get("freecad_file", "").strip()
                if fp and os.path.exists(fp):
                    result.append((rec.get("part_number", ""), fp))
        return result

    def _get_temp_folder(self):
        """Retorna (criando se necessário) a pasta temp dentro do BD."""
        temp = os.path.join(_db.db_path, "temp")
        os.makedirs(temp, exist_ok=True)
        return temp

    def _ensure_assembly_workbench(self):
        """Ativa a bancada Assembly se necessário e aguarda."""
        try:
            if FreeCADGui.activeWorkbench().name() != "AssemblyWorkbench":
                FreeCADGui.activateWorkbench("AssemblyWorkbench")
                # Processa eventos para a bancada carregar
                try:
                    from PySide2.QtWidgets import QApplication
                except ImportError:
                    try:
                        from PySide6.QtWidgets import QApplication
                    except ImportError:
                        from PySide.QtGui import QApplication
                QApplication.processEvents()
        except Exception as e:
            FreeCAD.Console.PrintWarning(f"PDM: Não foi possível ativar Assembly: {e}\n")

    def _insert_part_into_doc(self, asm_doc, part_number, file_path):
        """
        Insere um .FCStd como componente na montagem via API interna do Assembly nativo.
        O arquivo de montagem JÁ DEVE ESTAR SALVO no disco antes de chamar este método.
        Retorna True em caso de sucesso.
        """
        FreeCAD.Console.PrintMessage(f"PDM: Inserindo '{part_number}' em '{asm_doc.Name}'...\n")

        # ── Método 1: API interna do Assembly nativo (FreeCAD 1.0+) ──
        try:
            import AssemblyCmd
            AssemblyCmd.CommandInsertLink.insert(file_path, asm_doc)
            asm_doc.recompute()
            FreeCAD.Console.PrintMessage(f"PDM: '{part_number}' inserido via AssemblyCmd.\n")
            return True
        except Exception as e1:
            FreeCAD.Console.PrintWarning(f"PDM: AssemblyCmd falhou: {e1}\n")

        # ── Método 2: App::Link direto ──
        try:
            # Abre o documento fonte silenciosamente se ainda não estiver aberto
            src_doc = None
            for d in FreeCAD.listDocuments().values():
                if d.FileName == file_path:
                    src_doc = d
                    break
            if src_doc is None:
                src_doc = FreeCAD.openDocument(file_path, hidden=True)

            # Encontra o objeto raiz (Body, Part ou primeiro com Shape)
            src_obj = None
            for obj in src_doc.Objects:
                if obj.TypeId in ("PartDesign::Body", "App::Part"):
                    src_obj = obj
                    break
            if src_obj is None:
                for obj in src_doc.Objects:
                    if hasattr(obj, "Shape"):
                        src_obj = obj
                        break

            if src_obj is None:
                FreeCAD.Console.PrintWarning(f"PDM: Nenhum sólido em '{file_path}'.\n")
                return False

            link = asm_doc.addObject("App::Link", part_number)
            link.setLink(src_obj)
            link.Label = part_number
            link.Label2 = part_number

            # Coloca dentro do container Assembly se existir
            for obj in asm_doc.Objects:
                if obj.TypeId in ("Assembly::AssemblyObject", "App::DocumentObjectGroup"):
                    try:
                        obj.addObject(link)
                    except Exception:
                        pass
                    break

            asm_doc.recompute()
            FreeCAD.Console.PrintMessage(f"PDM: '{part_number}' inserido via App::Link.\n")
            return True

        except Exception as e2:
            FreeCAD.Console.PrintWarning(f"PDM: App::Link falhou para '{part_number}': {e2}\n")
            return False

    def _create_and_save_assembly_doc(self, name, save_path):
        """
        Cria um documento de montagem, salva no disco (obrigatório para o Assembly nativo
        aceitar componentes) e retorna o documento.
        """
        self._ensure_assembly_workbench()

        asm_doc = FreeCAD.newDocument(name)
        FreeCADGui.ActiveDocument = FreeCADGui.getDocument(asm_doc.Name)

        # Cria o container Assembly
        try:
            FreeCADGui.runCommand("Assembly_CreateAssembly", 0)
        except Exception:
            try:
                asm_doc.addObject("Assembly::AssemblyObject", "Assembly")
            except Exception:
                pass

        asm_doc.recompute()

        # SALVA antes de inserir qualquer componente — exigência do Assembly nativo
        asm_doc.saveAs(save_path)
        FreeCAD.Console.PrintMessage(f"PDM: Montagem salva em '{save_path}'.\n")
        return asm_doc

    def _insert_into_active_assembly(self):
        """Insere a(s) peça(s) selecionada(s) na montagem/documento ativo."""
        files = self._get_selected_files()
        if not files:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "Selecione pelo menos uma pe\u00e7a com arquivo vinculado na tabela.")
            return

        try:
            asm_doc = FreeCAD.ActiveDocument
        except Exception:
            asm_doc = None

        if not asm_doc:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "Nenhuma montagem aberta.\nAbra ou crie uma montagem primeiro.")
            return

        if not asm_doc.FileName:
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "A montagem precisa estar salva no disco antes de receber componentes.\n\n"
                "Salve o arquivo (Ctrl+S) e tente novamente.")
            return

        self._ensure_assembly_workbench()
        inserted, failed = [], []

        for pn, fp in files:
            ok = self._insert_part_into_doc(asm_doc, pn, fp)
            (inserted if ok else failed).append(pn)

        lines = []
        if inserted:
            lines.append("Pe\u00e7as inseridas com sucesso:")
            lines += [f"  \u2022 {p}" for p in inserted]
        if failed:
            if lines:
                lines.append("")
            lines.append("N\u00e3o foi poss\u00edvel inserir (tente manualmente):")
            lines += [f"  \u2022 {p}" for p in failed]

        QMessageBox.information(self, "PDM \u2014 Montagem", "\n".join(lines))

    def _new_assembly(self):
        """
        Cria nova montagem, salva imediatamente na pasta temp (necessário para o
        Assembly nativo aceitar componentes), insere as peças selecionadas e
        pergunta se promove para o PDM ou mantém como temporária.
        """
        if not _db.is_configured():
            QMessageBox.warning(self, "PDM \u2014 Aten\u00e7\u00e3o",
                "Configure o banco de dados antes de criar uma montagem.")
            return

        files = self._get_selected_files()

        from datetime import datetime
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        name = f"TEMP_{ts}"
        temp_path = os.path.join(self._get_temp_folder(), f"{name}.FCStd")

        try:
            asm_doc = self._create_and_save_assembly_doc(name, temp_path)
        except Exception as e:
            QMessageBox.critical(self, "PDM \u2014 Erro", f"Erro ao criar montagem:\n{e}")
            return

        # Insere peças selecionadas
        inserted, failed = [], []
        for pn, fp in files:
            ok = self._insert_part_into_doc(asm_doc, pn, fp)
            (inserted if ok else failed).append(pn)

        # Salva com os componentes
        try:
            asm_doc.save()
        except Exception:
            pass

        # Monta mensagem e pergunta
        lines = [f"Montagem tempor\u00e1ria criada em:\n  {temp_path}"]
        if inserted:
            lines.append("\nPe\u00e7as inseridas:")
            lines += [f"  \u2022 {p}" for p in inserted]
        if failed:
            lines.append("\nN\u00e3o inseridos automaticamente:")
            lines += [f"  \u2022 {p}" for p in failed]
        lines.append("\nDeseja registrar esta montagem no PDM?\n"
                     "(N\u00e3o = manter como tempor\u00e1ria na pasta /temp)")

        resp = QMessageBox.question(self, "PDM \u2014 Salvar Montagem?",
            "\n".join(lines), QMessageBox.Yes | QMessageBox.No)

        if resp == QMessageBox.Yes:
            # Pré-preenche a aba de geração com sufixo ASM
            self.tabs.setCurrentIndex(0)
            for i in range(self.cmb_suffix.count()):
                txt = self.cmb_suffix.itemText(i)
                if "ASM" in txt.upper() or "Montagem" in txt:
                    self.cmb_suffix.setCurrentIndex(i)
                    break
            self._pending_asm_doc = asm_doc
            self._pending_asm_temp_path = temp_path
            QMessageBox.information(self, "PDM \u2014 Pr\u00f3ximo passo",
                "Gere o n\u00famero de parte e preencha os dados.\n"
                "Clique em '\U0001f4e5 Salvar Pe\u00e7a no PDM' para registrar a montagem.")
        else:
            self._pending_asm_doc = None
            self._pending_asm_temp_path = None
            FreeCAD.Console.PrintMessage(f"PDM: Montagem tempor\u00e1ria mantida em '{temp_path}'.\n")



    # ── DXF / Sheet Metal ─────────────────────────────────────────────


    # ── DXF / Sheet Metal ────────────────────────────────────────────

    def _get_dxf_folder(self):
        folder = os.path.join(_db.db_path, "DXF")
        os.makedirs(folder, exist_ok=True)
        return folder

    def _is_sheet_metal(self, obj):
        """
        Detecta Sheet Metal da bancada shaise/FreeCAD_SheetMetal.

        Na versao instalada via AstoCAD/FreeCAD, os features SM sao registrados
        como PartDesign::FeaturePython com proxy Python interno.
        O identificador confiavel e exclusivo e:
          - TypeId == "PartDesign::FeaturePython"
          - Label == "BaseShape"   (nome fixo criado pela bancada)

        Tambem tenta o prefixo SheetMetal:: para versoes que o exponham diretamente.
        """
        def check_children(parent_obj):
            children = []
            if hasattr(parent_obj, "Group"):
                children = list(parent_obj.Group)
            elif hasattr(parent_obj, "OutList"):
                children = list(parent_obj.OutList)
            for child in children:
                # Prefixo direto (algumas versoes/builds)
                if child.TypeId.startswith("SheetMetal::"):
                    return True
                # FeaturePython com Label "BaseShape" — exclusivo do SM shaise
                if (child.TypeId == "PartDesign::FeaturePython"
                        and child.Label == "BaseShape"):
                    return True
            return False

        # Objeto direto
        if obj.TypeId.startswith("SheetMetal::"):
            return True
        if (obj.TypeId == "PartDesign::FeaturePython"
                and obj.Label == "BaseShape"):
            return True

        # Filhos diretos
        if check_children(obj):
            return True

        return False

    def _get_base_shape_obj(self, body):
        """
        Retorna o objeto BaseShape dentro de um Body Sheet Metal, ou None.
        Usado para selecionar o objeto correto para o Unfold.
        """
        children = []
        if hasattr(body, "Group"):
            children = list(body.Group)
        elif hasattr(body, "OutList"):
            children = list(body.OutList)
        for child in children:
            if child.TypeId.startswith("SheetMetal::"):
                return child
            if (child.TypeId == "PartDesign::FeaturePython"
                    and child.Label == "BaseShape"):
                return child
        return None

    def _collect_sheet_metal_objects(self, doc):
        """
        Retorna lista de (label, body_obj) para cada Body Sheet Metal no documento.
        Busca apenas em PartDesign::Body — que e onde o Shape planificavel esta.
        Evita duplicatas: objetos de nivel raiz que ja sao filhos de um Body
        aparecem duas vezes no doc.Objects; usamos o Body como referencia unica.
        """
        results = []
        seen = set()
        for obj in doc.Objects:
            if obj.TypeId == "PartDesign::Body":
                if obj.Name not in seen and self._is_sheet_metal(obj):
                    seen.add(obj.Name)
                    results.append((obj.Label, obj))
        return results

    def _collect_links_recursive(self, doc, visited=None):
        if visited is None:
            visited = set()
        results = []
        for obj in doc.Objects:
            if obj.TypeId in ("App::Link", "App::LinkGroup"):
                try:
                    linked = obj.LinkedObject
                    if linked is None:
                        continue
                    src_doc = linked.Document
                    fp = src_doc.FileName
                    if fp and fp not in visited:
                        visited.add(fp)
                        results.append((obj.Label, fp))
                        results += self._collect_links_recursive(src_doc, visited)
                except Exception as e:
                    FreeCAD.Console.PrintWarning("PDM DXF: Erro link: " + str(e) + "\n")
            elif obj.TypeId == "Assembly::AssemblyObject":
                try:
                    for child in (obj.Group if hasattr(obj, "Group") else []):
                        if child.TypeId in ("App::Link", "App::LinkGroup"):
                            linked = child.LinkedObject
                            if linked is None:
                                continue
                            src_doc = linked.Document
                            fp = src_doc.FileName
                            if fp and fp not in visited:
                                visited.add(fp)
                                results.append((child.Label, fp))
                                results += self._collect_links_recursive(src_doc, visited)
                except Exception as e:
                    FreeCAD.Console.PrintWarning("PDM DXF: Erro Assembly: " + str(e) + "\n")
        return results

    def _unfold_and_export_dxf(self, sm_obj, doc, label, dxf_path):
        """
        Desdobra um Body Sheet Metal e exporta como DXF.
        sm_obj e sempre um PartDesign::Body com BaseShape dentro.

        Metodo 1: API direta do SheetMetalUnfoldCmd (sem GUI)
        Metodo 2: SheetMetal_Unfold via comando (cria objeto Unfold no doc)
        Metodo 3: Faces planas do Shape como fallback
        """
        # Garante que o doc esta ativo na GUI
        try:
            FreeCADGui.ActiveDocument = FreeCADGui.getDocument(doc.Name)
        except Exception:
            pass

        # ── Metodo 1: API interna do SheetMetalUnfoldCmd ──
        try:
            import SheetMetalUnfoldCmd as smuf
            # Seleciona o Body na interface
            FreeCADGui.Selection.clearSelection()
            FreeCADGui.Selection.addSelection(doc.Name, sm_obj.Name)
            doc.recompute()
            # Conta objetos antes
            objs_before = set(o.Name for o in doc.Objects)
            FreeCADGui.runCommand("SheetMetal_Unfold", 0)
            doc.recompute()
            # Encontra objetos Unfold criados
            unfold_objs = [o for o in doc.Objects
                           if o.Name not in objs_before
                           and hasattr(o, "Shape")
                           and o.Shape is not None
                           and "nfold" in o.Label.lower()]
            if not unfold_objs:
                # Fallback: qualquer novo objeto com Shape
                unfold_objs = [o for o in doc.Objects
                               if o.Name not in objs_before
                               and hasattr(o, "Shape")
                               and o.Shape is not None]
            if unfold_objs:
                import importDXF
                # Exporta o maior (mais provavel ser a planificacao)
                unfold_obj = max(unfold_objs,
                                 key=lambda o: o.Shape.BoundBox.DiagonalLength)
                importDXF.export([unfold_obj], dxf_path)
                # Remove objetos temporarios criados pelo Unfold
                for o in unfold_objs:
                    try:
                        doc.removeObject(o.Name)
                    except Exception:
                        pass
                doc.recompute()
                FreeCAD.Console.PrintMessage("PDM DXF: Unfold OK: " + dxf_path + "\n")
                return True, "SheetMetal Unfold"
        except Exception as e1:
            FreeCAD.Console.PrintWarning("PDM DXF: Unfold falhou: " + str(e1) + "\n")

        # ── Metodo 2: Faces planas do Shape do Body ──
        try:
            if hasattr(sm_obj, "Shape") and sm_obj.Shape is not None:
                import Part, importDXF
                shape = sm_obj.Shape
                # Pega as duas maiores faces paralelas ao plano XY
                # (topo e fundo da chapa planificada)
                flat_faces = sorted(
                    [f for f in shape.Faces
                     if abs(abs(f.normalAt(0, 0).z) - 1.0) < 0.1],
                    key=lambda f: f.Area, reverse=True
                )
                export_faces = flat_faces[:1] if flat_faces else                     sorted(shape.Faces, key=lambda f: f.Area, reverse=True)[:1]
                if export_faces:
                    safe = "".join(c for c in label if c.isalnum() or c in "-_")
                    tmp = doc.addObject("Part::Feature", "_PDM_TMP_" + safe)
                    tmp.Shape = Part.makeCompound(export_faces)
                    doc.recompute()
                    importDXF.export([tmp], dxf_path)
                    doc.removeObject(tmp.Name)
                    doc.recompute()
                    FreeCAD.Console.PrintMessage("PDM DXF: faces planas OK: " + dxf_path + "\n")
                    return True, "Faces planas (aprox.)"
        except Exception as e2:
            FreeCAD.Console.PrintWarning("PDM DXF: faces falhou: " + str(e2) + "\n")

        # ── Metodo 3: Shape completo ──
        try:
            if hasattr(sm_obj, "Shape") and sm_obj.Shape is not None:
                import importDXF
                importDXF.export([sm_obj], dxf_path)
                FreeCAD.Console.PrintMessage("PDM DXF: shape completo OK: " + dxf_path + "\n")
                return True, "Shape 3D completo (nao planificado)"
        except Exception as e3:
            FreeCAD.Console.PrintWarning("PDM DXF: shape completo falhou: " + str(e3) + "\n")

        return False, "Todos os metodos falharam"

    def _export_assembly_dxf(self):
        if not _db.is_configured():
            QMessageBox.warning(self, "PDM — Atenção", "Configure o banco de dados primeiro.")
            return

        try:
            asm_doc = FreeCAD.ActiveDocument
        except Exception:
            asm_doc = None

        if not asm_doc:
            QMessageBox.warning(self, "PDM — Atenção",
                "Nenhum documento aberto. Abra uma montagem primeiro.")
            return

        dxf_folder = self._get_dxf_folder()
        all_links = self._collect_links_recursive(asm_doc)
        if asm_doc.FileName:
            all_links = [(asm_doc.Name, asm_doc.FileName)] + all_links

        if not all_links:
            QMessageBox.information(self, "PDM — DXF",
                "Nenhum componente vinculado encontrado na montagem.")
            return

        exported, skipped, failed = [], [], []

        for label, file_path in all_links:
            FreeCAD.Console.PrintMessage("PDM DXF: Analisando '" + label + "'...\n")
            try:
                src_doc = None
                for d in FreeCAD.listDocuments().values():
                    if d.FileName == file_path:
                        src_doc = d
                        break
                if src_doc is None:
                    src_doc = FreeCAD.openDocument(file_path, hidden=True)
            except Exception as e:
                failed.append((label, "Erro ao abrir: " + str(e)))
                continue

            sm_objs = self._collect_sheet_metal_objects(src_doc)
            if not sm_objs:
                skipped.append((label, "Sem Sheet Metal"))
                continue

            for sm_label, sm_obj in sm_objs:
                safe_name = "".join(c for c in sm_label if c.isalnum() or c in "-_.")
                dxf_path = os.path.join(dxf_folder, safe_name + ".dxf")
                ok, method = self._unfold_and_export_dxf(sm_obj, src_doc, safe_name, dxf_path)
                if ok:
                    exported.append((sm_label, dxf_path, method))
                else:
                    failed.append((sm_label, method))

        # Relatorio
        lines = ["Exportacao DXF  |  pasta: " + dxf_folder, ""]
        if exported:
            lines.append("EXPORTADOS (" + str(len(exported)) + "):")
            for lbl, path, method in exported:
                lines.append("  [OK] " + lbl + "  [" + method + "]")
                lines.append("       " + os.path.basename(path))
        if skipped:
            lines.append("")
            lines.append("IGNORADOS - sem Sheet Metal (" + str(len(skipped)) + "):")
            for lbl, reason in skipped:
                lines.append("  [-] " + lbl + ": " + reason)
        if failed:
            lines.append("")
            lines.append("FALHAS (" + str(len(failed)) + "):")
            for lbl, err in failed:
                lines.append("  [X] " + lbl + ": " + err)

        QMessageBox.information(self, "PDM — Exportação DXF", "\n".join(lines))

    def _populate_table(self, records):
        dark = is_dark_theme()
        self._current_records = records  # guarda para acesso pelos botões
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(records))
        for row, record in enumerate(records):
            has_file = bool(record.get("freecad_file", "").strip())
            items = [
                record.get("part_number", ""),
                record.get("project", ""),
                record.get("title", ""),
                record.get("manufacturing_type", ""),
                record.get("revision", ""),
                record.get("status", ""),
                record.get("created_by", ""),
                (record.get("created_date", "") or "")[:10],
            ]
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                # Coluna 0: ícone de arquivo vinculado
                if col == 0:
                    prefix_icon = "\U0001f4c4 " if has_file else "\U0001f4cb "
                    item.setText(prefix_icon + text)
                # Coluna status: cor de fundo
                if col == 5:
                    colors = (
                        {"Aprovado": "#1a4a2a", "Obsoleto": "#4a1a1a", "Em Desenvolvimento": "#1a2a4a"}
                        if dark else
                        {"Aprovado": "#d5f5e3", "Obsoleto": "#fadbd8", "Em Desenvolvimento": "#d6eaf8"}
                    )
                    if text in colors:
                        item.setBackground(QColor(colors[text]))
                self.table.setItem(row, col, item)
        self.table.setSortingEnabled(True)
        # Limpa seleção ao recarregar
        self.lbl_selected_pn.setText("\u2014")
        self.lbl_file_path.setText("Sem arquivo vinculado")
        self.btn_open_file.setEnabled(False)
        self.btn_link_file.setEnabled(False)
        self.btn_link_current.setEnabled(False)


class PDMTaskPanel:
    def __init__(self):
        self.form = PDMPanel()

    def accept(self):
        return True

    def reject(self):
        return True

    def getStandardButtons(self):
        return 0


def show_pdm_panel():
    """Exibe o painel PDM como dock widget lateral."""
    global _panel_instance
    mw = FreeCADGui.getMainWindow()

    for dock in mw.findChildren(QDockWidget):
        if dock.windowTitle() == "PDM \u2014 Gerenciador":
            dock.show()
            dock.raise_()
            return

    panel = PDMPanel()
    _panel_instance = panel

    dock = QDockWidget("PDM \u2014 Gerenciador", mw)
    dock.setWidget(panel)
    dock.setMinimumWidth(440)
    mw.addDockWidget(Qt.RightDockWidgetArea, dock)
    dock.show()
