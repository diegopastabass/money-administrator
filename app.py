import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_FILE = 'data.json'

# --- MANEJO DE DATOS ---

def cargar_datos():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def guardar_datos(data):
    with open(DB_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def obtener_balance_global(data):
    total = 0.0
    for fecha, transacciones in data.items():
        for t in transacciones:
            monto = float(t['monto'])
            if t['tipo'] == '+':
                total += monto
            else:
                total -= monto
    return total

def obtener_ultimos_movimientos(data):
    todos = []
    for fecha, lista in data.items():
        for t in lista:
            dt = datetime.strptime(fecha, "%d-%m-%y")
            todos.append({
    'fecha': fecha, 
    'dt': dt, 
    'monto': t['monto'], 
    'tipo': t['tipo'], 
    'comentario': t.get('comentario', '') # Usa .get para evitar errores si no existe
})
    
    todos.sort(key=lambda x: x['dt'], reverse=True)
    return todos[:10]

def obtener_movimientos_mes(data, mes_num):
    movimientos = []
    balance_mes = 0.0
    
    for fecha, lista in data.items():
        dt = datetime.strptime(fecha, "%d-%m-%y")
        if dt.month == int(mes_num):
            for t in lista:
                monto = float(t['monto'])
                if t['tipo'] == '+':
                    balance_mes += monto
                else:
                    balance_mes -= monto
                movimientos.append({
    'fecha': fecha, 
    'monto': monto, 
    'tipo': t['tipo'],
    'comentario': t.get('comentario', '')
})
    
    return movimientos, balance_mes

# --- RUTAS ---

@app.route('/')
def index():
    data = cargar_datos()
    balance = obtener_balance_global(data)
    return render_template('index.html', balance=balance)

@app.route('/balance')
def balance():
    data = cargar_datos()
    total = obtener_balance_global(data)
    ultimos = obtener_ultimos_movimientos(data)
    return render_template('balance.html', total=total, movimientos=ultimos)

@app.route('/mensual', methods=['GET', 'POST'])
def mensual():
    movimientos = None
    balance_mes = 0
    mes_seleccionado = ""
    
    if request.method == 'POST':
        mes_seleccionado = request.form.get('mes')
        data = cargar_datos()
        movimientos, balance_mes = obtener_movimientos_mes(data, mes_seleccionado)
        
    return render_template('mensual.html', movimientos=movimientos, balance=balance_mes, mes_actual=mes_seleccionado)

@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        monto = float(request.form.get('monto'))
        tipo = request.form.get('tipo')
        fecha = request.form.get('fecha') or datetime.now().strftime("%d-%m-%y")
        comentario = request.form.get('comentario') or "" # <--- NUEVO
        
        # (Lógica de formato de fecha igual que antes...)
        if '-' in fecha and len(fecha.split('-')[0]) == 4:
            obj_date = datetime.strptime(fecha, "%Y-%m-%d")
            fecha = obj_date.strftime("%d-%m-%y")

        data = cargar_datos()
        if fecha not in data:
            data[fecha] = []
        
        data[fecha].append({
            "monto": monto, 
            "tipo": tipo, 
            "comentario": comentario
        })
        
        guardar_datos(data)
        return redirect(url_for('balance'))
        
    return render_template('agregar.html')

if __name__ == '__main__':
    app.run(debug=True)