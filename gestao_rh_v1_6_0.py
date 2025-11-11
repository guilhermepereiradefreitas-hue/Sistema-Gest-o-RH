# gestão_rh_v1_6_0.py
import os
import shutil
import sqlite3
import datetime
import traceback
import sys

# UI (customtkinter é obrigatório)
try:
    import customtkinter as ctk
except Exception as e:
    raise RuntimeError("customtkinter nao está instalado. Instale-o usando 'pip install customtkinter'") from e

from tkinter import ttk, messagebox, filedialog

# Opções - import seguro de módulos opcionais
try:
    import pandas as pd
except Exception:8
    pd = None    

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg    
except Exception:
    plt = None
    FigureCanvasTkAgg = None

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import canvas as rcanvas
    from reportlab.lib.utils import simpleSplit
except Exception:
    rcanvas = None
    simpleSplit = None

#-----------------------    
# Configurações / paths    
DB_FILENAME = "banco.db"
BACKUP_DIR = "backups"
REPORTS_DIR = "relatorios"
os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

#-----------------------
# Inicialização do banco de dados e tabelas
def inicializar_banco():
    conn = sqlite3.connect(DB_FILENAME)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS Colaboradores (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            identidade TEXT,
            nome_mae TEXT,
            nome_pai TEXT,
            cpf TEXT,
            cep TEXT,
            endereco TEXT,
            numero TEXT,
            bairro TEXT,
            complemento TEXT,
            nascimento TEXT,
            telefone TEXT,
            email TEXT,
            cargo TEXT,
            salario_inicial REAL,
            salario_bruto REAL,
            optante_passagem TEXT,
            valor_passagem REAL,
            abono_salarial TEXT,
            valor_abono REAL,
            salario_liquido REAL,
            fim_contrato TEXT,
            empresa TEXT,
            endereco_empresa TEXT,
            numero_empresa TEXT,
            cidade TEXT,
            bairro_empresa TEXT,
            cnpj TEXT,
            telefone_empresa TEXT,
            email_empresa TEXT,
            anexo_pdf TEXT,
            loja TEXT
        )
        """
    )
    # Check if 'loja' column exists, if not, add it
    cur.execute("PRAGMA table_info(Colaboradores)")
    columns = [column[1] for column in cur.fetchall()]
    if 'loja' not in columns:
        cur.execute("ALTER TABLE Colaboradores ADD COLUMN loja TEXT")
        conn.commit()
    conn.close()

#-----------------------   
#run inicialização do banco 
inicializar_banco()
#-----------------------
#DB Helper Functions
def conectar(db_path=DB_FILENAME):
    return sqlite3.connect(db_path)

def listar_colaboradores(filtro=""):
    conn = conectar()
    cur = conn.cursor()
    q = "SELECT * FROM Colaboradores ORDER BY id DESC"
    cur.execute(q)
    rows = cur.fetchall()
    conn.close()
    return rows

def inserir_colaborador_dict(d):
    conn = conectar()
    cur = conn.cursor()
    cols = [
        "nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
        "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
        "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
        "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
    ]
    placeholders = ",".join("?" for _ in cols)
    q = f"INSERT INTO colaboradores ({','.join(cols)}) VALUES ({placeholders})"
    cur.execute(q, tuple(d.get(col, "") for col in cols))
    conn.commit()
    last = cur.lastrowid
    conn.close()
    return last

def atualizar_colaborador_db(id_, d):
    conn = conectar()
    cur = conn.cursor()
    cols = [
        "nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
        "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
        "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
        "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
    ]
    set_clause = ",".join(f"{c}=?" for c in cols)
    q = f"UPDATE colaboradores SET {set_clause} WHERE id=?"
    cur.execute(q, tuple(d.get(col, "") for col in cols) + (id_,))
    conn.commit()
    conn.close()

def excluir_colaborador_db(id_):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("DELETE FROM colaboradores WHERE id=?", (id_,))
    conn.commit()
    conn.close()

# -----------------------
# export helpers
def export_csv(path):
    rows = listar_colaboradores()
    if not rows:
        return False, "Nenhum registro"
    import csv
    cols = [
        "id","nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
        "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
        "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
        "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow(r)
    return True, f"CSV salvo em {path}"

def export_excel(path):
    if pd is None:
        return False, "pandas não instalado"
    rows = listar_colaboradores()
    cols = [
        "id","nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
        "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
        "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
        "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
    ]
    import pandas as _pd
    df = _pd.DataFrame(rows, columns=cols)
    df.to_excel(path, index=False)
    return True, f"Excel salvo em {path}"

# -----------------------
# PDF contracheque generator (simple)
def gerar_contracheque_pdf(record):
    try:
        if rcanvas is None:
            messagebox.showerror("Erro", "reportlab não instalado. Instale reportlab para gerar contracheques.")
            return
        
        cols = [
            "id","nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
            "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
            "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
            "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
        ]
        data = dict(zip(cols, record))
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = (data.get("nome") or "colaborador").replace(" ", "_")
        out_path = os.path.join(REPORTS_DIR, f"contracheque_{safe_name}_{ts}.pdf")
        c = rcanvas.Canvas(out_path, pagesize=A4)
        w, h = A4

        # header
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, h - 60, "CONTRACHEQUE")

        # helper wrap
        def draw_wrapped(text, x, y, maxw, fontsize=10):
            if not text:
                return y
            if simpleSplit:
                lines = simpleSplit(str(text), "Helvetica", fontsize, maxw)
                for line in lines:
                    c.drawString(x, y, line)
                    y -= fontsize + 2
            else:
                max_chars = int(maxw / 6)
                s = str(text)
                while s:
                    c.drawString(x, y, s[:max_chars])
                    s = s[max_chars:]
                    y -= fontsize + 2
            return y

        y = h - 100
        y = draw_wrapped(f"Nome: {data.get('nome','')}", 40, y, 250)
        y = draw_wrapped(f"Cargo: {data.get('cargo','')}", 300, y + 14, 250)
        y -= 8
        try:
            bruto = float(data.get("salario_bruto") or 0)
        except Exception:
            bruto = 0.0
        try:
            passagem = float(data.get("valor_passagem") or 0)
        except Exception:
            passagem = 0.0
        try:
            abono = float(data.get("valor_abono") or 0)
        except Exception:
            abono = 0.0
        liquido = float(data.get("salario_liquido") or max(0, bruto - (passagem + abono)))

        c.drawString(40, y, f"Salário Bruto: R$ {bruto:,.2f}")
        c.drawString(300, y, f"Salário Líquido: R$ {liquido:,.2f}")
        y -= 20
        c.drawString(40, y, f"Valor Passagem: R$ {passagem:,.2f}")
        c.drawString(300, y, f"Abono: R$ {abono:,.2f}")
        c.showPage()
        c.save()
        messagebox.showinfo("OK", f"Contracheque gerado:\n{out_path}")
    except Exception as e:
        messagebox.showerror("Erro", f"Falha ao gerar o PDF:\n{e}\n\n{traceback.format_exc()}")

    # header
    try:
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, h - 60, "CONTRACHEQUE")
    except Exception:
        pass

    # helper wrap
    def draw_wrapped(text, x, y, maxw, fontsize=10):
        if not text:
            return y
        if simpleSplit:
            lines = simpleSplit(str(text), "Helvetica", fontsize, maxw)
            for line in lines:
                c.drawString(x, y, line)
                y -= fontsize + 2
        else:
            max_chars = int(maxw / 6)
            s = str(text)
            while s:
                c.drawString(x, y, s[:max_chars])
                s = s[max_chars:]
                y -= fontsize + 2
        return y

    y = h - 100
    y = draw_wrapped(f"Nome: {data.get('nome','')}", 40, y, 250)
    y = draw_wrapped(f"Cargo: {data.get('cargo','')}", 300, y + 14, 250)
    y -= 8
    try:
        bruto = float(data.get("salario_bruto") or 0)
    except Exception:
        bruto = 0.0
    try:
        passagem = float(data.get("valor_passagem") or 0)
    except Exception:
        passagem = 0.0
    try:
        abono = float(data.get("valor_abono") or 0)
    except Exception:
        abono = 0.0
    liquido = float(data.get("salario_liquido") or max(0, bruto - (passagem + abono)))

    c.drawString(40, y, f"Salário Bruto: R$ {bruto:,.2f}")
    c.drawString(300, y, f"Salário Líquido: R$ {liquido:,.2f}")
    y -= 20
    c.drawString(40, y, f"Valor Passagem: R$ {passagem:,.2f}")
    c.drawString(300, y, f"Abono: R$ {abono:,.2f}")
    c.showPage()
    c.save()
    return out_path

# -----------------------
# Main Aplicativo UI
class SistemaGestaoRH(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema de Gestão de RH - v1.4.0")
        sw = self.winfo_screenwidth()
        width = int(sw * 0.85)
        height = int(width * 9 / 16)
        self.geometry(f"{width}x{height}")
        
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.pending_edits = {}

        # Abas (Colaboradores, Registros, Dashboard, Financeiro)
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(expand=True, fill="both", padx=12, pady=12)
        self.tab_col = self.tabs.add("Colaboradores")
        self.tab_reg = self.tabs.add("Registros")
        self.tab_dashboard = self.tabs.add("Dashboard")
        self.tab_financeiro = self.tabs.add("Financeiro")
        
        # Header with title and action buttons
        header = ctk.CTkFrame(self, height=72)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        title_label = ctk.CTkLabel(header, text="Sistema de Gestão de RH - v1.6.0", font=ctk.CTkFont(size=18, weight="bold"))
        title_label.pack(side="top", pady=(8, 4))

        button_frame = ctk.CTkFrame(header)
        button_frame.pack(side="top", fill="x", padx=12, pady=(0, 8))

        left_buttons = ctk.CTkFrame(button_frame)
        left_buttons.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(left_buttons, text="Salvar", width=100, command=self.on_salvar_from_form).pack(side="left", padx=4)
        ctk.CTkButton(left_buttons, text="Atualizar", width=100, command=self.on_atualizar_selected).pack(side="left", padx=4)
        ctk.CTkButton(left_buttons, text="Excluir", width=100, command=self.on_excluir_selected).pack(side="left", padx=4)
        ctk.CTkButton(left_buttons, text="Limpar Form", width=100, command=self.on_limpar_form).pack(side="left", padx=4)

        right_buttons = ctk.CTkFrame(button_frame)
        right_buttons.pack(side="right", fill="x", expand=True)
        ctk.CTkButton(right_buttons, text="Gerar Contracheque (PDF)", width=160, command=self.on_gerar_pdf_selected).pack(side="right", padx=4)
        ctk.CTkButton(right_buttons, text="Importar CSV/XLSX", width=140, command=self.on_import).pack(side="right", padx=4)
        ctk.CTkButton(right_buttons, text="Exportar CSV/XLSX/PDF", width=160, command=self.on_export).pack(side="right", padx=4)
        ctk.CTkButton(right_buttons, text="Backup DB", width=120, command=self.on_backup).pack(side="right", padx=4)
        ctk.CTkButton(right_buttons, text="Restaurar DB", width=120, command=self.on_restore).pack(side="right", padx=4)

        # carregar abas
        self.create_colaboradores_tab()
        self.create_registros_tab()
        self.create_dashboard_tab()
        self.create_financeiro_tab()
      
        footer = ctk.CTkFrame(self, height=40)
        footer.pack(side="bottom", fill="x")
        ctk.CTkLabel(footer, text="© 2025 — Sistema de Gestão de RH Software by Guilherme Pereira. Todos os direitos reservados.", font=ctk.CTkFont(size=10)).pack(side="left", padx=14, pady=8)

   # state
        self.records_cache = []
        self.current_index = -1

        # initial load
        self.reload_records()

        # override close for automatic backup
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # -----------------------
    # Colaboradores tab (form) - preserved layout
    def create_colaboradores_tab(self):
        tab = ctk.CTkFrame(self.tab_col)
        tab.pack(fill="both", expand=True, padx=12, pady=12)

        card = ctk.CTkFrame(tab)
        card.pack(fill="both", expand=True)

        # three columns
        left = ctk.CTkFrame(card)
        center = ctk.CTkFrame(card)
        right = ctk.CTkFrame(card)

        # Make left frame scrollable
        left_scroll = ctk.CTkScrollableFrame(left)
        left_scroll.pack(fill="both", expand=True)

        left.grid(row=0, column=0, sticky="nsew", padx=8, pady=12)
        center.grid(row=0, column=1, sticky="nsew", padx=8, pady=12)
        right.grid(row=0, column=2, sticky="nsew", padx=8, pady=12)
        card.grid_columnconfigure(0, weight=1)
        card.grid_columnconfigure(1, weight=1)
        card.grid_columnconfigure(2, weight=1)

        # fields same as original
        left_fields = [
            ("nome", "Nome Colaborador"),
            ("identidade", "Identidade"),
            ("nome_mae", "Nome da mãe"),
            ("nome_pai", "Nome do pai"),
            ("cpf", "CPF"),
            ("cep", "CEP"),
            ("endereco", "Endereço"),
            ("numero", "Número"),
            ("bairro", "Bairro"),
            ("complemento", "Complemento"),
            ("nascimento", "Data de Nascimento"),
            ("telefone", "Telefone"),
            ("email", "E-mail"),
        ]
        center_fields = [
            ("cargo", "Cargo"),
            ("salario_inicial", "Salário Inicial"),
            ("salario_bruto", "Salário Bruto"),
            ("optante_passagem", "Optante por passagem (S/N)"),
            ("valor_passagem", "Valor passagem"),
            ("abono_salarial", "Abono salarial (S/N)"),
            ("valor_abono", "Valor abono"),
            ("salario_liquido", "Salário líquido (auto)"),
            ("fim_contrato", "Fim do contrato (texto)"),
        ]
        right_fields = [
            ("empresa", "Nome da empresa"),
            ("endereco_empresa", "Endereço da empresa"),
            ("numero_empresa", "Número empresa"),
            ("cidade", "Cidade"),
            ("bairro_empresa", "Bairro empresa"),
            ("loja", "Loja (Bairro)"),
            ("cnpj", "CNPJ"),
            ("telefone_empresa", "Telefone da empresa"),
            ("email_empresa", "E-mail da empresa"),
            ("anexo_pdf", "Anexo PDF (caminho)"),
        ]

        self.form_vars = {}
        
        def make_field(container, key, label_text):
            lbl = ctk.CTkLabel(container, text=label_text)
            lbl.pack(anchor="w", pady=(6, 2))
            ent = ctk.CTkEntry(container)
            ent.pack(fill="x", pady=(0, 6))
            self.form_vars[key] = ent
            return ent

        for k, label in left_fields:
            make_field(left_scroll, k, label)
        for k, label in center_fields:
            make_field(center, k, label)
        for k, label in right_fields:
            if k == "loja":
                lbl = ctk.CTkLabel(right, text=label)
                lbl.pack(anchor="w", pady=(6, 2))
                loja_options = ["Bairro1", "Bairro2", "Bairro3"]  # Example options
                loja_var = ctk.StringVar(value=loja_options[0])
                loja_menu = ctk.CTkOptionMenu(right, variable=loja_var, values=loja_options)
                loja_menu.pack(fill="x", pady=(0, 6))
                self.form_vars[k] = loja_var
            else:
                make_field(right, k, label)

        # attach PDF
        def attach_pdf():
            path = filedialog.askopenfilename(title="Selecionar PDF de anexo", filetypes=[("PDF files", "*.pdf")])
            if not path:
                return
            ent = self.form_vars.get("anexo_pdf")
            if ent:
                ent.delete(0, "end")
                ent.insert(0, path)

        attach_btn = ctk.CTkButton(right, text="Anexar PDF", command=attach_pdf)
        attach_btn.pack(pady=(0, 6))

        # recompute salario_liquido dynamically
        def recompute_liquido(event=None):
            try:
                bruto = float(self.form_vars.get("salario_bruto").get() or 0)
            except Exception:
                bruto = 0.0
            try:
                passagem = float(self.form_vars.get("valor_passagem").get() or 0)
            except Exception:
                passagem = 0.0
            try:
                abono = float(self.form_vars.get("valor_abono").get() or 0)
            except Exception:
                abono = 0.0
            liquido = round(bruto - (passagem + abono), 2)
            ent = self.form_vars.get("salario_liquido")
            if ent:
                ent.delete(0, "end")
                ent.insert(0, f"{liquido:.2f}")

        for k in ("salario_bruto", "valor_passagem", "valor_abono"):
            w = self.form_vars.get(k)
            if w:
                w.bind("<KeyRelease>", recompute_liquido)
                w.bind("<FocusOut>", recompute_liquido)
                
    def create_registros_tab(self):
        frame = ctk.CTkFrame(self.tab_reg)
        frame.pack(fill="both", expand=True, padx=12, pady=12)

        top = ctk.CTkFrame(frame)
        top.pack(fill="x", pady=(6, 8))

        self.search_var = ctk.CTkEntry(top, placeholder_text="Buscar por nome ou cargo...")
        self.search_var.pack(side="left", padx=(8, 4), fill="x", expand=True)
        ctk.CTkButton(top, text="Buscar", width=100, command=self.on_buscar).pack(side="left", padx=4)
        ctk.CTkButton(top, text="Limpar filtro", width=120, command=self.on_limpar_filtro).pack(side="left", padx=4)
        ctk.CTkButton(top, text="Gerar Contracheque", width=140, command=self.on_gerar_pdf_selected).pack(side="left", padx=6)

        tv_frame = ctk.CTkFrame(frame)
        tv_frame.pack(fill="both", expand=True, padx=6, pady=6)

        # Style ttk Treeview to match the dark theme
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#2a2d2e",
                        foreground="white",
                        rowheight=25,
                        fieldbackground="#343638",
                        bordercolor="#343638",
                        borderwidth=0)
        style.map('Treeview', background=[('selected', '#22559b')])

        style.configure("Treeview.Heading",
                        background="#565b5e",
                        foreground="white",
                        relief="flat")
        style.map("Treeview.Heading",
                  background=[('active', '#3484F0')])

        cols = [
            "id","nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
            "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
            "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
            "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
        ]
        self.tree = ttk.Treeview(tv_frame, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col.capitalize())
            if col == "id":
                self.tree.column(col, width=60, anchor="center", stretch=False)
            elif col in ("nome", "empresa", "cargo"):
                self.tree.column(col, width=220, anchor="w")
            else:
                self.tree.column(col, width=140, anchor="center")

        # zebra striping for dark mode
        self.tree.tag_configure("odd", background="#2a2d2e", foreground="white")
        self.tree.tag_configure("even", background="#343638", foreground="white")

        # scrollbars
        ysb = ttk.Scrollbar(tv_frame, orient="vertical", command=self.tree.yview)
        xsb = ttk.Scrollbar(tv_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=ysb.set, xscroll=xsb.set)
        ysb.pack(side="right", fill="y")
        xsb.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True, side="left")

        # binds
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.tree.bind("<Double-1>", self.on_double_click_cell)

        # nav label
        nav = ctk.CTkFrame(frame)
        nav.pack(fill="x", pady=6)
        self.idx_label = ctk.CTkLabel(nav, text="Registros: 0")
        self.idx_label.pack(side="left", padx=8)
        
        # Actions / CRUD
    def on_salvar_from_form(self):
        d = {}
        keys = [
            "nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
            "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
            "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
            "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
        ]
        for k in keys:
            w = self.form_vars.get(k)
            d[k] = w.get() if w else ""

        # normalize numeric
        for n in ("salario_inicial","salario_bruto","valor_passagem","valor_abono"):
            try:
                d[n] = float(d.get(n) or 0)
            except Exception:
                d[n] = 0.0
        try:
            d["salario_liquido"] = float(d.get("salario_liquido") or 0)
        except Exception:
            d["salario_liquido"] = 0.0

        inserir_colaborador_dict(d)
        messagebox.showinfo("Sucesso", "Colaborador salvo.")
        self.reload_records()
        self.on_limpar_form()

    def on_atualizar_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um registro para atualizar.")
            return
        id_ = int(self.tree.item(sel[0], "values")[0])
        d = {}
        keys = [
            "nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
            "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
            "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
            "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
        ]
        for k in keys:
            w = self.form_vars.get(k)
            d[k] = w.get() if w else ""
        for n in ("salario_inicial","salario_bruto","valor_passagem","valor_abono"):
            try:
                d[n] = float(d.get(n) or 0)
            except Exception:
                d[n] = 0.0
        try:
            d["salario_liquido"] = float(d.get("salario_liquido") or 0)
        except Exception:
            d["salario_liquido"] = 0.0

        atualizar_colaborador_db(id_, d)
        messagebox.showinfo("Atualizado", "Registro atualizado.")
        self.reload_records()

    def on_excluir_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um registro para excluir.")
            return
        if not messagebox.askyesno("Confirmar", "Deseja realmente excluir o registro?"):
            return
        id_ = int(self.tree.item(sel[0], "values")[0])
        excluir_colaborador_db(id_)
        messagebox.showinfo("Excluído", "Registro excluído.")
        self.reload_records()

    def on_limpar_form(self):
        for k, w in self.form_vars.items():
            try:
                w.delete(0, "end")
            except Exception:
                pass

    # -----------------------
    # Tree interactions
    def reload_records(self, filtro=""):
        rows = listar_colaboradores(filtro)
        self.records_cache = rows
        # clear
        for it in self.tree.get_children():
            self.tree.delete(it)
        # insert
        for idx, r in enumerate(rows):
            tag = "odd" if idx % 2 == 0 else "even"
            self.tree.insert("", "end", values=r, tags=(tag,))
        try:
            self.idx_label.configure(text=f"Registros: {len(rows)}")
        except Exception:
            pass
        if rows:
            first = self.tree.get_children()[0]
            self.tree.selection_set(first)
            self.tree.focus(first)
            self.on_tree_select(None)
            self.current_index = 0
        else:
            self.current_index = -1

    def on_buscar(self):
        filtro = self.search_var.get()
        self.reload_records(filtro)

    def on_limpar_filtro(self):
        self.search_var.delete(0, "end")
        self.reload_records()

    def on_tree_select(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")
        cols = [
            "id","nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
            "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
            "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
            "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
        ]
        for i, col in enumerate(cols):
            if col == "id":
                continue
            widget = self.form_vars.get(col)
            if widget:
                try:
                    widget.delete(0, "end")
                    widget.insert(0, vals[i] if vals[i] is not None else "")
                except Exception:
                    pass

    def on_double_click_cell(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        row_id = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        if not row_id or not col:
            return
        col_index = int(col.replace("#", "")) - 1
        if col_index == 0:
            return
        x, y, width, height = self.tree.bbox(row_id, col)
        value = self.tree.set(row_id, column=col)
        edit = ctk.CTkEntry(self.tree)
        edit.place(x=x, y=y, width=width, height=height)
        edit.insert(0, value)
        edit.focus_set()

        def salvar_edicao(e=None):
            try:
                nv = edit.get()
            except Exception:
                nv = value
            try:
                edit.destroy()
            except Exception as tk_error:
                if "invalid command name" not in str(tk_error):
                    raise  
            self.tree.set(row_id, column=col, value=nv)
            row_vals = list(self.tree.item(row_id, "values"))
            try:
                id_ = int(row_vals[0])
            except Exception:
                return
            col_name = [
                "id","nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
                "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
                "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
                "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
            ][col_index]
            edits = self.pending_edits.get(id_, {})
            edits[col_name] = nv
            self.pending_edits[id_] = edits
            # reflect in form if selected
            sel = self.tree.selection()
            if sel and sel[0] == row_id:
                w = self.form_vars.get(col_name)
                if w:
                    try:
                        w.delete(0, "end")
                        w.insert(0, nv)
                    except Exception:
                        pass

        edit.after(1, lambda: edit.bind("<Return>", salvar_edicao))
        edit.after(1, lambda: edit.bind("<FocusOut>", salvar_edicao))

    # -----------------------
    # Import / Export / Backup / Restore
    def on_import(self):
        path = filedialog.askopenfilename(title="Importar (Excel ou CSV)", filetypes=[("Excel/CSV", "*.xlsx;*.xls;*.csv")])
        if not path:
            return
        try:
            if path.lower().endswith((".xls", ".xlsx")):
                if pd is None:
                    messagebox.showerror("Erro", "pandas não instalado. Instale pandas e openpyxl para importar Excel.")
                    return
                df = pd.read_excel(path)
                for _, row in df.iterrows():
                    d = {col: row.get(col, "") for col in df.columns}
                    inserir_colaborador_dict({k: d.get(k, "") for k in [
                        "nome","identidade","nome_mae","nome_pai","cpf","cep","endereco","numero","bairro","complemento",
                        "nascimento","telefone","email","cargo","salario_inicial","salario_bruto","optante_passagem",
                        "valor_passagem","abono_salarial","valor_abono","salario_liquido","fim_contrato","empresa",
                        "endereco_empresa","numero_empresa","cidade","bairro_empresa","cnpj","telefone_empresa","email_empresa","anexo_pdf"
                    ]})
                messagebox.showinfo("Importar", "Importação concluída.")
            else:
                import csv
                with open(path, newline="", encoding="utf-8") as f:
                    r = csv.reader(f)
                    header = next(r, None)
                    for row in r:
                        d = {}
                        for i, v in enumerate(row):
                            if i < len(header):
                                d[header[i]] = v
                        inserir_colaborador_dict(d)
                messagebox.showinfo("Importar", "CSV importado.")
            self.reload_records()
        except Exception as e:
            messagebox.showerror("Erro", f"Falha na importação:\n{e}\n\n{traceback.format_exc()}")

    def on_export(self):
        path = filedialog.asksaveasfilename(
            title="Exportar (CSV/Excel/PDF)",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("Excel", "*.xlsx"), ("PDF", "*.pdf")],
        )
        if not path:
            return
        try:
            if path.lower().endswith(".xlsx"):
                ok, msg = export_excel(path)
                if ok:
                    messagebox.showinfo("Exportar", msg)
                else:
                    messagebox.showerror("Exportar", msg)
            elif path.lower().endswith(".pdf"):
                if rcanvas is None:
                    messagebox.showerror("Erro", "reportlab não instalado. Instale reportlab para exportar PDF.")
                    return
                conn = conectar()
                if pd is not None:
                    df = pd.read_sql_query("SELECT * FROM colaboradores", conn)
                    conn.close()
                    pdf = rcanvas.Canvas(path, pagesize=A4)
                    y = 820
                    x = 40
                    pdf.setFont("Helvetica-Bold", 10)
                    headers = df.columns.tolist()
                    pdf.drawString(x, y, " | ".join(headers[:8]))
                    y -= 18
                    pdf.setFont("Helvetica", 9)
                    for _, row in df.iterrows():
                        line = " | ".join(str(x) for x in row.tolist()[:8])
                        pdf.drawString(x, y, line[:400])
                        y -= 12
                        if y < 40:
                            pdf.showPage()
                            y = 820
                    pdf.save()
                    messagebox.showinfo("Exportar", f"PDF salvo em {path}")
                else:
                    cur = conn.cursor()
                    cur.execute("SELECT id, nome, cargo, salario_bruto, salario_liquido FROM colaboradores")
                    rows = cur.fetchall()
                    conn.close()
                    pdf = rcanvas.Canvas(path, pagesize=A4)
                    y = 820
                    x = 40
                    pdf.setFont("Helvetica-Bold", 10)
                    pdf.drawString(x, y, "ID | Nome | Cargo | SalarioBruto | SalarioLiquido")
                    y -= 18
                    pdf.setFont("Helvetica", 9)
                    for r in rows:
                        line = " | ".join(str(x) for x in r)
                        pdf.drawString(x, y, line[:400])
                        y -= 12
                        if y < 40:
                            pdf.showPage()
                            y = 820
                    pdf.save()
                    messagebox.showinfo("Exportar", f"PDF salvo em {path}")
            else:
                ok, msg = export_csv(path)
                if ok:
                    messagebox.showinfo("Exportar", msg)
                else:
                    messagebox.showerror("Exportar", msg)
        except Exception as e:
            messagebox.showerror("Erro", f"Falha na exportação:\n{e}\n\n{traceback.format_exc()}")

    def on_backup(self):
        try:
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            dest = os.path.join(BACKUP_DIR, f"banco_backup_{ts}.db")
            if os.path.exists(DB_FILENAME):
                shutil.copy2(DB_FILENAME, dest)
                messagebox.showinfo("Backup", f"Backup salvo em:\n{dest}")
            else:
                messagebox.showwarning("Backup", "Arquivo de banco não encontrado.")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha no backup:\n{e}")

    def on_restore(self):
        path = filedialog.askopenfilename(title="Selecionar backup para restaurar", filetypes=[("DB", "*.db")])
        if not path:
            return
        if not messagebox.askyesno("Restaurar", "Restaurar sobrescreverá o banco atual. Continuar?"):
            return
        try:
            shutil.copy2(path, DB_FILENAME)
            messagebox.showinfo("Restaurar", "Backup restaurado. Reinicie o aplicativo.")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao restaurar:\n{e}")

    # -----------------------
    # Contracheque
    def on_gerar_pdf_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione um registro para gerar o contracheque.")
            return
        vals = self.tree.item(sel[0], "values")
        try:
            out = gerar_contracheque_pdf(vals)
            messagebox.showinfo("OK", f"Contracheque gerado:\n{out}")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao gerar o PDF:\n{e}\n\n{traceback.format_exc()}")

    # -----------------------
    # Dashboard
    def create_dashboard_tab(self):
        frame = ctk.CTkFrame(self.tab_dashboard)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        title = ctk.CTkLabel(frame, text="📊 Dashboard Financeiro e RH", font=ctk.CTkFont(size=18, weight="bold"))
        title.pack(pady=12)

        conn = conectar()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM colaboradores")
        total_colabs = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(salario_bruto) FROM colaboradores")
        total_folha = cur.fetchone()[0] or 0
        cur.execute("SELECT AVG(salario_liquido) FROM colaboradores")
        media_salario = cur.fetchone()[0] or 0
        conn.close()

        if plt is None or FigureCanvasTkAgg is None:
            ctk.CTkLabel(frame, text="Matplotlib não instalado — gráficos desabilitados.", text_color="gray").pack(pady=18)
            return

        fig, axs = plt.subplots(1, 2, figsize=(8, 3))
        fig.patch.set_facecolor("#222222")
        axs[0].bar(["Colaboradores"], [total_colabs])
        axs[0].set_title("Total de Colaboradores")
        axs[1].bar(["Folha Mensal"], [total_folha])
        axs[1].set_title("Folha Salarial Total (R$)")
        for ax in axs:
            ax.tick_params(colors="white")
            ax.title.set_color("white")
            ax.set_facecolor("#333333")
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

 # -----------------------
    # Financeiro
    def create_financeiro_tab(self):
        frame = ctk.CTkFrame(self.tab_financeiro)
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        title = ctk.CTkLabel(frame, text="🧮 Controle Financeiro", font=ctk.CTkFont(size=18, weight="bold"))
        title.pack(pady=10)

        form = ctk.CTkFrame(frame)
        form.pack(pady=8, padx=8, fill="x")

        ctk.CTkLabel(form, text="ID do Colaborador:").grid(row=0, column=0, sticky="w", padx=6, pady=6)
        self.fin_id_entry = ctk.CTkEntry(form)
        self.fin_id_entry.grid(row=0, column=1, sticky="ew", padx=6, pady=6)
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="Abono (R$):").grid(row=1, column=0, sticky="w", padx=6, pady=6)
        self.fin_abono_entry = ctk.CTkEntry(form)
        self.fin_abono_entry.grid(row=1, column=1, sticky="ew", padx=6, pady=6)

        ctk.CTkLabel(form, text="Desconto (R$):").grid(row=2, column=0, sticky="w", padx=6, pady=6)
        self.fin_desconto_entry = ctk.CTkEntry(form)
        self.fin_desconto_entry.grid(row=2, column=1, sticky="ew", padx=6, pady=6)

        def aplicar_financeiro():
            try:
                id_ = int(self.fin_id_entry.get())
            except Exception:
                messagebox.showerror("Erro", "ID inválido.")
                return
            try:
                abono = float(self.fin_abono_entry.get() or 0)
            except Exception:
                abono = 0.0
            try:
                desconto = float(self.fin_desconto_entry.get() or 0)
            except Exception:
                desconto = 0.0

            conn = conectar()
            cur = conn.cursor()
            cur.execute("SELECT salario_liquido, valor_abono FROM colaboradores WHERE id=?", (id_,))
            row = cur.fetchone()
            if not row:
                messagebox.showerror("Erro", "Colaborador não encontrado.")
                conn.close()
                return
            salario_liq_db = float(row[0] or 0)
            valor_abono_db = float(row[1] or 0)
            novo_liquido = salario_liq_db + abono - desconto
            try:
                cur.execute("UPDATE colaboradores SET valor_abono=?, salario_liquido=? WHERE id=?", (valor_abono_db + abono, novo_liquido, id_))
                conn.commit()
                messagebox.showinfo("Financeiro", f"Aplicado. Novo salário líquido: R$ {novo_liquido:,.2f}")
                self.reload_records()
            except Exception as e:
                messagebox.showerror("Erro", f"Falha ao aplicar financeiro:\n{e}")
            finally:
                conn.close()

        aplicar_btn = ctk.CTkButton(form, text="Aplicar", command=aplicar_financeiro)
        aplicar_btn.grid(row=3, column=0, columnspan=2, pady=12)

    # -----------------------
    # Close with backup
    def on_close(self):
        if messagebox.askokcancel("Sair", "Deseja sair do sistema?"):
            try:
                try:
                    if os.path.exists(DB_FILENAME):
                        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                        dest = os.path.join(BACKUP_DIR, f"banco_backup_{ts}.db")
                        shutil.copy2(DB_FILENAME, dest)
                except Exception:
                    pass
            finally:
                self.destroy()
        
if __name__ == "__main__":
    app = SistemaGestaoRH()
    app.mainloop()
