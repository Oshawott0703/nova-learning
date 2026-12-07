# NOVA — Learn without limits

NOVA is an education platform prototype built with **Python and Streamlit**.

## Run locally

1. Install Python 3.10 or newer.
2. Download this repository and extract it.
3. Open Command Prompt in the extracted folder.
4. Install the dependency:

   ```bash
   py -m pip install -r requirements.txt
   ```

5. Start NOVA:

   ```bash
   py -m streamlit run app.py
   ```

6. Open the local address shown in the terminal (usually http://localhost:8501).

If the `py` command is unavailable, try `python -m pip` and `python -m streamlit`.

## Current prototype

- Dark NOVA dashboard and navigation
- Dashboard, Discover, My Learning, AI Tutor, Exam Centre, Achievements and My Progress sections
- Individual practice sessions with original sample questions, answer checking and explanations
- Australian assessment categories
- Unofficial-practice disclaimer

## Important limitations

This is an early prototype. Accounts, cloud-saved progress, a live AI tutor, full timed mock exams, adaptive question generation and mobile app packaging are not implemented yet. The AI Tutor currently uses simple built-in educational responses and does not require a paid AI API key.

All NOVA practice questions are original, unofficial practice material. They are not official exam papers and are not endorsed by assessment providers.

## Deploy

For a simple hosted demo, connect this GitHub repository to Streamlit Community Cloud and set the main file path to `app.py`. Hosting availability and usage limits depend on the provider.
