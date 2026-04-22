import os
from flask import Flask, request, render_template_string, redirect, url_for, send_from_directory
import uuid

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'html', 'htm', 'css', 'js', 'png', 'jpg', 'jpeg', 'gif', 'txt', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB limit

# Ensure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# HTML template for upload page
UPLOAD_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>文件上传 - Web Server</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h1 { color: #333; }
        form { margin-top: 20px; }
        input[type=file] { margin: 10px 0; }
        input[type=submit] { background-color: #4CAF50; color: white; padding: 10px 20px; border: none; cursor: pointer; }
        input[type=submit]:hover { background-color: #45a049; }
        .message { margin-top: 20px; padding: 10px; border-radius: 5px; }
        .success { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        a { color: #007bff; text-decoration: none; }
        a:hover { text-decoration: underline; }
    </style>
</head>
<body>
    <h1>上传网页文件</h1>
    <p>上传后，系统会生成访问链接，你可以分享给客户。</p>
    <form method="post" enctype="multipart/form-data">
        <input type="file" name="file" required>
        <br>
        <input type="submit" value="上传">
    </form>
    {% if message %}
    <div class="message {{ message_type }}">{{ message|safe }}</div>
    {% endif %}
    <hr>
    <h2>已上传文件列表</h2>
    <ul>
        {% for file in files %}
        <li><a href="{{ url_for('uploaded_file', filename=file) }}" target="_blank">{{ file }}</a></li>
        {% endfor %}
    </ul>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    message = None
    message_type = None
    if request.method == 'POST':
        if 'file' not in request.files:
            message = '没有选择文件'
            message_type = 'error'
        else:
            file = request.files['file']
            if file.filename == '':
                message = '没有选择文件'
                message_type = 'error'
            elif not allowed_file(file.filename):
                message = '文件类型不允许。允许的类型: ' + ', '.join(ALLOWED_EXTENSIONS)
                message_type = 'error'
            else:
                # Generate a unique filename to avoid collisions
                original_name = file.filename
                base, ext = os.path.splitext(original_name)
                unique_name = f"{base}_{uuid.uuid4().hex[:8]}{ext}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_name))
                file_url = request.host_url.rstrip('/') + url_for('uploaded_file', filename=unique_name)
                message = f'文件上传成功！访问链接: <a href="{file_url}" target="_blank">{file_url}</a>'
                message_type = 'success'

    # List uploaded files
    files = os.listdir(app.config['UPLOAD_FOLDER']) if os.path.exists(app.config['UPLOAD_FOLDER']) else []
    return render_template_string(UPLOAD_PAGE, message=message, message_type=message_type, files=files)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    # Get host and port from environment or use defaults
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 80))
    app.run(host=host, port=port, debug=True)