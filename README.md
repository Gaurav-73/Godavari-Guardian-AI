# 🌊 Godavari Guardian AI
### Smart River Pollution Monitoring and Awareness Assistant

**Godavari Guardian AI** is a simple web application built for a B.Tech IT final submission. It helps people identify **visible** pollution in rivers, report pollution incidents, and learn about river conservation. The project focuses on the **Godavari River in Nashik, Maharashtra** and supports **SDG 6 – Clean Water and Sanitation**.

---

## 📌 Problem Statement
The Godavari River in Nashik faces pollution from plastic, garbage, and waste dumping. Many citizens notice pollution but do not have a simple way to report it or learn how to help. There is a need for an easy, awareness-focused tool that encourages community participation in keeping the river clean.

## 🎯 Objectives
- Spread awareness about river pollution and conservation.
- Help users identify **visible** pollution in river photos using AI.
- Provide a simple way to generate and save pollution reports.
- Answer common questions about river protection using an AI chatbot.
- Support **SDG 6: Clean Water and Sanitation**.

## ✨ Features
1. **Home Page** – Project overview, SDG 6 information, and a clean dashboard.
2. **AI Pollution Image Analyzer** – Upload a JPG/PNG image and get an AI-based analysis of *visible* pollution (plastic, garbage, waste).  
   > **Note:** This tool does **not** test chemical water quality. It only performs a visual check.
3. **Pollution Report Generator** – Enter location and description; Gemini AI generates a simple report and saves it in SQLite.
4. **AI Awareness Chatbot** – Ask questions about river pollution and conservation.
5. **Report History** – View previously submitted reports (location, description, date, and full report).
6. **Demo Mode** – If no API key is configured, the app runs safely in demo mode with clearly labeled sample responses (no fake AI claims).

## 🛠️ Technology Stack
- **Python** – Programming language
- **Streamlit** – Web app framework
- **Google Gemini API** – AI text and image analysis
- **SQLite** – Local database for storing reports
- **Pillow** – Image handling

## 📁 Project Structure
```
Godavari-Guardian-AI/
│
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation (this file)
├── .gitignore              # Files/folders to exclude from GitHub
├── .streamlit/
│   └── secrets.toml        # API key (DO NOT upload to GitHub)
└── pollution_reports.db    # SQLite database (created automatically when you save a report)
```

## ⚙️ Installation Instructions (Step by Step)

### 1. Prerequisites
- Python 3.9 or higher installed on your computer.
- VS Code (recommended).
- A Google Gemini API key (free to create).

### 2. Open the project in VS Code
1. Open VS Code.
2. Click **File > Open Folder** and select the `Godavari-Guardian-AI` folder.

### 3. (Optional but recommended) Create a virtual environment
Open the VS Code terminal (**Terminal > New Terminal**) and run:

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

### 4. Install the required packages
```bash
pip install -r requirements.txt
```

## 🔑 How to Configure the Gemini API Key (Secure Way)

You need a Gemini API key to use the real AI features. **Never put your API key directly in `app.py`.**

### Option A: Using Streamlit secrets (recommended)
1. Create a folder named `.streamlit` in the project folder (if it doesn't exist).
2. Inside it, create a file named `secrets.toml`.
3. Add this line (replace with your real key):

```toml
GEMINI_API_KEY = "YOUR_REAL_API_KEY_HERE"
```

The project already includes a `.gitignore` that prevents `secrets.toml` from being uploaded to GitHub.

### Option B: Using an environment variable
**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="YOUR_REAL_API_KEY_HERE"
```

**Windows (Command Prompt):**
```cmd
set GEMINI_API_KEY=YOUR_REAL_API_KEY_HERE
```

### Getting a Gemini API key
1. Go to [Google AI Studio](https://aistudio.google.com/).
2. Sign in with your Google account.
3. Create an API key and copy it.
4. Paste it into `secrets.toml` as shown above.

> **Security note:** Never share your API key publicly or commit it to GitHub.

## ▶️ How to Run the Project (VS Code Terminal)

1. Open the project folder in VS Code.
2. Open the terminal: **Terminal > New Terminal**.
3. (If you created a virtual environment, activate it first.)
4. Run this command:

```bash
streamlit run app.py
```

5. Your browser will open automatically at `http://localhost:8501`.
6. Use the sidebar to navigate between pages.

To stop the app, press `Ctrl + C` in the terminal.

## 🧪 Demo Mode
If no API key is configured, the app runs in **Demo Mode**:
- It shows clearly labeled sample responses.
- It **does not** perform real AI analysis.
- You can still test the UI, save reports, and view report history.

This makes the project safe to run and demonstrate even without an API key.

## 🌱 Future Scope
- Add a map view to show pollution report locations.
- Add user authentication for verified reports.
- Integrate with local authority reporting systems.
- Support multiple languages (Marathi/Hindi).
- Add image storage and before/after cleanup comparisons.
- Use real-time water quality sensor data (for chemical measurements) in a future version.

## 👩‍🎓 Project Details
- **Project Name:** Godavari Guardian AI
- **Domain:** Environmental Awareness / AI for Social Good
- **SDG:** SDG 6 – Clean Water and Sanitation
- **Focus Area:** Godavari River, Nashik, Maharashtra
- **Developed by:** B.Tech IT Student (Final Submission)

## 📜 License
This project is created for educational purposes.
