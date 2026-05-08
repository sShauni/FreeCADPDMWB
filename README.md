# PDM Workbench para FreeCAD

Bancada de Gerenciamento de Dados de Produto (PDM) integrada ao FreeCAD.

## Funcionalidades

- **Geração de Número de Parte**: Gera números únicos no formato `PREFIXO-NNNNNN-SUFIXO`
- **Regra de Unicidade**: O numeral só precisa ser único para a mesma combinação de prefixo + sufixo. Se qualquer letra mudar, o numeral pode se repetir.
- **Tipos de Fabricação** com sufixos automáticos:
  - Usinado → `MAC`
  - Corte → `CUT`
  - Soldado → `WLD`
  - Moldado → `MLD`
  - Estampado → `STM`
  - Fundido → `CST`
  - Impresso 3D → `3DP`
  - Comprado → `PUR`
  - Montagem → `ASM`
  - Dobrado → `BNT`
- **Banco de dados CSV** configurável (pasta selecionável pelo usuário)
- **Campos salvos**: número de parte, prefixo, sufixo, projeto, título, descrição, tipo de fabricação, criado por, data, revisão, status, arquivo FreeCAD
- **Busca e filtragem** no banco de dados
- **Dock panel** integrado à interface do FreeCAD

## Instalação

### Método 1 — Pasta de Mod do FreeCAD (recomendado)

Copie a pasta `PDM_Workbench` inteira para o diretório de Mod do FreeCAD:

**Windows:**
```
C:\Users\<usuário>\AppData\Roaming\FreeCAD\Mod\PDM_Workbench\
```

**Linux:**
```
~/.local/share/FreeCAD/Mod/PDM_Workbench/
```

**macOS:**
```
~/Library/Application Support/FreeCAD/Mod/PDM_Workbench/
```

### Método 2 — Script de instalação automática

Execute no terminal Python do FreeCAD:
```python
exec(open('/caminho/para/install_pdm.py').read())
```

### Verificar instalação

1. Reinicie o FreeCAD
2. No seletor de bancadas (dropdown no topo), procure por **"PDM"**
3. O painel PDM abrirá automaticamente na lateral direita

## Como usar

1. **Selecione a bancada PDM** no menu de bancadas do FreeCAD
2. O **painel PDM** abrirá na lateral direita
3. **Configure o banco de dados**: clique em "Selecionar Pasta" para escolher onde salvar o CSV
4. **Informe o prefixo** do projeto (ex: `ABC`, `PROJ01`)
5. **Selecione o tipo de fabricação** (define o sufixo automaticamente)
6. Clique em **"Gerar Número de Parte"** — o sistema criará um número único
7. **Preencha os dados**: projeto, título, descrição, revisão, status
8. Clique em **"Salvar no PDM"** para gravar no banco de dados CSV
9. Use a aba **"Banco de Dados"** para visualizar e buscar registros

## Estrutura do CSV

O arquivo `pdm_database.csv` contém as colunas:
```
part_number, prefix, numeric_id, suffix, project, title, description,
manufacturing_type, created_by, created_date, modified_date, revision, status, freecad_file
```

## Exemplos de números gerados

- `ABC-123456-MAC` — Peça usinada do projeto ABC
- `ABC-789012-CUT` — Peça cortada do projeto ABC (numeral diferente pois o sufixo é diferente)
- `XYZ-123456-MAC` — Peça usinada do projeto XYZ (numeral pode repetir pois o prefixo é diferente)

## Requisitos

- FreeCAD 0.19 ou superior
- Python 3.6+
- PySide2 (incluído no FreeCAD)

## teste
