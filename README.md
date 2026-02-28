# 🚀 AI Career Agent

![AI Career Agent Dashboard: Targeting AI Engineer roles in Pakistan](./assets/dashboard_ui.png)
> **AI Career Agent Dashboard: Targeting AI Engineer roles in Pakistan.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Gemini AI](https://img.shields.io/badge/AI-Gemini%201.5%20Pro-8E24AA.svg)](https://deepmind.google/technologies/gemini/)

---

## ✨ Features

- **🎯 Intelligent Targeting**: Role and Location-based job discovery with smart fallbacks for specific regions (e.g., Pakistan tech sector).
- **� Full-Agent Automation**: One-click outreach cycles (Scrape → Find → Draft) that handle the entire workflow autonomously.
- **�️ Execution Console**: Real-time tracking of jobs, contacts, and email generation status directly in the dashboard.
- **✉️ Personalized Pitching**: AI-generated emails (Gemini 1.5/Pro) based on a user-defined professional profile for high-impact outreach.

## 🛠️ Tech Stack

- **Backend**: **FastAPI**, Uvicorn
- **Database**: **SQLite** (local storage for jobs/contacts)
- **Frontend**: HTML/CSS (**Tailwind CSS** styling principles)
- **AI/LLM**: **Google Gemini API** (1.5 Pro/Flash) & **OpenAI** integration ready
- **Data Sources**: JSearch, Remotive, Apollo
- **Email**: Gmail SMTP (smtplib)

## 🚀 Quick Start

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
   python -m uvicorn backend.server:app --reload
   ```

6. **Access Dashboard**
   Open your browser and navigate to: `http://localhost:8000`

## 📸 Screenshots

![Execution Console](./assets/dashboard_ui.png)
> Real-time tracking of jobs, contacts, and email generation status directly in the dashboard.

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
