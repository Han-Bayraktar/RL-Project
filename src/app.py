from flask import Flask, render_template, Response, jsonify
import queue
import threading
import json
import time
from src.db_manager import DBManager
# We will import the modified train function later
# from src.train import train_generator 

app = Flask(__name__)
log_queue = queue.Queue()
sim_running = False

def log_wrapper(msg_type, data):
    """Formats message for SSE"""
    return f"data: {json.dumps({'type': msg_type, 'payload': data})}\n\n"

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/data/<table>')
def get_table_data(table):
    db = DBManager()
    conn = db.get_connection()
    if not conn:
        return jsonify({'error': 'DB Connection Failed'})
    
    cursor = conn.cursor()
    try:
        # Limit rows for performance
        if table == 'Users':
            cursor.execute("SELECT TOP 100 * FROM Users")
        elif table == 'Reklamlar':
            cursor.execute("SELECT * FROM Reklamlar")
        elif table == 'UserHistory':
            cursor.execute("SELECT TOP 100 * FROM UserHistory ORDER BY id DESC")
        else:
            return jsonify({'error': 'Invalid Table'})
            
        columns = [column[0] for column in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        return jsonify({'columns': columns, 'rows': rows})
    except Exception as e:
        return jsonify({'error': str(e)})
    finally:
        conn.close()

def run_simulation_thread():
    global sim_running
    sim_running = True
    
    # Import here to avoid circular dependency issues if any
    from src.train import train_generator
    
    try:
        # Run the generator
        for log_data in train_generator(n_episodes=20000):
            if not sim_running: break
            log_queue.put(log_data)
    except Exception as e:
        log_queue.put({'type': 'log', 'payload': f"Error: {str(e)}"})
    finally:
        log_queue.put({'type': 'status', 'payload': 'stopped'})
        sim_running = False

@app.route('/run_simulation')
def run_simulation():
    global sim_running
    if sim_running:
        return jsonify({'status': 'already_running'})
    
    # Start thread
    thread = threading.Thread(target=run_simulation_thread)
    thread.daemon = True
    thread.start()
    return jsonify({'status': 'started'})

@app.route('/stop_simulation')
def stop_simulation():
    global sim_running
    sim_running = False
    return jsonify({'status': 'stopping'})

@app.route('/stream')
def stream():
    def event_stream():
        while True:
            try:
                # Wait for new log
                message = log_queue.get(timeout=1)
                yield f"data: {json.dumps(message)}\n\n"
            except queue.Empty:
                # Send heartbeat to keep connection alive
                yield f": heartbeat\n\n"
    return Response(event_stream(), mimetype="text/event-stream")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
