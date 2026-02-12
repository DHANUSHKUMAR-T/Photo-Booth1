import os
import uuid
import shutil
from flask import Flask, render_template, request, jsonify, session
from flask_mail import Mail, Message
from PIL import Image
import io
import base64

app = Flask(__name__)
app.secret_key = "secret_booth_key"

# --- Configuration ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'websiteforfun1@gmail.com' 
app.config['MAIL_PASSWORD'] = 'hqggvrefbkgfcboj' # Use Google App Password
mail = Mail(app)

UPLOAD_FOLDER = 'uploads/sessions'
FRAME_PATH = 'static/assets/frames/frame1.png'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/booth')
def booth():
    emails = request.args.getlist('emails')
    if not emails:
        return "No emails provided", 400
    session['emails'] = emails
    session['session_id'] = f"session_{uuid.uuid4().hex}"
    return render_template('booth.html')

@app.route('/upload', methods=['POST'])
def upload():
    data = request.json
    image_data = data['image'].split(",")[1]
    photo_num = data['photo_num']
    session_id = session.get('session_id')
    
    # Create directory
    session_path = os.path.join(UPLOAD_FOLDER, session_id)
    os.makedirs(session_path, exist_ok=True)

    # Process Image with Pillow
    img = Image.open(io.BytesIO(base64.b64decode(image_data))).convert("RGBA")
    frame = Image.open(FRAME_PATH).convert("RGBA")
    
    # Resize frame to match photo if necessary
    frame = frame.resize(img.size, Image.LANCZOS)
    
    # Overlay frame
    combined = Image.alpha_composite(img, frame)
    
    # Save
    file_path = os.path.join(session_path, f"photo_{photo_num}.png")
    combined.save(file_path, "PNG")
    
    return jsonify({"status": "success"})

@app.route('/send-email', methods=['POST'])
def send_email():
    session_id = session.get('session_id')
    emails = session.get('emails')

    if not session_id or not emails:
        return jsonify({"status": "error", "message": "Session or emails missing"}), 400

    session_path = os.path.join(UPLOAD_FOLDER, session_id)

    try:
        msg = Message(
            subject="Your NEURONEX ‘26 Photo Booth Memories 📸",
            sender=("Photo Booth 📸", app.config['MAIL_USERNAME']),
            recipients=emails
        )

        msg.body = """Hello! 👋

Thank you for using the NEURONEX ‘26 Photo Booth 📸✨
Your captured memories are attached with this email 🎉

🌟 NEURONEX ‘26 – National Level Technical Symposium
🚀 Where Intelligence Meets Innovation
📍 Velammal Institute of Technology

Regards,
Team NEURONEX ‘26
"""

        for i in range(1, 4):
            file_path = os.path.join(session_path, f"photo_{i}.png")

            if os.path.exists(file_path):
                with open(file_path, "rb") as fp:
                    msg.attach(f"photo_{i}.png", "image/png", fp.read())
            else:
                return jsonify({"status": "error", "message": f"Missing photo_{i}.png"}), 400

        mail.send(msg)

        shutil.rmtree(session_path)

        return jsonify({"status": "sent"})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500



@app.route('/success')
def success():
    return render_template('success.html')

if __name__ == '__main__':
    app.run(debug=True)