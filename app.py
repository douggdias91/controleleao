from flask import Flask, render_template, request, send_file
import sqlite3
import csv
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)

# ---------- Funções de Banco de Dados ----------
def criar_banco():
    conn = sqlite3.connect("historico.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS historico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            peca TEXT,
            quantidade INTEGER,
            data TEXT
        )
    """)
    conn.commit()
    conn.close()

def salvar_historico(nome, peca, quantidade, data):
    conn = sqlite3.connect("historico.db")
    c = conn.cursor()
    c.execute("INSERT INTO historico (nome, peca, quantidade, data) VALUES (?, ?, ?, ?)",
              (nome, peca, quantidade, data))
    conn.commit()
    conn.close()

def buscar_historico():
    conn = sqlite3.connect("historico.db")
    c = conn.cursor()
    c.execute("SELECT nome, peca, quantidade, data FROM historico ORDER BY id DESC")
    resultados = c.fetchall()
    conn.close()
    return resultados

# ---------- Função para carregar peças ----------
def carregar_pecas():
    with open("pecas.csv", newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

# ---------- Rotas ----------
@app.route("/", methods=["GET", "POST"])
def form():
    pecas = carregar_pecas()
    if request.method == "POST":
        nome = request.form.get("nome")
        peca = request.form.get("peca")
        quantidade = request.form.get("quantidade")
        data = datetime.now().strftime("%d/%m/%Y %H:%M")
        
        salvar_historico(nome, peca, quantidade, data)
        
        # Gerar PDF
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        pdf.drawString(100, 800, f"Solicitação de Peça")
        pdf.drawString(100, 780, f"Nome: {nome}")
        pdf.drawString(100, 760, f"Peça: {peca}")
        pdf.drawString(100, 740, f"Quantidade: {quantidade}")
        pdf.drawString(100, 720, f"Data: {data}")
        pdf.showPage()
        pdf.save()
        buffer.seek(0)
        
        return send_file(buffer, as_attachment=True, download_name="solicitacao.pdf", mimetype="application/pdf")
    
    return render_template("form.html", pecas=pecas)

@app.route("/admin")
def admin():
    historico = buscar_historico()
    return render_template("admin.html", historico=historico)

# ---------- Inicialização ----------
if __name__ == "__main__":
    criar_banco()
    app.run(host="0.0.0.0", port=5000)
