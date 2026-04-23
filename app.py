import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib import colors
from PIL import Image
import json
import os

# Configurar tema do CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class Empresa:
    def __init__(self):
        self.nome = "SUPER RASTREAMENTO"
        self.email = "SUPERRASTREAMENTO2023@GMAIL.COM"
        self.instagram = "@SUPERRASTREMENTO_"
        self.telefone = "(98)992406421"
        self.endereco = "Rua Arlindo Meneses, 144, Bom Jardim-MA"
        self.logo_path = None

class Cliente:
    def __init__(self, nome="", documento=""):
        self.nome = nome
        self.documento = documento

class ItemOrcamento:
    def __init__(self, descricao, preco, quantidade):
        self.descricao = descricao
        self.preco = preco
        self.quantidade = quantidade
        self.total = preco * quantidade

class SistemaOrcamentos:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Sistema de Orçamentos")
        self.root.geometry("1200x800")
        
        # Configurar grid responsivo
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        self.empresa = Empresa()
        self.cliente_atual = Cliente()
        self.itens = []
        
        self.carregar_dados()
        self.criar_interface()
        
        # Configurar responsividade ao redimensionar
        self.root.bind('<Configure>', self.on_resize)
    
    def on_resize(self, event=None):
        """Ajusta elementos quando a janela é redimensionada"""
        # Atualizar visualização se necessário
        if hasattr(self, 'resumo_text'):
            self.atualizar_visualizacao()
    
    def criar_interface(self):
        # Criar notebook (abas) customizado
        self.tabview = ctk.CTkTabview(self.root)
        self.tabview.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Adicionar abas
        self.tabview.add("Configuração da Empresa")
        self.tabview.add("Cadastro do Cliente")
        self.tabview.add("Itens do Orçamento")
        self.tabview.add("Visualizar e Gerar")
        
        self.criar_aba_empresa()
        self.criar_aba_cliente()
        self.criar_aba_itens()
        self.criar_aba_visualizar()
    
    def criar_aba_empresa(self):
        frame = self.tabview.tab("Configuração da Empresa")
        
        # Configurar grid responsivo
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        # Título
        titulo = ctk.CTkLabel(frame, text="Dados da Empresa", font=("Arial", 24, "bold"))
        titulo.pack(pady=20)
        
        # Frame para campos com scroll
        main_frame = ctk.CTkScrollableFrame(frame)
        main_frame.pack(pady=20, padx=40, fill='both', expand=True)
        
        # Campos
        campos = [
            ("Nome da Empresa:", "nome"),
            ("Email:", "email"),
            ("Instagram:", "instagram"),
            ("Telefone:", "telefone"),
            ("Endereço:", "endereco")
        ]
        
        self.empresa_entries = {}
        for i, (label, campo) in enumerate(campos):
            ctk.CTkLabel(main_frame, text=label, font=("Arial", 14)).grid(row=i, column=0, sticky='w', pady=10, padx=20)
            entry = ctk.CTkEntry(main_frame, width=400, font=("Arial", 13))
            entry.grid(row=i, column=1, sticky='ew', pady=10, padx=20)
            if getattr(self.empresa, campo):
                entry.insert(0, getattr(self.empresa, campo))
            self.empresa_entries[campo] = entry
        
        # Configurar coluna para expandir
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Logo
        ctk.CTkLabel(main_frame, text="Logo da Empresa:", font=("Arial", 14)).grid(row=len(campos), column=0, sticky='w', pady=10, padx=20)
        self.logo_label = ctk.CTkLabel(main_frame, text="Nenhum logo selecionado", font=("Arial", 12))
        self.logo_label.grid(row=len(campos), column=1, sticky='w', pady=10, padx=20)
        
        btn_logo = ctk.CTkButton(main_frame, text="Selecionar Logo", command=self.selecionar_logo, width=150)
        btn_logo.grid(row=len(campos)+1, column=1, sticky='w', pady=10, padx=20)
        
        # Botão Salvar
        btn_salvar = ctk.CTkButton(frame, text="Salvar Configurações", command=self.salvar_empresa, width=200, height=40, font=("Arial", 14, "bold"))
        btn_salvar.pack(pady=30)
    
    def criar_aba_cliente(self):
        frame = self.tabview.tab("Cadastro do Cliente")
        
        # Configurar grid responsivo
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        # Título
        titulo = ctk.CTkLabel(frame, text="Dados do Cliente", font=("Arial", 24, "bold"))
        titulo.pack(pady=20)
        
        # Frame para campos
        campos_frame = ctk.CTkFrame(frame)
        campos_frame.pack(pady=20, padx=40, fill='both', expand=True)
        
        # Configurar grid responsivo
        campos_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(campos_frame, text="Nome do Cliente:", font=("Arial", 14)).grid(row=0, column=0, sticky='w', pady=10, padx=20)
        self.cliente_nome_entry = ctk.CTkEntry(campos_frame, width=400, font=("Arial", 13))
        self.cliente_nome_entry.grid(row=0, column=1, sticky='ew', pady=10, padx=20)
        
        ctk.CTkLabel(campos_frame, text="CPF/CNPJ:", font=("Arial", 14)).grid(row=1, column=0, sticky='w', pady=10, padx=20)
        self.cliente_doc_entry = ctk.CTkEntry(campos_frame, width=400, font=("Arial", 13))
        self.cliente_doc_entry.grid(row=1, column=1, sticky='ew', pady=10, padx=20)
        
        # Botão Limpar
        btn_limpar = ctk.CTkButton(frame, text="Limpar Campos", command=self.limpar_cliente, width=150, height=35)
        btn_limpar.pack(pady=20)
    
    def criar_aba_itens(self):
        frame = self.tabview.tab("Itens do Orçamento")
        
        # Configurar grid responsivo
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        # Frame para entrada de itens
        entry_frame = ctk.CTkFrame(frame)
        entry_frame.pack(pady=20, padx=20, fill='x')
        
        # Configurar grid responsivo para entry_frame
        for i in range(7):
            entry_frame.grid_columnconfigure(i, weight=1)
        
        ctk.CTkLabel(entry_frame, text="Descrição:", font=("Arial", 13)).grid(row=0, column=0, padx=5, pady=10, sticky='e')
        self.desc_entry = ctk.CTkEntry(entry_frame, width=250, font=("Arial", 13))
        self.desc_entry.grid(row=0, column=1, padx=5, pady=10, sticky='ew')
        
        ctk.CTkLabel(entry_frame, text="Preço Unitário (R$):", font=("Arial", 13)).grid(row=0, column=2, padx=5, pady=10, sticky='e')
        self.preco_entry = ctk.CTkEntry(entry_frame, width=100, font=("Arial", 13))
        self.preco_entry.grid(row=0, column=3, padx=5, pady=10, sticky='ew')
        
        ctk.CTkLabel(entry_frame, text="Quantidade:", font=("Arial", 13)).grid(row=0, column=4, padx=5, pady=10, sticky='e')
        self.qtd_entry = ctk.CTkEntry(entry_frame, width=80, font=("Arial", 13))
        self.qtd_entry.grid(row=0, column=5, padx=5, pady=10, sticky='ew')
        
        btn_adicionar = ctk.CTkButton(entry_frame, text="Adicionar Item", command=self.adicionar_item, width=120, fg_color="green")
        btn_adicionar.grid(row=0, column=6, padx=10, pady=10)
        
        # Frame para lista de itens
        list_frame = ctk.CTkFrame(frame)
        list_frame.pack(pady=20, padx=20, fill='both', expand=True)
        
        # Treeview customizada (usando tkinter padrão pois CustomTkinter não tem treeview)
        from tkinter import ttk
        columns = ('Descrição', 'Preço Unitário', 'Quantidade', 'Total')
        self.tree_itens = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        # Configurar larguras das colunas responsivas
        for col in columns:
            self.tree_itens.heading(col, text=col)
            if col == 'Descrição':
                self.tree_itens.column(col, width=400)
            else:
                self.tree_itens.column(col, width=150)
        
        self.tree_itens.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.tree_itens.yview)
        scrollbar.pack(side='right', fill='y')
        self.tree_itens.configure(yscrollcommand=scrollbar.set)
        
        # Frame para botões
        botoes_frame = ctk.CTkFrame(frame)
        botoes_frame.pack(pady=10)
        
        btn_remover = ctk.CTkButton(botoes_frame, text="Remover Item Selecionado", command=self.remover_item, width=200, fg_color="red")
        btn_remover.pack(side='left', padx=10)
        
        btn_limpar_itens = ctk.CTkButton(botoes_frame, text="Limpar Todos os Itens", command=self.limpar_todos_itens, width=200, fg_color="orange")
        btn_limpar_itens.pack(side='left', padx=10)
    
    def criar_aba_visualizar(self):
        frame = self.tabview.tab("Visualizar e Gerar")
        
        # Configurar grid responsivo
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        # Resumo do orçamento
        self.resumo_text = ctk.CTkTextbox(frame, font=("Courier", 11))
        self.resumo_text.grid(row=0, column=0, pady=20, padx=20, sticky='nsew')
        
        # Frame para botões
        botoes_frame = ctk.CTkFrame(frame)
        botoes_frame.grid(row=1, column=0, pady=10)
        
        btn_atualizar = ctk.CTkButton(botoes_frame, text="Atualizar Visualização", command=self.atualizar_visualizacao, width=150, height=35)
        btn_atualizar.pack(side='left', padx=10)
        
        btn_gerar_pdf = ctk.CTkButton(botoes_frame, text="Gerar PDF", command=self.gerar_pdf, width=150, height=35, fg_color="green")
        btn_gerar_pdf.pack(side='left', padx=10)
        
        self.atualizar_visualizacao()
    
    def limpar_cliente(self):
        self.cliente_nome_entry.delete(0, 'end')
        self.cliente_doc_entry.delete(0, 'end')
        messagebox.showinfo("Info", "Campos do cliente limpos!")
    
    def limpar_todos_itens(self):
        if messagebox.askyesno("Confirmar", "Deseja limpar todos os itens do orçamento?"):
            self.itens = []
            self.atualizar_lista_itens()
            messagebox.showinfo("Info", "Todos os itens foram removidos!")
    
    def adicionar_item(self):
        try:
            descricao = self.desc_entry.get()
            preco = float(self.preco_entry.get())
            quantidade = int(self.qtd_entry.get())
            
            if not descricao:
                messagebox.showwarning("Aviso", "Digite a descrição do item")
                return
            
            if preco <= 0 or quantidade <= 0:
                messagebox.showwarning("Aviso", "Preço e quantidade devem ser maiores que zero")
                return
            
            item = ItemOrcamento(descricao, preco, quantidade)
            self.itens.append(item)
            self.atualizar_lista_itens()
            
            # Limpar campos
            self.desc_entry.delete(0, 'end')
            self.preco_entry.delete(0, 'end')
            self.qtd_entry.delete(0, 'end')
            
            messagebox.showinfo("Sucesso", "Item adicionado com sucesso!")
            
        except ValueError:
            messagebox.showerror("Erro", "Preço e quantidade devem ser números válidos")
    
    def remover_item(self):
        selecionado = self.tree_itens.selection()
        if selecionado:
            if messagebox.askyesno("Confirmar", "Deseja remover o item selecionado?"):
                index = self.tree_itens.index(selecionado[0])
                del self.itens[index]
                self.atualizar_lista_itens()
                messagebox.showinfo("Sucesso", "Item removido com sucesso!")
        else:
            messagebox.showwarning("Aviso", "Selecione um item para remover")
    
    def atualizar_lista_itens(self):
        # Limpar treeview
        for item in self.tree_itens.get_children():
            self.tree_itens.delete(item)
        
        # Adicionar itens
        for item in self.itens:
            self.tree_itens.insert('', 'end', values=(
                item.descricao,
                f"R$ {item.preco:.2f}",
                item.quantidade,
                f"R$ {item.total:.2f}"
            ))
        
        # Atualizar visualização se a aba estiver ativa
        self.atualizar_visualizacao()
    
    def atualizar_visualizacao(self):
        self.cliente_atual.nome = self.cliente_nome_entry.get()
        self.cliente_atual.documento = self.cliente_doc_entry.get()
        
        total_geral = sum(item.total for item in self.itens)
        
        visualizacao = f"""
{'='*80}
{'ORÇAMENTO':^80}
{'='*80}

EMPRESA:
{self.empresa.nome if self.empresa.nome else 'Não configurado'}
Email: {self.empresa.email if self.empresa.email else 'Não configurado'}
Instagram: {self.empresa.instagram if self.empresa.instagram else 'Não configurado'}
Telefone: {self.empresa.telefone if self.empresa.telefone else 'Não configurado'}
Endereço: {self.empresa.endereco if self.empresa.endereco else 'Não configurado'}

{'='*80}

CLIENTE:
Nome: {self.cliente_atual.nome if self.cliente_atual.nome else 'Não informado'}
CPF/CNPJ: {self.cliente_atual.documento if self.cliente_atual.documento else 'Não informado'}

{'='*80}
DATA: {datetime.now().strftime('%d/%m/%Y')}

ITENS DO ORÇAMENTO:
{'='*80}
{'Item':<50} {'Preço Unit.':<15} {'Qtd':<10} {'Total':<15}
{'-'*80}
"""
        
        if not self.itens:
            visualizacao += f"{'Nenhum item adicionado':^80}\n"
        else:
            for item in self.itens:
                descricao = item.descricao[:47] + "..." if len(item.descricao) > 47 else item.descricao
                visualizacao += f"{descricao:<50} R$ {item.preco:>10.2f}   {item.quantidade:>6}     R$ {item.total:>10.2f}\n"
        
        visualizacao += f"""
{'-'*80}
{'TOTAL GERAL':>60} R$ {total_geral:>10.2f}
{'='*80}

Observações:
- Este orçamento é válido por 30 dias
- Pagamento à vista ou conforme combinado
- Para mais informações, entre em contato

{self.empresa.nome if self.empresa.nome else 'Empresa'}
{self.empresa.telefone if self.empresa.telefone else 'Telefone não cadastrado'}
"""
        
        self.resumo_text.delete("1.0", "end")
        self.resumo_text.insert("1.0", visualizacao)
    
    def selecionar_logo(self):
        filename = filedialog.askopenfilename(
            title="Selecionar Logo",
            filetypes=[("Arquivos de imagem", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        if filename:
            self.empresa.logo_path = filename
            self.logo_label.configure(text=os.path.basename(filename))
    
    def salvar_empresa(self):
        self.empresa.nome = self.empresa_entries['nome'].get()
        self.empresa.email = self.empresa_entries['email'].get()
        self.empresa.instagram = self.empresa_entries['instagram'].get()
        self.empresa.telefone = self.empresa_entries['telefone'].get()
        self.empresa.endereco = self.empresa_entries['endereco'].get()
        
        dados = {
            'nome': self.empresa.nome,
            'email': self.empresa.email,
            'instagram': self.empresa.instagram,
            'telefone': self.empresa.telefone,
            'endereco': self.empresa.endereco,
            'logo_path': self.empresa.logo_path
        }
        
        with open('config_empresa.json', 'w', encoding='utf-8') as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        
        messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
        self.atualizar_visualizacao()
    
    def carregar_dados(self):
        if os.path.exists('config_empresa.json'):
            try:
                with open('config_empresa.json', 'r', encoding='utf-8') as f:
                    dados = json.load(f)
                    self.empresa.nome = dados.get('nome', 'SUPER RASTREAMENTO')
                    self.empresa.email = dados.get('email', 'SUPERRASTREAMENTO2023@GMAIL.COM')
                    self.empresa.instagram = dados.get('instagram', '@SUPERRASTREMENTO_')
                    self.empresa.telefone = dados.get('telefone', '(98)992406421')
                    self.empresa.endereco = dados.get('endereco', 'Rua Arlindo Meneses, 144, Bom Jardim-MA')
                    self.empresa.logo_path = dados.get('logo_path')
            except:
                pass
    
    def gerar_pdf(self):
        if not self.itens:
            messagebox.showwarning("Aviso", "Adicione itens ao orçamento")
            return
        
        if not self.empresa.nome:
            messagebox.showwarning("Aviso", "Configure os dados da empresa antes de gerar o PDF")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"orcamento_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if filename:
            self.criar_pdf(filename)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\n{filename}")
    
    def criar_pdf(self, filename):
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        
        # Margens
        left_margin = 50
        right_margin = width - 50
        y_position = height - 50
        
        # Layout: Logo à esquerda e informações da empresa à direita
        logo_width = 0
        logo_height = 0
        
        # Logo na parte superior esquerda
        if self.empresa.logo_path and os.path.exists(self.empresa.logo_path):
            try:
                img = ImageReader(self.empresa.logo_path)
                logo_width = 100
                logo_height = 100
                c.drawImage(img, left_margin, y_position - logo_height, width=logo_width, height=logo_height, preserveAspectRatio=True)
            except Exception as e:
                print(f"Erro ao carregar logo: {e}")
        
        # Informações da empresa à direita do logo
        info_x = left_margin + logo_width + 20 if logo_width > 0 else left_margin
        info_y = y_position - 15
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(info_x, info_y, self.empresa.nome)
        info_y -= 20
        
        c.setFont("Helvetica", 9)
        c.drawString(info_x, info_y, f"Email: {self.empresa.email}")
        info_y -= 15
        c.drawString(info_x, info_y, f"Instagram: {self.empresa.instagram}")
        info_y -= 15
        c.drawString(info_x, info_y, f"Telefone: {self.empresa.telefone}")
        info_y -= 15
        c.drawString(info_x, info_y, f"Endereço: {self.empresa.endereco}")
        
        # Ajustar posição Y após o logo e informações
        y_position = y_position - max(logo_height, 100) - 20
        
        # Título ORÇAMENTO centralizado
        c.setFont("Helvetica-Bold", 18)
        titulo_width = c.stringWidth("ORÇAMENTO", "Helvetica-Bold", 18)
        c.drawString((width - titulo_width) / 2, y_position, "ORÇAMENTO")
        y_position -= 30
        
        # Linha separadora
        c.line(left_margin, y_position, right_margin, y_position)
        y_position -= 25
        
        # Dados do Cliente
        c.setFont("Helvetica-Bold", 12)
        c.drawString(left_margin, y_position, "CLIENTE:")
        y_position -= 20
        
        c.setFont("Helvetica", 10)
        c.drawString(left_margin + 10, y_position, f"Nome: {self.cliente_atual.nome if self.cliente_atual.nome else 'Não informado'}")
        y_position -= 15
        c.drawString(left_margin + 10, y_position, f"CPF/CNPJ: {self.cliente_atual.documento if self.cliente_atual.documento else 'Não informado'}")
        y_position -= 25
        
        # Data
        c.drawString(left_margin, y_position, f"Data: {datetime.now().strftime('%d/%m/%Y')}")
        y_position -= 20
        
        # Tabela de itens
        c.setFont("Helvetica-Bold", 10)
        c.drawString(left_margin, y_position, "Descrição")
        c.drawString(left_margin + 300, y_position, "Preço Unit.")
        c.drawString(left_margin + 400, y_position, "Qtd")
        c.drawString(left_margin + 450, y_position, "Total")
        y_position -= 10
        c.line(left_margin, y_position + 5, right_margin, y_position + 5)
        y_position -= 15
        
        c.setFont("Helvetica", 9)
        total_geral = 0
        for item in self.itens:
            if y_position < 100:
                c.showPage()
                y_position = height - 50
                c.setFont("Helvetica", 9)
            
            descricao = item.descricao[:45] if len(item.descricao) > 45 else item.descricao
            c.drawString(left_margin, y_position, descricao)
            c.drawString(left_margin + 300, y_position, f"R$ {item.preco:.2f}")
            c.drawString(left_margin + 400, y_position, str(item.quantidade))
            c.drawString(left_margin + 450, y_position, f"R$ {item.total:.2f}")
            y_position -= 15
            total_geral += item.total
        
        # Espaço antes do total
        y_position -= 20
        
        # Linha antes do total
        c.line(left_margin, y_position + 5, right_margin, y_position + 5)
        y_position -= 15
        
        # Total Geral com espaçamento adequado
        c.setFont("Helvetica-Bold", 12)
        c.drawString(left_margin + 350, y_position, "TOTAL GERAL:")
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(colors.red)
        c.drawString(left_margin + 450, y_position, f"R$ {total_geral:,.2f}".replace(',', '.'))
        c.setFillColor(colors.black)
        y_position -= 40
        
        # Observações
        c.setFont("Helvetica-Bold", 10)
        c.drawString(left_margin, y_position, "Observações:")
        y_position -= 15
        c.setFont("Helvetica", 9)
        c.drawString(left_margin + 10, y_position, "- Este orçamento é válido por 30 dias")
        y_position -= 15
        c.drawString(left_margin + 10, y_position, "- Pagamento à vista ou conforme combinado")
        y_position -= 15
        c.drawString(left_margin + 10, y_position, "- Para mais informações, entre em contato")
        y_position -= 30
        
        # Rodapé
        c.setFont("Helvetica", 8)
        c.drawString(left_margin, y_position, self.empresa.nome)
        y_position -= 12
        c.drawString(left_margin, y_position, self.empresa.telefone)
        
        c.save()
    
    def run(self):
        self.root.mainloop()

def main():
    app = SistemaOrcamentos()
    app.run()

if __name__ == "__main__":
    main()