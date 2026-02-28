# 🚀 AI Career Agent

![AI Career Agent Dashboard](https://github.com/syedmusadiqhussain/AI-Career-Agent/assets/placeholder-image.png)

> **An autonomous AI agent that automates job discovery, recruiter outreach, and personalized internship applications using Gemini, JSearch, and Gmail.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Gemini AI](https://img.shields.io/badge/AI-Gemini%201.5%20Pro-8E24AA.svg)](https://deepmind.google/technologies/gemini/)

---

## ✨ Key Features

- **🔍 Automated Discovery**: Scrapes job listings via JSearch and Remotive APIs, with smart fallbacks for specific regions (e.g., Pakistan tech sector).
- **🧠 Intelligent Outreach**: Uses **Google Gemini 1.5/Pro** to generate highly personalized, context-aware cold emails tailored to each company's industry.
- **🛡️ Self-Healing Architecture**: Automatically handles API rate limits (429), access restrictions (403), and model quotas by switching strategies in real-time.
- **🎯 Smart Contact Finding**: Integrates with Apollo API and uses pattern-based discovery to find hiring manager emails (prioritizing `careers@`, `recruiting@`).
- **📧 Direct Gmail Integration**: Sends emails directly from your personal Gmail account via secure SMTP (TLS), ensuring high deliverability.
- **💼 Professional Branding**: Automatically appends a polished signature with LinkedIn, GitHub, and Resume links.

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI, Uvicorn
- **AI/LLM**: Google Gemini API (with auto-rotation)
- **Data Sources**: JSearch, Remotive, Apollo
- **Email**: Gmail SMTP (smtplib)
- **Frontend**: HTML/CSS/JS (Dashboard UI)

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- A Google Cloud Project with Gemini API enabled
- A RapidAPI key for JSearch (optional but recommended)
- A Gmail account with App Password enabled

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/syedmusadiqhussain/AI-Career-Agent.git
   cd AI-Career-Agent
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Configure Environment**
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_gemini_key
   JSEARCH_API_KEY=your_rapidapi_key
   GMAIL_USER=your_email@gmail.com
   GMAIL_APP_PASSWORD=your_app_password
   LINKEDIN_URL=https://linkedin.com/in/yourprofile
   GITHUB_URL=https://github.com/yourusername
   ```

5. **Run the Agent**
   ```bash
   python -m uvicorn backend.server:app --reload --port 8000
   ```

6. **Access Dashboard**
   Open your browser and navigate to: `http://localhost:8000`

## 📸 Screenshots

| Dashboard View | Execution Console |
|:---:|:---:|
| <img src="https://via.placeholder.com/600x400?text=Dashboard+UI" alt="Dashboard" width="100%"> | <img src="https://via.placeholder.com/600x400?text=Live+Logs" alt="Console" width="100%"> |

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/syedmusadiqhussain">Syed Musadiq Hussain</a>
</p>
