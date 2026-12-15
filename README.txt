KBusinessIdeas AI Blog Manager – Free local AI edition
======================================================

IMPORTANT
- Ollama generates content locally. No OpenAI API key or API credits are used.
- Blogger publishing still requires a Google OAuth sign-in and Blogger API access.
- Keep this computer switched on, awake, connected to the internet, and Ollama running
  for scheduled publishing.
- Review generated articles for accuracy and usefulness. The dashboard has a review
  checkbox before manual publishing. The scheduler publishes automatically.
- AI output may contain mistakes. Do not publish unreviewed sensitive/legal/financial
  claims. Add your own experience and useful internal links before publication.

A. Prepare Ollama
-----------------
Open PowerShell:
    ollama --version
    ollama pull llama3.2:3b
    ollama list

If your 8 GB computer struggles, use:
    ollama pull llama3.2:1b
Then edit .env and set OLLAMA_MODEL=llama3.2:1b

B. Open this folder in VS Code
------------------------------
Open the folder containing dashboard.py.
Open Terminal > New Terminal and run:

    py -m venv .venv
    .venv\Scripts\activate
    py -m pip install --upgrade pip
    pip install -r requirements.txt

Copy .env.example to a new file named .env.
Do not upload .env, credentials.json, or token.json publicly.

C. Configure Blogger API / OAuth
--------------------------------
1. Visit https://console.cloud.google.com/
2. Create or select a Google Cloud project.
3. Enable "Blogger API v3" in APIs & Services > Library.
4. Configure Google Auth Platform / OAuth consent screen.
   - Choose External if this is a personal Gmail account and that is the available choice.
   - Add your own Google account as a Test user if the app is in Testing.
   - Use the app name KBusinessIdeas AI Blog Manager.
5. APIs & Services > Credentials > Create Credentials > OAuth client ID.
6. Choose Desktop app.
7. Download the JSON file.
8. Rename it credentials.json and place it in the same folder as dashboard.py.
9. Make sure the Google account you authorize has permission to edit the target Blogger blog.

The first Blogger connection opens a browser for Google sign-in and consent.
A token.json file is then created locally. Do not share it.

D. Start dashboard
------------------
Make sure Ollama is running. In VS Code terminal:
    .venv\Scripts\activate
    streamlit run dashboard.py

Open the local URL shown in the terminal (normally http://localhost:8501).
Use "Test Blogger connection" first.
Generate an article, review it, and save as draft before trying public publishing.

E. Start automatic scheduler
----------------------------
Set your Windows time zone to India Standard Time.
Edit .env POST_TIMES if needed. Default is 09:00 and 18:00.
Open a SECOND VS Code terminal:
    .venv\Scripts\activate
    python scheduler.py

Leave this terminal open. The scheduler will publish two topics daily from topics.txt.
It runs only while the computer is on and awake.
To stop it, press Ctrl+C.

F. Troubleshooting
------------------
Ollama connection error:
    ollama list
    ollama run llama3.2:3b
Check http://localhost:11434 in a browser; Ollama normally serves its local API there.

Google credentials error:
- Ensure credentials.json is in the project folder.
- Ensure OAuth client type is Desktop app.
- Ensure Blogger API v3 is enabled.
- Ensure your Google account is a test user if OAuth app is in Testing.

Blog not found:
- Check BLOG_URL in .env exactly matches your Blogger address.
- Sign in with the Google account that owns or can edit the blog.

Do not put passwords, OAuth secrets, token.json, or credentials.json in chat.
