from flask import Flask, render_template, request, redirect, flash, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'sua-chave-secreta-super-segura-aqui-123'

db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    is_completed = db.Column(db.Boolean, default=False)
    priority = db.Column(db.Integer, default=3) # 1=Alta, 2=Média, 3=Baixa
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'description': self.description,
            'is_completed': self.is_completed,
            'priority': self.priority,
            'created_at': self.created_at.strftime('%d/%m/%Y %H:%M')
        }

@app.route('/')
def index():
    # Ordena por prioridade (1=Alta, 2=Média, 3=Baixa) e depois por data de criação (mais recente primeiro)
    tasks = Task.query.order_by(Task.priority.asc(), Task.created_at.desc()).all()
    return render_template('index.html', tasks=tasks)

@app.route('/create', methods=["POST"])
def create_task():
    description = request.form['description'].strip()
    # Obtém a prioridade do formulário, garantindo que seja um inteiro e com valor padrão 3 (Baixa)
    try:
        priority = int(request.form.get('priority', 3))
    except ValueError:
        priority = 3 # Fallback se o valor não for um número
    
    if not description:
        flash('A descrição da tarefa não pode estar vazia!', 'error')
        return redirect('/')
    
    new_task = Task(description=description, priority=priority)
    db.session.add(new_task)
    db.session.commit()
    flash('Tarefa criada com sucesso!', 'success')
    return redirect('/')

@app.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    task = Task.query.get(task_id)
    
    if task:
        db.session.delete(task)
        db.session.commit()
        flash('Tarefa excluída com sucesso!', 'success')
    else:
        flash('Tarefa não encontrada!', 'error')
    
    return redirect('/')

@app.route('/update/<int:task_id>', methods=['POST'])
def update_task(task_id):
    task = Task.query.get(task_id)
    new_description = request.form['description'].strip()
    
    if not task:
        flash('Tarefa não encontrada!', 'error')
        return redirect('/')
    
    if not new_description:
        flash('A descrição da tarefa não pode estar vazia!', 'error')
        return redirect('/')
    
    task.description = new_description
    db.session.commit()
    flash('Tarefa atualizada com sucesso!', 'success')
    return redirect('/')

@app.route('/toggle/<int:task_id>', methods=['POST'])
def toggle_task(task_id):
    task = Task.query.get(task_id)
    if task:
        task.is_completed = not task.is_completed
        db.session.commit()
        status = "concluída" if task.is_completed else "pendente"
        flash(f'Tarefa marcada como {status}!', 'success')
    return redirect('/')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5153)