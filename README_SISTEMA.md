# 🧭 Sobre o Sistema — Gestão RH

## 💼 O que é o Gestão RH
O **Gestão RH** é um sistema completo para **gestão de recursos humanos**, projetado para **pequenas e médias empresas** que desejam automatizar processos de administração de colaboradores, controle de folha de pagamento e geração de relatórios corporativos.

Criado com interface moderna em **CustomTkinter** e banco de dados **SQLite**, o sistema combina **simplicidade, eficiência e visual profissional**. Ele foi desenvolvido para rodar localmente, sem necessidade de internet, mantendo total segurança dos dados.

---

## 🎯 Finalidade
O objetivo principal do **Gestão RH** é **centralizar e simplificar as tarefas do setor de Recursos Humanos**, permitindo:

- Cadastrar e gerenciar colaboradores;
- Calcular salários, abonos e descontos automaticamente;
- Gerar contracheques em **PDF corporativo** com logotipo da empresa;
- Acompanhar a folha mensal por meio de **gráficos e indicadores visuais**;
- Realizar **exportações em Excel, CSV e PDF** para auditoria ou relatórios;
- Fazer **backup automático** dos dados ao encerrar o sistema;
- Controlar dados financeiros, como **abonos e descontos personalizados**;
- Possibilitar uma visão global do quadro de funcionários com **filtros e buscas rápidas**.

---

## 🧩 Estrutura e Módulos Principais

| Módulo | Função Principal |
|--------|------------------|
| **Colaboradores** | Cadastro completo de dados pessoais, profissionais e empresariais. |
| **Financeiro** | Controle de abonos, descontos e cálculo de salário líquido. |
| **Dashboard** | Exibe gráficos de folha mensal, total de colaboradores e médias salariais. |
| **Backup** | Criação automática de cópia de segurança ao fechar o sistema. |
| **Exportação** | Geração de relatórios em PDF, Excel ou CSV com um clique. |
| **Banco de Dados** | Banco SQLite criado automaticamente em `C:\GestaoRH\banco.db`. |

---

## ⚙️ Tecnologias Utilizadas
- **Python 3.11+**
- **CustomTkinter** → Interface moderna e responsiva
- **SQLite3** → Banco de dados local automático
- **ReportLab** → Geração de PDFs corporativos
- **OpenPyXL** → Exportação para Excel
- **Pandas** → Manipulação de dados
- **Pillow** → Processamento de imagem (logotipo)

---

## 🖥️ Público-Alvo
O **Gestão RH** é ideal para:
- Micro e pequenas empresas;
- Escritórios de contabilidade;
- Departamentos de RH internos;
- Profissionais autônomos de folha de pagamento;
- Estudantes e desenvolvedores interessados em automação administrativa.

---

## 🔒 Segurança e Backup
O sistema cria automaticamente uma pasta `C:\GestaoRH\backup` com cópias diárias do banco de dados.
Nenhuma informação é enviada à internet — todos os dados ficam **100% armazenados localmente**.

---

## 📈 Benefícios Principais
✅ Reduz erros manuais no cálculo da folha.  
✅ Mantém todos os dados organizados em um único ambiente.  
✅ Gera relatórios e PDFs com identidade visual da empresa.  
✅ Facilita auditorias e análise de desempenho.  
✅ Possui design moderno e fácil de usar.

---

## 🧠 Conclusão
O **Gestão RH** é mais do que um sistema de folha de pagamento — é uma **plataforma completa de automação de RH**, pensada para **otimizar processos**, **melhorar a produtividade** e **garantir controle total sobre as informações de colaboradores**.
