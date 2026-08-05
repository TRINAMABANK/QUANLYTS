import os
import sqlite3
import webbrowser
from threading import Timer
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder='static', static_url_path='')
DATABASE = 'assets.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DATABASE):
        # Create database file
        open(DATABASE, 'w').close()
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assets (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            spec TEXT,
            qty INTEGER DEFAULT 1,
            price REAL DEFAULT 0,
            remValue REAL DEFAULT 0,
            dept TEXT NOT NULL,
            tempDept TEXT,
            type TEXT NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            replacement TEXT
        )
    ''')
    conn.commit()
    
    # Check if empty, insert demo data
    cursor.execute('SELECT COUNT(*) FROM assets')
    count = cursor.fetchone()[0]
    if count == 0:
        demo_assets = [
            ("TS-2026-001", "Server Workstation AI Processing", "Dual Xeon, 128GB RAM, RTX 4090", 2, 120000000.0, 95000000.0, "Phòng R&D", "Phòng CNTT", "Hạ tầng Máy chủ", "2026-01-10", "Đang sử dụng", "TS-2026-005"),
            ("TS-2026-002", "Màn hình Chuyên dụng LG UltraFine 4K", "32 inch, IPS, 99% DCI-P3", 5, 25000000.0, 18000000.0, "Phòng Thiết Kế", "", "Thiết Bị Hiển Thị", "2026-02-15", "Đang sử dụng", ""),
            ("TS-2026-003", "Thiết bị Router Core Cisco Catalyst", "24-Port PoE+, 10Gbps SFP+", 1, 45000000.0, 30000000.0, "Phòng CNTT", "", "Thiết Bị Mạng", "2025-11-20", "Bảo trì", "TS-2026-008")
        ]
        cursor.executemany('''
            INSERT INTO assets (id, name, spec, qty, price, remValue, dept, tempDept, type, date, status, replacement)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', demo_assets)
        conn.commit()
    conn.close()

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/api/assets', methods=['GET'])
def get_assets():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM assets')
    rows = cursor.fetchall()
    conn.close()
    
    assets_list = []
    for r in rows:
        assets_list.append({
            'id': r['id'],
            'name': r['name'],
            'spec': r['spec'],
            'qty': r['qty'],
            'price': r['price'],
            'remValue': r['remValue'],
            'dept': r['dept'],
            'tempDept': r['tempDept'] if r['tempDept'] is not None else '',
            'type': r['type'],
            'date': r['date'],
            'status': r['status'],
            'replacement': r['replacement'] if r['replacement'] is not None else ''
        })
    return jsonify(assets_list)

@app.route('/api/assets', methods=['POST'])
def add_asset():
    data = request.json
    if not data or 'id' not in data or 'name' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if id already exists
    cursor.execute('SELECT id FROM assets WHERE id = ?', (data['id'],))
    if cursor.fetchone():
        conn.close()
        return jsonify({'error': f'Mã tài sản "{data["id"]}" đã tồn tại trên hệ thống!'}), 400
        
    try:
        cursor.execute('''
            INSERT INTO assets (id, name, spec, qty, price, remValue, dept, tempDept, type, date, status, replacement)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['id'],
            data['name'],
            data.get('spec', ''),
            data.get('qty', 1),
            data.get('price', 0.0),
            data.get('remValue', 0.0),
            data['dept'],
            data.get('tempDept', ''),
            data['type'],
            data['date'],
            data.get('status', 'Đang sử dụng'),
            data.get('replacement', '')
        ))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500
        
    conn.close()
    return jsonify({'success': True}), 201

@app.route('/api/assets/<asset_id>', methods=['PUT'])
def update_asset(asset_id):
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if exists
    cursor.execute('SELECT id FROM assets WHERE id = ?', (asset_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': f'Không tìm thấy tài sản với mã {asset_id}'}), 404
        
    try:
        cursor.execute('''
            UPDATE assets
            SET name = ?, spec = ?, qty = ?, price = ?, remValue = ?, dept = ?, tempDept = ?, type = ?, date = ?, status = ?, replacement = ?
            WHERE id = ?
        ''', (
            data['name'],
            data.get('spec', ''),
            data.get('qty', 1),
            data.get('price', 0.0),
            data.get('remValue', 0.0),
            data['dept'],
            data.get('tempDept', ''),
            data['type'],
            data['date'],
            data.get('status', 'Đang sử dụng'),
            data.get('replacement', ''),
            asset_id
        ))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500
        
    conn.close()
    return jsonify({'success': True})

@app.route('/api/assets/<asset_id>', methods=['DELETE'])
def delete_asset(asset_id):
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if exists
    cursor.execute('SELECT id FROM assets WHERE id = ?', (asset_id,))
    if not cursor.fetchone():
        conn.close()
        return jsonify({'error': f'Không tìm thấy tài sản với mã {asset_id}'}), 404
        
    try:
        cursor.execute('DELETE FROM assets WHERE id = ?', (asset_id,))
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500
        
    conn.close()
    return jsonify({'success': True})

@app.route('/api/assets/delete-bulk', methods=['POST'])
def delete_bulk_assets():
    data = request.json
    if not data or 'ids' not in data or not isinstance(data['ids'], list):
        return jsonify({'error': 'Dữ liệu không hợp lệ. Cần gửi danh sách mã tài sản "ids".'}), 400
        
    ids = data['ids']
    if not ids:
        return jsonify({'success': True, 'count': 0})
        
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Use parameterized query to delete list of ids
        placeholders = ','.join(['?'] * len(ids))
        cursor.execute(f'DELETE FROM assets WHERE id IN ({placeholders})', ids)
        conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500
        
    conn.close()
    return jsonify({'success': True, 'count': len(ids)})

@app.route('/api/assets/bulk', methods=['POST'])
def bulk_upsert_assets():
    data = request.json
    if not data or not isinstance(data, list):
        return jsonify({'error': 'Dữ liệu không hợp lệ. Phải gửi một danh sách tài sản.'}), 400
        
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Delete all existing data first as requested by the user
        cursor.execute('DELETE FROM assets')
        
        # We use INSERT OR REPLACE to perform bulk upserts based on 'id' primary key
        insert_data = []
        for item in data:
            if not item.get('id') or not item.get('name'):
                continue
            insert_data.append((
                item['id'],
                item['name'],
                item.get('spec', ''),
                item.get('qty', 1),
                item.get('price', 0.0),
                item.get('remValue', 0.0),
                item.get('dept', ''),
                item.get('tempDept', ''),
                item.get('type', ''),
                item.get('date', ''),
                item.get('status', 'Đang sử dụng'),
                item.get('replacement', '')
            ))
            
        if insert_data:
            cursor.executemany('''
                INSERT OR REPLACE INTO assets (id, name, spec, qty, price, remValue, dept, tempDept, type, date, status, replacement)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', insert_data)
            conn.commit()
    except Exception as e:
        conn.close()
        return jsonify({'error': str(e)}), 500
        
    conn.close()
    return jsonify({'success': True, 'count': len(insert_data)})

def open_browser():
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == '__main__':
    init_db()
    # Wait 1.5 seconds and open browser
    Timer(1.5, open_browser).start()
    app.run(host='127.0.0.1', port=5000, debug=False)
