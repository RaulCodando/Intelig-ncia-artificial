import tkinter as tk
from tkinter import messagebox, ttk

class Variavel:
    def __init__(self, nome, tipo, valores_possiveis=None):
        self.nome = nome
        self.tipo = tipo
        self.valores_possiveis = valores_possiveis if valores_possiveis else []

    def __str__(self):
        if self.tipo == "categórica":
            return f"Variável: {self.nome} ({self.tipo}, valores: {self.valores_possiveis})"
        return f"Variável: {self.nome} ({self.tipo})"


class Fato:
    def __init__(self, variavel, operador, valor):
        self.variavel = variavel
        self.operador = operador
        self.valor = valor

    def __str__(self):
        return f"{self.variavel.nome} {self.operador} {self.valor}"


class Regra:
    def __init__(self, descricao, condicoes, conclusao):
        """
        condicoes: lista de tuplas (variavel, operador, valor, conjuncao)
        conclusao: objeto Fato
        """
        self.descricao = descricao
        self.condicoes = condicoes
        self.conclusao = conclusao

    def __str__(self):
        partes = []
        for (var, op, val, conj) in self.condicoes:
            partes.append(f"{var.nome} {op} {val}")
            if conj:
                partes.append(conj)
        premissas_texto = " ".join(partes)
        return f"{self.descricao}: SE {premissas_texto} ENTÃO {self.conclusao}"
    
class MotorInferencia:
    def __init__(self, fatos, regras):
        self.fatos = {f.variavel.nome: f.valor for f in fatos}
        self.regras = regras

    def encadeamento_para_frente(self):
        novos = True
        while novos:
            novos = False
            for regra in self.regras:
                if regra.conclusao.variavel.nome not in self.fatos:
                    if all(self._verifica_condicao(cond) for cond in regra.condicoes):
                        self.fatos[regra.conclusao.variavel.nome] = regra.conclusao.valor
                        novos = True
        return self.fatos

    def encadeamento_para_tras(self, objetivo):
        if objetivo in self.fatos:
            return self.fatos[objetivo]
        for regra in self.regras:
            if regra.conclusao.variavel.nome == objetivo:
                if all(self._verifica_condicao(cond) for cond in regra.condicoes):
                    self.fatos[objetivo] = regra.conclusao.valor
                    return regra.conclusao.valor
        return None

    def _verifica_condicao(self, cond):
        var, op, val, conj = cond
        if var.nome not in self.fatos:
            return False
        val_atual = self.fatos[var.nome]
        if op == "=":
            return str(val_atual) == str(val)
        else:
            try:
                val_atual = float(val_atual)
                val = float(val)
            except:
                return False
            if op == ">": return val_atual > val
            if op == "<": return val_atual < val
            if op == ">=": return val_atual >= val
            if op == "<=": return val_atual <= val
        return False

class SistemaEspecialistaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Especialista - Protótipo")

        self.variaveis = []
        self.fatos = []
        self.regras = []

        # Frame dos botões
        frame_botoes = tk.Frame(root)
        frame_botoes.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        tk.Button(frame_botoes, text="Criar Variável", command=self.criar_variavel).pack(fill=tk.X, pady=2)
        tk.Button(frame_botoes, text="Criar Regra", command=self.criar_regra).pack(fill=tk.X, pady=2)

        tk.Label(frame_botoes, text="Listar:", font=("Arial", 10, "bold")).pack(pady=5)
        tk.Button(frame_botoes, text="Variáveis", command=self.listar_variaveis).pack(fill=tk.X, pady=2)
        tk.Button(frame_botoes, text="Fatos", command=self.listar_fatos).pack(fill=tk.X, pady=2)
        tk.Button(frame_botoes, text="Regras", command=self.listar_regras).pack(fill=tk.X, pady=2)

        tk.Button(frame_botoes, text="Executar", command=self.janela_execucao).pack(fill=tk.X, pady=5)
        tk.Button(frame_botoes, text="Sair", command=root.quit, fg="red").pack(side=tk.BOTTOM, pady=5)

    # -------- CRIAÇÃO DE VARIÁVEL --------
    def criar_variavel(self):
        janela = tk.Toplevel(self.root)
        janela.title("Criar Variável")

        tk.Label(janela, text="Nome:").pack()
        entrada_nome = tk.Entry(janela)
        entrada_nome.pack()

        tk.Label(janela, text="Tipo (numérica/categórica):").pack()
        entrada_tipo = ttk.Combobox(janela, values=["numérica", "categórica"])
        entrada_tipo.pack()

        tk.Label(janela, text="Valores possíveis (somente para categóricas, separados por vírgula):").pack()
        entrada_valores = tk.Entry(janela, width=40)
        entrada_valores.pack()

        def salvar():
            nome = entrada_nome.get()
            tipo = entrada_tipo.get().lower()
            valores = entrada_valores.get().split(",") if entrada_valores.get() else []

            if nome and tipo in ["numérica", "categórica"]:
                valores = [v.strip() for v in valores if v.strip()]
                self.variaveis.append(Variavel(nome, tipo, valores))
                messagebox.showinfo("Sucesso", f"Variável '{nome}' criada.")
                janela.destroy()
            else:
                messagebox.showerror("Erro", "Preencha corretamente os campos.")

        tk.Button(janela, text="Salvar", command=salvar).pack(pady=5)

    # -------- CRIAÇÃO DE REGRA --------
    def criar_regra(self):
        if not self.variaveis:
            messagebox.showerror("Erro", "Crie variáveis antes de criar regras.")
            return

        janela = tk.Toplevel(self.root)
        janela.title("Criar Regra")

        tk.Label(janela, text="Descrição da regra:").pack()
        entrada_desc = tk.Entry(janela, width=40)
        entrada_desc.pack()

        frame_condicoes = tk.Frame(janela)
        frame_condicoes.pack(pady=5)

        condicoes = []

        def adicionar_condicao():
            sub_janela = tk.Toplevel(janela)
            sub_janela.title("Adicionar Condição")

            tk.Label(sub_janela, text="Variável:").pack()
            var_cb = ttk.Combobox(sub_janela, values=[v.nome for v in self.variaveis])
            var_cb.pack()

            op_cb = ttk.Combobox(sub_janela, values=["=", ">", "<", ">=", "<="])
            op_cb.pack()

            valor_cb = ttk.Combobox(sub_janela, values=[])
            valor_cb.pack()

            conj_cb = ttk.Combobox(sub_janela, values=["E", "OU", ""])
            conj_cb.current(2)
            conj_cb.pack()

            def atualizar_opcoes(event=None):
                nome_var = var_cb.get()
                var = next((v for v in self.variaveis if v.nome == nome_var), None)
                if var:
                    if var.tipo == "categórica":
                        op_cb["values"] = ["="]
                        valor_cb["values"] = var.valores_possiveis
                    else:
                        op_cb["values"] = ["=", ">", "<", ">=", "<="]
                        valor_cb["values"] = []

            var_cb.bind("<<ComboboxSelected>>", atualizar_opcoes)

            def salvar_condicao():
                nome_var = var_cb.get()
                operador = op_cb.get()
                valor = valor_cb.get()
                conjuncao = conj_cb.get()

                var = next((v for v in self.variaveis if v.nome == nome_var), None)
                if var and operador and valor:
                    condicoes.append((var, operador, valor, conjuncao))
                    tk.Label(frame_condicoes, text=f"{var.nome} {operador} {valor} {conjuncao}").pack(anchor="w")
                    sub_janela.destroy()
                else:
                    messagebox.showerror("Erro", "Preencha todos os campos corretamente.")

            tk.Button(sub_janela, text="Salvar Condição", command=salvar_condicao).pack(pady=5)

        tk.Button(janela, text="Adicionar Condição", command=adicionar_condicao).pack()

        # Conclusão
        tk.Label(janela, text="Conclusão da regra:").pack(pady=5)
        concl_var_cb = ttk.Combobox(janela, values=[v.nome for v in self.variaveis])
        concl_var_cb.pack()
        concl_op_cb = ttk.Combobox(janela, values=["=", ">", "<", ">=", "<="])
        concl_op_cb.pack()
        concl_val_cb = ttk.Combobox(janela, values=[])
        concl_val_cb.pack()

        def atualizar_conclusao(event=None):
            nome_var = concl_var_cb.get()
            var = next((v for v in self.variaveis if v.nome == nome_var), None)
            if var:
                if var.tipo == "categórica":
                    concl_op_cb["values"] = ["="]
                    concl_val_cb["values"] = var.valores_possiveis
                else:
                    concl_op_cb["values"] = ["=", ">", "<", ">=", "<="]
                    concl_val_cb["values"] = []

        concl_var_cb.bind("<<ComboboxSelected>>", atualizar_conclusao)

        def salvar_regra():
            desc = entrada_desc.get()
            nome_var = concl_var_cb.get()
            op = concl_op_cb.get()
            val = concl_val_cb.get()
            var = next((v for v in self.variaveis if v.nome == nome_var), None)

            if desc and condicoes and var and op and val:
                conclusao = Fato(var, op, val)
                self.regras.append(Regra(desc, condicoes, conclusao))
                messagebox.showinfo("Sucesso", f"Regra '{desc}' criada.")
                janela.destroy()
            else:
                messagebox.showerror("Erro", "Preencha todos os campos corretamente.")

        tk.Button(janela, text="Salvar Regra", command=salvar_regra).pack(pady=10)

    # -------- LISTAGENS --------
    def listar_variaveis(self):
        self._mostrar_lista("Variáveis", self.variaveis)

    def listar_fatos(self):
        self._mostrar_lista("Fatos", self.fatos)

    def listar_regras(self):
        self._mostrar_lista("Regras", self.regras)

    def _mostrar_lista(self, titulo, itens):
        janela = tk.Toplevel(self.root)
        janela.title(f"Lista de {titulo}")

        if not itens:
            tk.Label(janela, text=f"Nenhum {titulo.lower()} cadastrado.").pack(pady=10)
        else:
            for i, item in enumerate(itens, 1):
                tk.Label(janela, text=f"{i}. {item}", anchor="w", justify="left").pack(fill=tk.X, padx=10, pady=2)

    # -------- EXECUÇÃO --------
    def janela_execucao(self):
        janela = tk.Toplevel(self.root)
        janela.title("Execução do Sistema")

        # Aqui ficará a criação de fatos apenas dentro da execução
        tk.Label(janela, text="Criar Fato para Execução:").pack(pady=5)
        tk.Button(janela, text="Criar Fato", command=self.criar_fato_execucao).pack(pady=5)
        tk.Button(janela, text="Fazer Inferência", command=self.fazer_inferencia).pack(pady=5)

    def fazer_inferencia(self):
        if not self.fatos or not self.regras:
            messagebox.showerror("Erro", "Crie fatos e regras antes de executar a inferência.")
            return

        janela = tk.Toplevel(self.root)
        janela.title("Escolha o tipo de inferência")

        tk.Label(janela, text="Escolha o tipo de inferência:").pack(pady=5)
        tipo_cb = ttk.Combobox(janela, values=["Encadeamento para Frente", "Encadeamento para Trás"])
        tipo_cb.pack()
        tipo_cb.current(0)

        tk.Label(janela, text="(Para encadeamento para trás, informe a variável objetivo)").pack(pady=5)
        objetivo_entry = tk.Entry(janela)
        objetivo_entry.pack()

        def executar():
            motor = MotorInferencia(self.fatos, self.regras)
            tipo = tipo_cb.get()
            if tipo == "Encadeamento para Frente":
                resultado = motor.encadeamento_para_frente()
                texto = "\n".join([f"{var}: {val}" for var, val in resultado.items()])
                messagebox.showinfo("Resultado - Encadeamento para Frente", texto)
            else:
                objetivo = objetivo_entry.get()
                if not objetivo:
                    messagebox.showerror("Erro", "Informe a variável objetivo para encadeamento para trás.")
                    return
                valor = motor.encadeamento_para_tras(objetivo)
                if valor is not None:
                    messagebox.showinfo("Resultado - Encadeamento para Trás", f"{objetivo} = {valor}")
                else:
                    messagebox.showinfo("Resultado - Encadeamento para Trás", f"Não foi possível inferir {objetivo}.")
            janela.destroy()

        tk.Button(janela, text="Executar", command=executar).pack(pady=5)

    def criar_fato_execucao(self):
        if not self.variaveis:
            messagebox.showerror("Erro", "Crie variáveis antes de criar fatos.")
            return

        janela = tk.Toplevel(self.root)
        janela.title("Criar Fato")

        tk.Label(janela, text="Selecione a variável:").pack()
        variavel_cb = ttk.Combobox(janela, values=[v.nome for v in self.variaveis])
        variavel_cb.pack()

        operador_cb = ttk.Combobox(janela, values=[])
        operador_cb.pack()

        valor_cb = ttk.Combobox(janela, values=[])
        valor_cb.pack()

        def atualizar_opcoes(event=None):
            nome_var = variavel_cb.get()
            var = next((v for v in self.variaveis if v.nome == nome_var), None)
            if var:
                if var.tipo == "numérica":
                    operador_cb["values"] = ["=", ">", "<", ">=", "<="]
                    valor_cb["values"] = []
                else:
                    operador_cb["values"] = ["="]
                    valor_cb["values"] = var.valores_possiveis

        variavel_cb.bind("<<ComboboxSelected>>", atualizar_opcoes)

        def salvar():
            nome_var = variavel_cb.get()
            operador = operador_cb.get()
            valor = valor_cb.get()
            var = next((v for v in self.variaveis if v.nome == nome_var), None)
            if var and operador and valor:
                self.fatos.append(Fato(var, operador, valor))
                messagebox.showinfo("Sucesso", f"Fato '{var.nome} {operador} {valor}' criado.")
                janela.destroy()
            else:
                messagebox.showerror("Erro", "Todos os campos devem ser preenchidos.")

        tk.Button(janela, text="Salvar", command=salvar).pack(pady=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaEspecialistaApp(root)
    root.mainloop()
