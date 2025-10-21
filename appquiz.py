import customtkinter as ctk
import mysql.connector
from PIL import Image

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="pense_rapido"
    )

def clear_screen(app):
    for widget in app.winfo_children():
        widget.destroy()

def criar_menu(app):
    menu_frame = ctk.CTkFrame(app)
    menu_frame.pack(fill="both", expand=True)
    img = ctk.CTkImage(light_image=Image.open("logopr.png"), size=(400, 200))    
    ctk.CTkLabel(menu_frame, text="", image=img).pack(pady=0)

    btn_cadastro = ctk.CTkButton(menu_frame, text="Cadastrar Perguntas", command=lambda: tela_categorias(app), width=200, height=40)
    btn_cadastro.pack(pady=20)

    btn_play = ctk.CTkButton(menu_frame, text="Iniciar Quiz", command=lambda: tela_quiz_categoria(app), width=200, height=40)
    btn_play.pack(pady=10)

def tela_quiz_placeholder(app):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)
    label = ctk.CTkLabel(frame, text="Quiz em desenvolvimento! Volte ao menu para cadastrar perguntas.", font=("Arial", 16))
    label.pack(pady=50)
    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app))
    btn_voltar.pack(pady=20)

def tela_categorias(app):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    titulo = ctk.CTkLabel(frame, text="Escolha a Categoria para Cadastro", font=("Arial", 20, "bold"))
    titulo.pack(pady=30)

    categorias = ["Banco de Dados", "Português", "História", "Geografia", "Programação", "Manutenção de Software", "LGPD"]

    for cat in categorias:
        btn_cat = ctk.CTkButton(frame, text=cat, command=lambda c=cat: tela_cadastro_pergunta(app, c), width=250, height=40)
        btn_cat.pack(pady=10)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app))
    btn_voltar.pack(pady=20)

def tela_cadastro_pergunta(app, categoria):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    titulo = ctk.CTkLabel(frame, text=f"Cadastrar Pergunta - Categoria: {categoria}", font=("Arial", 20, "bold"))
    titulo.pack(pady=10)

    lbl_pergunta = ctk.CTkLabel(frame, text="Pergunta:", font=("Arial", 14, "bold"))
    lbl_pergunta.pack(pady=5)
    pergunta_entry = ctk.CTkEntry(frame, placeholder_text="Digite a pergunta", height=40, width=550)
    pergunta_entry.pack(pady=5)

    lbl_resposta = ctk.CTkLabel(frame, text="Resposta Correta:", font=("Arial", 14, "bold"))
    lbl_resposta.pack(pady=(20, 3))
    resposta_entry = ctk.CTkEntry(frame, placeholder_text="Digite a resposta correta (texto livre)", height=40, width=550)
    resposta_entry.pack(pady=5)

    def salvar():
        pergunta = pergunta_entry.get().strip()
        resposta = resposta_entry.get().strip()

        if not pergunta or not resposta:
            aviso = ctk.CTkLabel(frame, text="Preencha a pergunta e a resposta corretamente!", text_color="red", font=("Arial", 12))
            aviso.pack(pady=10)
            return

        try:
            conn = conectar()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO perguntas (pergunta, categoria, resposta) VALUES (%s, %s, %s)",
                (pergunta , categoria, resposta)
            )
            conn.commit()
            conn.close()

            sucesso = ctk.CTkLabel(frame, text="Pergunta cadastrada com sucesso!", text_color="green", font=("Arial", 14, "bold"))
            sucesso.pack(pady=20)

            pergunta_entry.delete(0, "end")
            resposta_entry.delete(0, "end")

        except mysql.connector.Error as err:
            erro = ctk.CTkLabel(frame, text=f"Erro no banco: {str(err)}", text_color="red", font=("Arial", 12))
            erro.pack(pady=10)

    btn_salvar = ctk.CTkButton(frame, text="Cadastrar", command=salvar, width=150, height=40)
    btn_salvar.pack(pady=20)

    def continuar():
        for widget in frame.winfo_children():
            if isinstance(widget, ctk.CTkLabel) and ("sucesso" in widget.cget("text").lower() or "erro" in widget.cget("text").lower() or "preencha" in widget.cget("text").lower()):
                widget.destroy()
        pergunta_entry.delete(0, "end")
        resposta_entry.delete(0, "end")

    btn_continuar = ctk.CTkButton(frame, text="Continuar Cadastrando", command=continuar, width=200, height=40)
    btn_continuar.pack(pady=5)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app), width=150, height=40)
    btn_voltar.pack(pady=10)

def tela_quiz_categoria(app):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    titulo = ctk.CTkLabel(frame, text="Escolha a Categoria do Quiz", font=("Arial", 20, "bold"))
    titulo.pack(pady=30)

    categorias = ["Banco de Dados", "Português", "História", "Geografia", "Programação", "Manutenção de Software", "LGPD"]

    for cat in categorias:
        btn_cat = ctk.CTkButton(frame, text=cat, width=250, height=40, command=lambda c=cat: iniciar_quiz(app, c))
        btn_cat.pack(pady=10)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", width=150, height=40, command=lambda: voltar_menu(app))
    btn_voltar.pack(pady=20)

def iniciar_quiz(app, categoria):
    clear_screen(app)
    frame = ctk.CTkFrame(app)
    frame.pack(fill="both", expand=True)

    titulo = ctk.CTkLabel(frame, text=f"Quiz - Categoria: {categoria}", font=("Arial", 20, "bold"))
    titulo.pack(pady=20)

    try:
        conn = conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT pergunta, resposta FROM perguntas WHERE categoria = %s ORDER BY RAND() LIMIT 1", (categoria,))
        resultado = cursor.fetchone()
        conn.close()

        if resultado:
            pergunta_texto, resposta_texto = resultado
        else:
            pergunta_texto, resposta_texto = None, None
    except Exception as e:
        pergunta_texto, resposta_texto = None, None

    if not pergunta_texto:
        lbl = ctk.CTkLabel(frame, text="Nenhuma pergunta disponível para esta categoria.", font=("Arial", 16))
        lbl.pack(pady=50)
        btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app), width=150, height=40)
        btn_voltar.pack(pady=20)
        return

    pergunta_label = ctk.CTkLabel(frame, text=pergunta_texto, font=("Arial", 16), wraplength=700)
    pergunta_label.pack(pady=30)

    resposta_label = ctk.CTkLabel(frame, text="", font=("Arial", 16), text_color="blue")
    resposta_label.pack(pady=20)

    def mostrar_resposta():
        resposta_label.configure(text=resposta_texto)

    btn_resposta = ctk.CTkButton(frame, text="Mostrar Resposta", command=mostrar_resposta, width=200, height=40)
    btn_resposta.pack(pady=10)

    btn_proxima = ctk.CTkButton(frame, text="Próxima Pergunta", command=lambda: iniciar_quiz(app, categoria), width=200, height=40)
    btn_proxima.pack(pady=10)

    btn_voltar = ctk.CTkButton(frame, text="Voltar ao Menu", command=lambda: voltar_menu(app), width=150, height=40)
    btn_voltar.pack(pady=20)

def voltar_menu(app):
    clear_screen(app)
    criar_menu(app)

if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("green")
    app = ctk.CTk()
    app.title("PenseRápido - Quiz Educacional")
    app.geometry("800x450")
    criar_menu(app)
    app.mainloop()
