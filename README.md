
 Anatrix-AI

 An AI-powered personal assistant built with Python, Streamlit and Groq.

Anatrix-AI is a conversational AI application that provides real-time AI responses, persistent chat history, multiple model selection and document-based question answering.

---

  Features

- **AI Chat:** Interact with an AI assistant powered by Groq.
- **Real-time Streaming:** View AI responses as they are generated.
- **Multiple AI Models:** Select from models available through your Groq API key.
- **Persistent Chat History:** Store conversations using SQLite.
- **Conversation Management:** Create, rename and delete conversations.
- **Document Upload:** Upload PDF and TXT files.
- **Document Q&A:** Ask questions about uploaded documents.
- **Text Retrieval:** Retrieve relevant document sections using keyword matching.

  Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | User interface |
| Groq API | AI response generation |
| SQLite | Conversation storage |
| PyPDF | PDF text extraction |
| python-dotenv | Environment variable management |

 🏗️ Project Structure

```text
Anatrix-AI/
│
├── app.py
├── chatbot.py
├── db.py
├── document_utils.py
├── test_document.py
├── requirements.txt
├── .gitignore
├── README.md
└── .env (not uploaded)
```

 ⚙️ Installation and Setup

 1. Clone the repository

```bash
git clone https://github.com/23a-max/Anatrix-AI.git
cd Anatrix-AI
```
 2. Create a virtual environment

```bash
python -m venv venv
```

 3. Activate the environment

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

 4. Install dependencies

```bash
pip install -r requirements.txt
```

 5. Configure your API key

Create a `.env` file in the project directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Never publish your API key or `.env` file.

 6. Run the application

```bash
streamlit run app.py
```

 🧠 How It Works

1. The user enters a message through the Streamlit interface.
2. The application sends the request to the Python chatbot backend.
3. The backend communicates with the Groq API.
4. The AI response is streamed back to the interface.
5. Conversations are stored in the SQLite database.

For document questions:

1. The user uploads a PDF or TXT file.
2. The application extracts its text.
3. The text is divided into smaller chunks.
4. Relevant chunks are retrieved using keyword matching.
5. The retrieved context is sent to the AI model.
6. The model generates an answer using the supplied context.

 🔐 Security

- API credentials are stored in environment variables.
- `.env` is excluded through `.gitignore`.
- Local database and virtual environment files are excluded from Git.

🚀 Future Enhancements

- Semantic search and advanced RAG.
- Embedding-based document retrieval.
- Vector database integration.
- Conversation export.
- Improved document citations.
- Cloud deployment.

## 👨‍💻 Author

**Ansuman Nayak**

B.Tech Computer Science and Engineering

GitHub: [23a-max](https://github.com/23a-max)

## 📄 License

This project is currently published without a specified open-source license.
