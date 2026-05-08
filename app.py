from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import cv2
import numpy as np
import base64
from deepface import DeepFace
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Configurações do Banco de Dados
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/analise_ia'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'uma_chave_muito_secreta_e_complexa'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login' # Redireciona se tentar acessar o dashboard sem logar

# Modelo do Usuário Atualizado
class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# --- ROTAS DE NAVEGAÇÃO ---

@app.route('/')
def index():
    return render_template('menup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    tipo = request.args.get('tipo', 'Idoso')
    
    if request.method == 'POST':
        # Tenta pegar os dados tanto de um formulário quanto de um JSON enviado pelo JS
        if request.is_json:
            dados = request.get_json()
            email = dados.get('email')
            senha = dados.get('senha')
        else:
            email = request.form.get('email')
            senha = request.form.get('senha')

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.senha, senha):
            login_user(usuario)
            # Retorna JSON para o JavaScript saber que deu certo
            return jsonify({
                'success': True, 
                'message': 'Bem-vindo!',
                'nome': usuario.nome
            }), 200
        
        return jsonify({'success': False, 'message': 'E-mail ou senha incorretos'}), 401
        
    return render_template('login.html', tipo=tipo)

@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        dados = request.get_json() if request.is_json else request.form
        
        # Criptografando a senha antes de salvar
        senha_hash = generate_password_hash(dados['senha'])
        
        novo_usuario = Usuario(
            nome=dados['nome'],
            email=dados['email'],
            senha=senha_hash
        )
        
        try:
            db.session.add(novo_usuario)
            db.session.commit()
            return jsonify({'success': True}), 201
        except Exception:
            db.session.rollback()
            return jsonify({'erro': 'E-mail já cadastrado'}), 400

    return render_template('cadastro.html')

@app.route('/dashboard')
@login_required # Protege a rota: só logado acessa
def dashboard():
    return render_template('dashboard.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- ROTA DE INTELIGÊNCIA ARTIFICIAL ---

@app.route('/analisar_expressao', methods=['POST'])
def analisar():
    try:
        data = request.json['image']
        encoded_data = data.split(',')[1]
        
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # Analisa apenas se detectar um rosto para evitar travamentos
        res = DeepFace.analyze(img, actions=['emotion'], enforce_detection=True)
        emo = res[0]['dominant_emotion']
        
        # Mapeamento para português (opcional)
        traducoes = {
            'happy': 'feliz', 'sad': 'triste', 'angry': 'bravo', 
            'neutral': 'neutro', 'surprise': 'surpreso'
        }
        emo_pt = traducoes.get(emo, emo)
        
        return jsonify({'emocao': emo_pt})
    except Exception as e:
        return jsonify({'emocao': 'Rosto não detectado'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Cria as tabelas se não existirem
    app.run(debug=True)