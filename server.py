
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import random
import os
import io

app = Flask(__name__)
CORS(app)


available_names = []
selected_names = []

@app.route('/api/upload', methods=['POST'])
def upload_file():
    global available_names, selected_names
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'Dosya bulunamadı'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'Dosya seçilmedi'})
    
    try:
        df = pd.read_excel(file, engine='openpyxl')
        first_col = df.iloc[:, 0].dropna().astype(str).tolist()
        available_names = [name.strip() for name in first_col if name.strip()]
        selected_names = []
        
        return jsonify({
            'success': True,
            'message': f'{len(available_names)} isim yüklendi',
            'totalNames': len(available_names)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': f'Dosya okuma hatası: {str(e)}'})

@app.route('/api/draw', methods=['POST'])
def draw():
    global available_names, selected_names
    
    data = request.get_json()
    count = data.get('count', 1)
    
    pool = [x for x in available_names if x not in selected_names]
    
    if not pool:
        return jsonify({'success': False, 'error': 'Seçilebilecek isim kalmadı'})
    
    count = min(count, len(pool))
    winners = random.sample(pool, count)
    
    for name in winners:
        selected_names.append(name)
    
    return jsonify({
        'success': True,
        'winners': winners,
        'remaining': len(available_names) - len(selected_names)
    })

@app.route('/api/winners', methods=['GET'])
def get_winners():
    return jsonify({
        'success': True,
        'winners': selected_names,
        'remaining': len(available_names) - len(selected_names)
    })

@app.route('/api/clear', methods=['POST'])
def clear():
    global selected_names
    selected_names = []
    return jsonify({
        'success': True,
        'message': 'Kazananlar temizlendi',
        'remaining': len(available_names)
    })

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({
        'success': True,
        'totalLoaded': len(available_names),
        'remaining': len(available_names) - len(selected_names),
        'winnersCount': len(selected_names)
    })

@app.route('/api/export', methods=['GET'])
def export():
    if not selected_names:
        return jsonify({'success': False, 'error': 'Dışa aktarılacak kazanan yok'})
    
    df = pd.DataFrame({'Kazananlar': selected_names})
    output = io.BytesIO()
    df.to_excel(output, index=False, engine='openpyxl')
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='kazananlar.xlsx'
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)