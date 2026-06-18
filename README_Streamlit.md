Streamlit app for Order Analysis

Files:
- `app.py` — main Streamlit app
- `requirements.txt` — Python dependencies

Run locally

1. Create a virtual environment (recommended):

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

2. Run the app:

```bash
streamlit run app.py
```

Deploy to Streamlit Cloud (easy, free for public repos)

1. Create a GitHub repository and push this folder (include `app.py` and `requirements.txt`).
2. Sign in to https://streamlit.io/cloud and connect your GitHub account.
3. Click "New app", choose the repo and branch, and set `app.py` as the main file.
4. Deploy — Streamlit will build the app and give you a shareable URL.

Notes on sharing

- For internal teams, you can also upload `df_summary.csv` export and share via OneDrive/WhatsApp/Email.
- For interactive review, Streamlit Cloud or a Binder/Voila link are best.
