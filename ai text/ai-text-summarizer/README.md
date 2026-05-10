# AI-Based Text Summarization Platform

A complete full-stack web application that allows users to generate AI-powered summaries of long texts or PDF documents using OpenAI's API.

## Features

- **Text Input**: Large textarea for pasting articles, notes, or reports.
- **PDF Upload**: Extract text directly from uploaded PDF documents.
- **AI Summarization**: Generate Short, Medium, or Detailed summaries using OpenAI `gpt-4o-mini`.
- **Responsive Design**: Professional blue/purple gradient theme with rounded cards and dark mode toggle.
- **Output Display**: Clean UI to view generated summaries and a preview of extracted text.

## Technologies Used

- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Backend**: Python Flask
- **AI**: OpenAI API
- **PDF Processing**: PyPDF2

## Setup Instructions

1. **Clone or Download the Repository**

2. **Navigate to the Project Directory**:
   ```bash
   cd ai-text-summarizer
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set Up Environment Variables**:
   Update the `.env` file with your actual OpenAI API Key:
   ```
   OPENAI_API_KEY=your_actual_api_key_here
   ```

5. **Run the Application**:
   ```bash
   python app.py
   ```

6. **Access the Application**:
   Open your web browser and go to `http://127.0.0.1:5000/`.

## Folder Structure

```
ai-text-summarizer/
│
├── static/
│   ├── style.css
│   └── script.js
│
├── templates/
│   └── index.html
│
├── uploads/              # Temporarily stores uploaded PDFs
│
├── app.py                # Main Flask backend application
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables
└── README.md             # Project documentation
```
