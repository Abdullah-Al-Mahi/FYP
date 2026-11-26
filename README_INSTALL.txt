SARMS — Semantic Matching Experiment (SBERT + biography-free TF-IDF)
=================================================================

WHAT THIS EXPERIMENT DOES
- Replaces backend/matching.py only.
- Keeps Flask routes, UI, reviewer names, and all database tables unchanged.
- Reviewer biography remains excluded; only research_areas + expertise_keywords.
- Articles use title, abstract, keywords.
- Combines 60% pretrained semantic embedding similarity and 40% lexical TF-IDF similarity.
- Returns the same keys and score range [0,1] as the original matcher.
- NO evaluation labels or expected reviewer names are used inside the matcher.

IMPORTANT: The embedding model must download on its first use. Internet needed.
The package does NOT ship with the model weights. The weights will be cached locally.

INSTALL ON WINDOWS (PowerShell, in your FYP project folder)
1. Stop Flask (Ctrl+C).
2. BACK UP your existing backend/matching.py to somewhere outside this folder.
3. Extract this ZIP and copy backend/matching.py into your FYP/backend/ folder.
4. Copy requirements-semantic.txt to your FYP project root.
5. Activate your environment:
       .\.venv\Scripts\Activate.ps1
   If needed, use the VS Code terminal activation already working on your PC.
6. Install dependencies (first existing, then new):
       python -m pip install -r requirements.txt
       python -m pip install -r requirements-semantic.txt
7. Verify the model loads and see one ranked result:
       python semantic_smoke_test.py
   The first run downloads sentence-transformers/all-MiniLM-L6-v2 and can take time.
8. Run your UNCHANGED evaluation:
       python evaluate.py
   Inspect the table printed under THRESHOLD COMPARISON and evaluation_report.txt.
9. Start the website:
       python app.py

OPTIONAL COMPARISON WITHOUT MODIFYING FILES
- In a new PowerShell terminal, after activating .venv:
       $env:SARMS_MATCHING_MODE="tfidf"
       python evaluate.py
  This uses the 49.36% biography-free TF-IDF baseline on the bundled historical
  52-article dataset, threshold 0.00.
- Switch back to semantic testing:
       $env:SARMS_MATCHING_MODE="semantic"
       python evaluate.py
- You can clear the override with:
       Remove-Item Env:SARMS_MATCHING_MODE

WHAT THE SCORE MEANS
- Scores displayed on reviewer cards are similarity/relevance scores, NOT
  Precision@3 and NOT calibrated probabilities.
- The evaluation script calculates Precision@3 using its expected reviewers.
- No semantic Precision@3 result is claimed in this kit because the pretrained
  model cannot be downloaded and run in this current build environment.
- 70% is a research target, not a promised outcome.
- Current evaluation set has already been used for model development. For
  academically defensible final results, test on NEW labeled articles that
  were not used to choose the algorithm or weighting.

IF THE SEMANTIC MODEL CANNOT LOAD
- Ensure internet is available for the first model download.
- Check with: python -m pip show sentence-transformers
- For a temporary TF-IDF-only fallback: $env:SARMS_MATCHING_MODE="tfidf"
- To revert completely, restore your backup matching.py.

GITHUB
- After successful testing, commit backend/matching.py and
  requirements-semantic.txt. Do NOT upload downloaded model weights, database,
  .venv, or local Hugging Face caches.
