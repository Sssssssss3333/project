import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import openai
from openai import OpenAI
from dotenv import load_dotenv
import PyPDF2
import sqlite3

# Local summarization imports
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Configure upload folder
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload size
app.secret_key = os.getenv('SECRET_KEY', os.urandom(24))

# Initialize OpenAI Client (using Gemini's OpenAI-compatible endpoint)
client = OpenAI(
    api_key=os.getenv('GEMINI_API_KEY', os.getenv('OPENAI_API_KEY')),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# Database initialization
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT)''')
    conn.commit()
    conn.close()

init_db()

def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

def generate_local_summary(text, length_mode):
    """Fallback local summarization using sumy."""
    parser = PlaintextParser.from_string(text, Tokenizer("english"))
    summarizer = LsaSummarizer()
    
    # Determine sentence count based on length
    if length_mode == 'short':
        sentences_count = 3
    elif length_mode == 'detailed':
        sentences_count = 8
    else:
        sentences_count = 5
        
    summary_sentences = summarizer(parser.document, sentences_count)
    
    if length_mode == 'detailed':
        summary_text = "\n".join([f"- {str(sentence)}" for sentence in summary_sentences])
    else:
        summary_text = " ".join([str(sentence) for sentence in summary_sentences])
        
    return summary_text or "Could not generate summary."

def extract_text_from_pdf(pdf_path):
    """Extract text from a given PDF file."""
    text = ""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

@app.route('/')
def home():
    """Render the main home page."""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', username=session.get('username'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Handle user registration."""
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password')
        
        if not username or not password:
            flash('Please provide both username and password.', 'error')
            return redirect(url_for('signup'))
            
        hashed_password = generate_password_hash(password)
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
            conn.commit()
        except sqlite3.IntegrityError:
            flash('Username already exists. Please choose a different one.', 'error')
            conn.close()
            return redirect(url_for('signup'))
            
        conn.close()
        flash('Account created successfully! Please log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if request.method == 'POST':
        username = request.form.get('username').strip()
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password.', 'error')
            return redirect(url_for('login'))
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Handle user logout."""
    session.clear()
    return redirect(url_for('login'))

# Lazy loaded HuggingFace Summarizer
hf_summarizer = None

def generate_hf_summary(text, length_mode):
    """Fallback local summarization using a pre-trained AI model."""
    global hf_summarizer
    try:
        from transformers import pipeline
        if hf_summarizer is None:
            print("Loading pre-trained Hugging Face AI model (distilbart)... This may take a moment on the first run.")
            hf_summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
            
        # Truncate text to avoid exceeding the model's maximum input length (1024 tokens ~ 4000 chars)
        safe_text = text[:3500] 
        
        if length_mode == 'short':
            result = hf_summarizer(safe_text, max_length=50, min_length=15, do_sample=False)
        elif length_mode == 'detailed':
            result = hf_summarizer(safe_text, max_length=250, min_length=80, do_sample=False)
        else:
            result = hf_summarizer(safe_text, max_length=130, min_length=40, do_sample=False)
            
        return result[0]['summary_text']
    except ImportError:
        print("Transformers not installed. Falling back to traditional LSA.")
        return generate_local_summary(text, length_mode)
    except Exception as e:
        print(f"HF Model Error: {e}")
        return generate_local_summary(text, length_mode)

@app.route('/summarize', methods=['POST'])
def summarize():
    """Handle text and PDF summarization requests."""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized. Please log in first.'}), 401
    try:
        text = request.form.get('text', '').strip()
        length = request.form.get('length', 'medium')
        file = request.files.get('file')

        # If a file is uploaded, extract its text
        if file and file.filename != '':
            if not file.filename.lower().endswith('.pdf'):
                return jsonify({'error': 'Only PDF files are supported.'}), 400
                
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            extracted_text = extract_text_from_pdf(filepath)
            os.remove(filepath) # Clean up after extraction
            
            if not extracted_text.strip():
                return jsonify({'error': 'Could not extract text from the PDF. It might be empty or scanned.'}), 400
            
            # Combine the extracted text with any manually inputted text
            text += "\n" + extracted_text

        if not text:
            return jsonify({'error': 'Please provide text or upload a PDF document.'}), 400

        # Define prompt based on length
        if length == 'short':
            prompt = "Provide a concise summary in 2-3 sentences."
        elif length == 'detailed':
            prompt = "Provide a detailed summary including key points, main arguments, and important details. Use bullet points where appropriate."
        else:
            prompt = "Provide a comprehensive medium-length summary (about a paragraph or two)."

        try:
            # Call OpenAI API using the new v1.x client interface (now routed to Gemini)
            response = client.chat.completions.create(
                model="gemini-2.5-flash",
                messages=[
                    {"role": "system", "content": "You are a helpful and expert AI assistant that summarizes text accurately. Format your detailed response with clear bullet points if required."},
                    {"role": "user", "content": f"{prompt}\n\nHere is the text:\n{text}"}
                ]
            )
            summary = response.choices[0].message.content
            
        except openai.OpenAIError as e:
            # Fallback to local AI summarizer if there's an API error
            print(f"OpenAI/Gemini API Error ({e}). Falling back to local pre-trained AI model.")
            summary = generate_hf_summary(text, length)
            summary = "**[Notice: Using Local Pre-trained AI Model (DistilBART) because Cloud API failed]**\n\n" + summary

        return jsonify({
            'summary': summary,
            'extracted_text': text[:500] + '...' if len(text) > 500 else text # Provide preview of the text processed
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"Error during summarization: {e}")
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

# ==========================================
# Developer API Endpoint
# ==========================================
@app.route('/api/v1/summarize', methods=['POST'])
def api_summarize():
    """
    Public REST API endpoint for developers to integrate summarization.
    Accepts JSON: {"text": "...", "length": "short|medium|detailed"}
    """
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({'error': 'Please provide JSON with a "text" field.'}), 400
            
        text = data.get('text', '').strip()
        length = data.get('length', 'medium')
        
        if not text:
            return jsonify({'error': 'Text field cannot be empty.'}), 400

        # Define prompt based on length
        if length == 'short':
            prompt = "Provide a concise summary in 2-3 sentences."
        elif length == 'detailed':
            prompt = "Provide a detailed summary including key points, main arguments, and important details. Use bullet points where appropriate."
        else:
            prompt = "Provide a comprehensive medium-length summary (about a paragraph or two)."

        try:
            response = client.chat.completions.create(
                model="gemini-2.5-flash",
                messages=[
                    {"role": "system", "content": "You are a helpful and expert AI assistant that summarizes text accurately. Format your detailed response with clear bullet points if required."},
                    {"role": "user", "content": f"{prompt}\n\nHere is the text:\n{text}"}
                ]
            )
            summary = response.choices[0].message.content
        except openai.OpenAIError:
            # Fallback for API
            summary = generate_hf_summary(text, length)

        return jsonify({
            'success': True,
            'summary': summary,
            'length_mode': length
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Run the application
    # In production (Railway), set FLASK_ENV=production and PORT will be set by Railway
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug, use_reloader=False)
