from flask import Flask, render_template, request, redirect, url_for, flash
import os
import requests
import pickle
import base64
import subprocess
import logging
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key_123'
app.config['UPLOAD_FOLDER'] = '/var/www/flaskapp/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

logging.basicConfig(level=logging.INFO)

def log_visit(request, page):
    visitor_ip = request.remote_addr
    user_agent = request.headers.get('User-Agent', 'Unknown')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    log_entry = f"[{timestamp}] [INFO] Visit: {page} from {visitor_ip}"
    
    with open('/var/www/flaskapp/visits.log', 'a') as f:
        f.write(log_entry + "\n")
    
    logging.info(log_entry)

@app.route('/')
def index():
    log_visit(request, '/')
    return render_template('index.html')

@app.route('/about')
def about():
    log_visit(request, '/about')
    return render_template('about.html')

@app.route('/contact')
def contact():
    log_visit(request, '/contact')
    return render_template('contact.html')

@app.route('/dealers', methods=['GET', 'POST'])
def dealers():
    log_visit(request, '/dealers')
    
    if request.method == 'POST':
        if 'price_list' not in request.files:
            flash('No file selected')
            return redirect(request.url)
        
        file = request.files['price_list']
        if file.filename == '':
            flash('No file selected')
            return redirect(request.url)
        
        if file:
            filename = file.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            flash(f'File {filename} uploaded successfully')
            logging.info(f"File uploaded: {filename} by {request.remote_addr}")
    
    files = []
    try:
        files = os.listdir(app.config['UPLOAD_FOLDER'])
    except:
        pass
        
    return render_template('dealers.html', files=files)

@app.route('/status')
def status():
    log_visit(request, '/status')
    url = request.args.get('url', '')
    result = ""
    
    if url:
        try:
            response = requests.get(url, timeout=5, verify=False)
            result = f"Status: {response.status_code}\n\n{response.text}"
        except Exception as e:
            result = f"Error: {str(e)}"
    
    return render_template('status.html', result=result, checked_url=url)

@app.route('/admin_tools', methods=['GET', 'POST'])
def admin_tools():
    log_visit(request, '/admin_tools')
    
    password = request.form.get('password', '')
    if password != 'admin123':
        return render_template('admin_login.html')
    
    result = ""
    backup_data = request.form.get('backup_data', '')
    
    if backup_data:
        try:
            data = base64.b64decode(backup_data)
            obj = pickle.loads(data)
            result = str(obj)
        except Exception as e:
            result = f"Error: {str(e)}"
    
    return render_template('admin_tools.html', result=result)

@app.route('/read')
def read_file():
    log_visit(request, '/read')
    filename = request.args.get('file', '')
    
    if filename:
        try:
            with open(filename, 'r') as f:
                content = f.read()
                return f'''
                <html>
                <head><title>File Reader</title></head>
                <body>
                    <h2>File Content: {filename}</h2>
                    <div style="background: #f5f5f5; padding: 10px; border: 1px solid #ddd;">
                        <pre>{content}</pre>
                    </div>
                    <br>
                    <a href="/read">← Back to file reader</a>
                </body>
                </html>
                '''
        except Exception as e:
            return f'''
            <html>
            <body>
                <h2>Error reading file</h2>
                <p>File: {filename}</p>
                <p>Error: {str(e)}</p>
                <a href="/read">← Back</a>
            </body>
            </html>
            '''
    
    return '''
    <html>
    <head>
        <title>File Reader - Debug Tool</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            input[type="text"] { width: 400px; padding: 5px; }
            input[type="submit"] { padding: 5px 15px; }
            .examples { margin: 20px 0; }
            .example-link { display: block; margin: 5px 0; }
        </style>
    </head>
    <body>
        <h1>File Reader (Internal Debug Tool)</h1>
        <form>
            <input type="text" name="file" placeholder="/path/to/file" value="/etc/passwd">
            <input type="submit" value="Read File">
        </form>
        
        <div class="examples">
            <h3>Quick Examples:</h3>
            <a class="example-link" href="/read?file=/etc/passwd">/etc/passwd - System users</a>
            <a class="example-link" href="/read?file=/etc/hosts">/etc/hosts - Network hosts</a>
            <a class="example-link" href="/read?file=/etc/shadow">/etc/shadow - User passwords (hashes)</a>
            <a class="example-link" href="/read?file=/proc/self/environ">/proc/self/environ - Environment variables</a>
            <a class="example-link" href="/read?file=/var/www/flaskapp/app.py">/var/www/flaskapp/app.py - Application code</a>
            <a class="example-link" href="/read?file=/home/webadmin/.bash_history">/home/webadmin/.bash_history - Command history</a>
        </div>
    </body>
    </html>
    '''

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(host='0.0.0.0', port=5000, debug=False)
