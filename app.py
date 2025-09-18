import sqlite3
from flask import Flask, render_template, request, redirect, url_for
import datetime

app = Flask(__name__)

# Função para inicializar o banco de dados
def init_db():
    conn = sqlite3.connect('chamados.db')
    cursor = conn.cursor()
    # Cria a tabela se ela não existir
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chamados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            usuario_relator TEXT NOT NULL,
            data_criacao TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Rota principal: o formulário para o usuário abrir um chamado
@app.route('/', methods=['GET', 'POST'])
def novo_chamado():
    if request.method == 'POST':
        # Pega os dados do formulário
        titulo = request.form['titulo']
        descricao = request.form['descricao']
        usuario = request.form['usuario']
        
        # Define os dados padrão
        data_atual = datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        status_inicial = 'Aberto'
        
        # Insere no banco de dados
        conn = sqlite3.connect('chamados.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO chamados (titulo, descricao, usuario_relator, data_criacao, status) VALUES (?, ?, ?, ?, ?)",
                       (titulo, descricao, usuario, data_atual, status_inicial))
        conn.commit()
        conn.close()
        
        # Redireciona para a página de sucesso ou para a lista de chamados
        return redirect(url_for('lista_chamados'))
        
    # Se for GET, apenas mostra o formulário
    return render_template('novo_chamado.html')

# Rota para a equipe de TI ver todos os chamados
@app.route('/chamados')
def lista_chamados():
    conn = sqlite3.connect('chamados.db')
    conn.row_factory = sqlite3.Row # Para acessar os dados por nome da coluna
    cursor = conn.cursor()
    
    # Pega o filtro de status da URL (ex: /chamados?status=Resolvido)
    status_filtro = request.args.get('status')
    
    if status_filtro and status_filtro != 'todos':
        cursor.execute("SELECT * FROM chamados WHERE status = ? ORDER BY id DESC", (status_filtro,))
    else:
        cursor.execute("SELECT * FROM chamados ORDER BY id DESC") # Pega todos, os mais recentes primeiro
        
    chamados = cursor.fetchall()
    conn.close()
    
    return render_template('lista_chamados.html', chamados=chamados)

# Rota para atualizar o status de um chamado
@app.route('/atualizar_status/<int:chamado_id>', methods=['POST'])
def atualizar_status(chamado_id):
    novo_status = request.form['status']
    
    conn = sqlite3.connect('chamados.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE chamados SET status = ? WHERE id = ?", (novo_status, chamado_id))
    conn.commit()
    conn.close()
    
    return redirect(url_for('lista_chamados'))

if __name__ == '__main__':
    init_db() # Garante que o banco de dados e a tabela foram criados
    app.run(debug=True) # Inicia o servidor