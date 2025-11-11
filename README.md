# Gestão RH v1.6.0

**Gestão RH** — sistema desktop para gestão de recursos humanos (versão final v1.6.0).

## Índice
- Introdução
- Requisitos
- Instalação
- Execução
- Estrutura de arquivos
- Funcionalidades principais
- Dicas de uso
- Contato / Autor

## Introdução
Gestão RH é uma aplicação desktop para pequenas e médias empresas que automatiza cadastro de colaboradores, folha salarial, controle financeiro (abonos/descontos), geração de contracheques em PDF, dashboards e backups automáticos.

## Requisitos
- Python 3.11+
- Dependências (recomendadas):
  ```
  pip install customtkinter pillow reportlab openpyxl pandas matplotlib
  ```

## Instalação
1. Copie o conteúdo do pacote para a máquina Windows.
2. (Opcional) Crie um ambiente virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Instale dependências:
   ```
   pip install -r requirements.txt
   ```
   ou instale as principais manualmente:
   ```
   pip install customtkinter pillow reportlab openpyxl pandas matplotlib
   ```

## Execução
No diretório do projeto, execute:
```
python gestao_rh_v1_6_0.py
```
Na primeira execução o aplicativo criará a pasta `C:\GestaoRH`, gerará um logo exemplo e criará o banco `banco.db`.

## Estrutura de arquivos no pacote
```
GestaoRH_v1_6_0_Package/
├── gestao_rh_v1_6_0.py        # Código principal
├── banco.db                    # Banco SQLite (será criado automaticamente)
├── logo.png                    # Logotipo (gerado automaticamente se ausente)
├── README.md                   # Este arquivo
├── README_SISTEMA.md           # Descrição do sistema
└── CHANGELOG.md                # Linha do tempo / histórico de versões
```

## Funcionalidades principais
- Cadastro completo de colaboradores (dados pessoais, salário, empresa).
- Cálculo automático de salário líquido (considerando passagem e abonos).
- Geração de contracheques em PDF com layout corporativo.
- Dashboard com gráficos: folha mensal, distribuição de salários e total de colaboradores.
- Módulo Financeiro para aplicar abonos e descontos.
- Exportação para CSV / Excel / PDF.
- Backup automático do banco ao fechar o aplicativo.
- Interface moderna com CustomTkinter (tema escuro).

## Dicas de Uso
- Antes de executar, certifique-se de ter o `customtkinter` instalado.
- Para relatórios em Excel/PDF, instale `pandas` e `reportlab`.
- Faça backups manuais via botão "Backup DB" antes de operações em lote (importação).
- Para performance com muitos registros, desative a visualização de gráficos.

## Contato / Autor
Desenvolvido por Guilherme Pereira — © 2025
