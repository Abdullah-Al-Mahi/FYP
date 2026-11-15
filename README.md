# SARMS — Smart Article Reviewer Matching System

**Final Year Project | Computer Science | Universiti Utara Malaysia (UUM)**

SARMS is a Flask-based academic web application that helps administrators identify suitable reviewers for research articles. It ranks eligible reviewers using a hybrid content-similarity method and provides an interface for article management, reviewer profile and expertise maintenance, assignment confirmation, and audit review.

> **Project status:** Academic prototype under active development. Not a production review platform. This repository documents the application and its experimental evaluation; matching scores should not be interpreted as probabilities or guaranteed reviewer suitability.

## What problem does it address?

Matching research submissions with relevant reviewers can require manual comparison of article subjects with reviewers' expertise. SARMS explores how text similarity can support that work, with an administrator retaining responsibility for confirming and overriding suggested assignments.

## Implemented features

- Reviewer registration and login, profile management, and research expertise entry.
- Article submission and administrator article management.
- Ranked reviewer recommendations based on article content and reviewer profiles.
- Administrator review and confirmation/override of recommendations.
- Configurable matching threshold.
- Assignment overview and audit log.
- Exportable assignment reports in CSV, PDF, and Word formats.
- Responsive dashboard interface with collapsible desktop navigation, scroll effects, and a calm solid-color theme.

## Matching approach

The prototype uses a **hybrid TF-IDF-based relevance score** combining article keyword-to-expertise similarity, article title-to-profile similarity, abstract-to-profile similarity, character n-gram similarity, and keyword coverage. The individual factors are weighted to rank reviewers. See [`backend/matching.py`](backend/matching.py) for the implementation.

The displayed percentage represents a **relative relevance score**, not a calibrated probability of reviewer quality. Administrator oversight remains essential.

## Technology stack

- **Backend:** Python, Flask, SQLite, Werkzeug
- **Matching:** scikit-learn TF-IDF, cosine similarity, NumPy
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **Reports:** python-docx, ReportLab, CSV

## Local installation (Windows / VS Code)

1. Install Python and clone/download this repository.
2. Open a terminal in the project root.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```
5. Optionally set a session secret for the current PowerShell session:

   ```powershell
   $env:SARMS_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
   ```
6. Run the application:

   ```powershell
   python app.py
   ```
7. Open **http://127.0.0.1:5000**.

The application initializes its local SQLite schema on startup. The database itself is **not included** in the public source repository.

### Optional sample data

`seed_data.py` contains demonstration reviewer profiles and articles. Only use it for a fresh **local, disposable test database**, never on a database containing your actual work. Its sample reviewer credentials are documented in that script and must not be used for deployment. A fresh project may need an administrator account to be provisioned separately for admin features.

## Evaluation status

The repository contains [`evaluation_report.txt`](evaluation_report.txt), a saved experiment on a 52-article test set. In the report, the best tested average **Precision@3 is 0.4551**, while the research target is **0.70**. **The target has not been achieved** in that saved experiment. Results are dataset- and threshold-dependent; future changes should be evaluated and reported separately.

## Screenshots

### Admin Dashboard
![SARMS Admin Dashboard](docs/screenshots/admin-dashboard.png)

### Reviewer Matching
![Reviewer Recommendations](docs/screenshots/reviewer-matching.png)

### Article Management
![SARMS Reviewer's Article Management](docs/screenshots/article-management.png)

### Reviewer Dashboard
![Reviewer Dashboard](docs/screenshots/reviewer-dashboard.png)

## Known limitations / next steps

- Matching quality requires further experimentation and validation.
- A similarity-based rank is decision support, not a substitute for human reviewer selection.
- Production hardening is incomplete, including comprehensive CSRF protection and operational security controls.
- Local SQLite and Flask development server are intended for prototyping, not a scaled deployment.

## Privacy and responsible use

Local databases, uploaded profile images, virtual environments, and environment secrets are excluded from source control. Do not use real student/reviewer information or confidential submissions in public samples. Review Git history before publishing.

## Author

**Abdullah Al Mahi**  
Computer Science undergraduate, Universiti Utara Malaysia (UUM)

*Academic prototype — work in progress.*
