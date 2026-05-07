"""
PDM_Database.py
Gerenciamento do banco de dados CSV para o PDM Workbench.
"""

import os
import csv
import random
import string
from datetime import datetime


# Sufixos disponíveis por tipo de fabricação
MANUFACTURING_SUFFIXES = {
    "Usinado (Machined)": "MAC",
    "Corte (Cut)": "CUT",
    "Soldado (Welded)": "WLD",
    "Moldado (Molded)": "MLD",
    "Estampado (Stamped)": "STM",
    "Fundido (Cast)": "CST",
    "Impresso 3D (3D Printed)": "3DP",
    "Comprado (Purchased)": "PUR",
    "Montagem (Assembly)": "ASM",
    "Dobrado (Bent)": "BNT",
}

CSV_HEADERS = [
    "part_number",
    "prefix",
    "numeric_id",
    "suffix",
    "project",
    "title",
    "description",
    "manufacturing_type",
    "created_by",
    "created_date",
    "modified_date",
    "revision",
    "status",
    "freecad_file",
]


class PDMDatabase:
    """Gerencia o banco de dados CSV do PDM."""

    def __init__(self, db_path=None):
        self.db_path = db_path
        self.db_file = None
        if db_path:
            self.set_database_path(db_path)

    def set_database_path(self, path):
        """Define o caminho do banco de dados."""
        self.db_path = path
        self.db_file = os.path.join(path, "pdm_database.csv")
        self._ensure_database_exists()

    def _ensure_database_exists(self):
        """Cria o arquivo CSV e a pasta 3D se não existirem."""
        if not os.path.exists(self.db_path):
            os.makedirs(self.db_path)

        # Pasta 3D para armazenar os arquivos .FCStd
        folder_3d = os.path.join(self.db_path, "3D")
        if not os.path.exists(folder_3d):
            os.makedirs(folder_3d)

        if not os.path.exists(self.db_file):
            with open(self.db_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
                writer.writeheader()

    def is_configured(self):
        """Verifica se o banco de dados está configurado."""
        return self.db_file is not None and os.path.exists(self.db_file)

    def load_all_records(self):
        """Carrega todos os registros do CSV."""
        if not self.is_configured():
            return []

        records = []
        try:
            with open(self.db_file, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    records.append(dict(row))
        except Exception as e:
            print(f"Erro ao carregar banco de dados: {e}")

        return records

    def part_number_exists(self, part_number):
        """Verifica se um número de parte já existe no banco."""
        records = self.load_all_records()
        for record in records:
            if record.get("part_number", "").upper() == part_number.upper():
                return True
        return False

    def numeric_id_exists_for_prefix_suffix(self, numeric_id, prefix, suffix):
        """
        Verifica se um ID numérico já existe para o mesmo prefixo E sufixo.
        Conforme regra: se alguma letra mudar, o numeral pode se repetir.
        """
        records = self.load_all_records()
        for record in records:
            if (
                record.get("numeric_id") == numeric_id
                and record.get("prefix", "").upper() == prefix.upper()
                and record.get("suffix", "").upper() == suffix.upper()
            ):
                return True
        return False

    def generate_unique_number(self, prefix, suffix, digits=6, max_attempts=1000):
        """
        Gera um número de parte único no formato: PREFIX-NNNNNN-SUFFIX
        
        Regra: o numeral SÓ precisa ser único se prefixo E sufixo forem iguais.
        Se qualquer letra mudar (prefixo ou sufixo diferente), o numeral pode se repetir.
        """
        prefix = prefix.upper().strip()
        suffix = suffix.upper().strip()

        for attempt in range(max_attempts):
            numeric_id = str(random.randint(0, 10**digits - 1)).zfill(digits)
            part_number = f"{prefix}-{numeric_id}-{suffix}"

            # Verifica conflito apenas para mesmo prefixo+sufixo
            if not self.numeric_id_exists_for_prefix_suffix(numeric_id, prefix, suffix):
                return part_number, numeric_id

        raise Exception(
            f"Não foi possível gerar número único após {max_attempts} tentativas. "
            "O espaço de números pode estar esgotado para este prefixo/sufixo."
        )

    def save_record(self, data):
        """
        Salva um registro no banco de dados.
        
        data deve conter: part_number, prefix, numeric_id, suffix,
                          project, title, description, manufacturing_type,
                          created_by, freecad_file (opcional)
        """
        if not self.is_configured():
            raise Exception("Banco de dados não configurado. Selecione uma pasta primeiro.")

        if self.part_number_exists(data.get("part_number", "")):
            raise Exception(
                f"Número de parte '{data['part_number']}' já existe no banco de dados."
            )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        record = {
            "part_number": data.get("part_number", ""),
            "prefix": data.get("prefix", ""),
            "numeric_id": data.get("numeric_id", ""),
            "suffix": data.get("suffix", ""),
            "project": data.get("project", ""),
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "manufacturing_type": data.get("manufacturing_type", ""),
            "created_by": data.get("created_by", ""),
            "created_date": now,
            "modified_date": now,
            "revision": data.get("revision", "A"),
            "status": data.get("status", "Em Desenvolvimento"),
            "freecad_file": data.get("freecad_file", ""),
        }

        with open(self.db_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writerow(record)

        return record

    def search_records(self, query="", field=None):
        """Busca registros no banco de dados."""
        records = self.load_all_records()
        if not query:
            return records

        query = query.lower()
        results = []

        for record in records:
            if field:
                if query in record.get(field, "").lower():
                    results.append(record)
            else:
                # Busca em todos os campos principais
                searchable = " ".join([
                    record.get("part_number", ""),
                    record.get("project", ""),
                    record.get("title", ""),
                    record.get("description", ""),
                    record.get("prefix", ""),
                ]).lower()
                if query in searchable:
                    results.append(record)

        return results

    def update_freecad_file(self, part_number, new_file_path):
        """Atualiza o caminho do arquivo FreeCAD de um registro existente."""
        records = self.load_all_records()
        found = False
        for record in records:
            if record.get("part_number", "").upper() == part_number.upper():
                record["freecad_file"] = new_file_path
                record["modified_date"] = __import__("datetime").datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                found = True
                break

        if not found:
            raise Exception(f"Número de parte '{part_number}' não encontrado.")

        # Reescreve o CSV inteiro
        with open(self.db_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
            writer.writeheader()
            writer.writerows(records)

        return True

    def get_stats(self):
        """Retorna estatísticas do banco de dados."""
        records = self.load_all_records()
        stats = {
            "total": len(records),
            "by_suffix": {},
            "by_project": {},
            "db_file": self.db_file or "Não configurado",
        }

        for record in records:
            suffix = record.get("suffix", "N/A")
            project = record.get("project", "N/A")

            stats["by_suffix"][suffix] = stats["by_suffix"].get(suffix, 0) + 1
            stats["by_project"][project] = stats["by_project"].get(project, 0) + 1

        return stats
