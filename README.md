# Smart Interview

A Flask-based interview preparation application with coding practice, company questions, courses, mock interviews, resume tools, notes, favorites, and user profiles.

## Project Structure

```text
smart_interview/
|-- app.py
|-- requirements.txt
|-- templates/
|-- static/
|   |-- css/
|   |-- js/
|   `-- uploads/
`-- instance/
```

## Run Locally on Windows

1. Open PowerShell in the project folder.

2. Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
pip install -r requirements.txt
```

4. Start the Flask application:

```powershell
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Deploy to Vercel

### Using the Vercel dashboard

1. Push this project to GitHub.
2. Open https://vercel.com and select **Add New Project**.
3. Import the GitHub repository.
4. Set **Framework Preset** to **Other**.
5. Set **Root Directory** to `.` when `app.py` and `requirements.txt` are in the repository root. If this project is inside a parent repository folder, select `smart_interview`.
6. Leave **Build Command** and **Output Directory** empty.
7. Deploy the project.

Vercel detects `app.py` as the Python entry point and installs packages from `requirements.txt`.

### Using the Vercel CLI

```powershell
npm install -g vercel
vercel login
vercel
```

Follow the prompts and choose the folder containing `app.py` as the project root.

## Important Production Notes

- Vercel functions are serverless and do not provide permanent local file storage.
- The SQLite database file is suitable for local development only. Use a hosted PostgreSQL or MySQL database for production.
- Store uploaded resumes and profile images in cloud storage such as Cloudinary, Amazon S3, or Vercel Blob.
- Move `app.secret_key` to an environment variable before production deployment.
- Never commit passwords, API keys, or other secrets to GitHub.

## Dependencies

The required Python packages are listed in `requirements.txt`:

- Flask
- Flask-CORS
- Flask-SQLAlchemy
- requests
- gunicorn
