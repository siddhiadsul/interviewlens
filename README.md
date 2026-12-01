# 🎤 InterviewLens

AI feedback on a mock interview video: **what you said, how you said it, and how well you fit the job.**

Upload a short video answer, paste your resume and a job description, and get a scorecard with a radar chart, eye-contact timeline and a better version of your answer.

![Scorecard](images/screenshot2.png)

## Why I built it
Most students practise interviews alone and get no feedback. InterviewLens gives instant, measurable feedback using four AI models working together.

## How it works

```
Video ──► Whisper ───────► transcript, pace, filler words, pauses ─┐
      └─► MediaPipe ─────► eye contact % and timeline ─────────────┤
Resume + Job ─► Sentence-Transformers ─► match score ──────────────┼─► Streamlit scorecard
Transcript ───► LLM (GPT-OSS 120B via Groq) ─► grades + better answer ┘
```

| Model | Job |
|---|---|
| **faster-whisper** (speech-to-text) | Transcribes the answer with word timestamps, finds filler words, pace and pauses |
| **MediaPipe Face Landmarker** (computer vision) | Tracks iris and head position to estimate eye contact every second |
| **Sentence-Transformers** (embeddings) | Scores how well the resume matches the job description |
| **LLM** (GPT-OSS 120B on Groq) | Grades clarity, structure, depth and relevance, and writes a better answer |

## Results I measured
- Eye contact detection matched my manual labels on **[X] of [Y] seconds ([Z]%)** on a test video.
- Filler detection found **[A] of [B]** fillers I said on purpose in a test clip.

## Design decisions
- **Smarter filler detection:** "um/uh/hmm" always count. "like/so/basically/actually" count only when followed by a spoken pause (a comma in the transcript), so normal sentences like "I like tennis" are not penalised.
- **No invented facts:** the LLM may not make up degrees, projects or skills. It uses `[placeholders]` where the candidate should add a real example.
- **Speech-recognition errors:** the LLM is told the transcript may contain misheard words, so it does not judge spelling or repeat unclear phrases.
- **Repeatable scores:** LLM temperature is set to 0.
- **Dependency pinning:** `av<17` is locked in `requirements.txt` because newer versions break faster-whisper.

## Limitations (honest)
- Whisper can mishear technical words and names. A larger model (`small`) is more accurate but slower.
- Eye contact is estimated from iris and head position. It works best with good lighting and the camera at eye level. It does not handle glasses glare or several faces.
- Running on CPU, a 5-minute video can take a few minutes.
- Scores are guidance, not a real hiring decision.

## Run it yourself
```bash
git clone https://github.com/siddhiadsul/interviewlens.git
cd interviewlens
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
```

1. Download the face model (about 4 MB) into the project folder:
   ```
   https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
   ```
2. Copy `.env.example` to `.env` and add your free key from [console.groq.com](https://console.groq.com) (no credit card needed).
3. Start the app:
   ```bash
   streamlit run app.py
   ```

## Tech stack
Python · faster-whisper · MediaPipe · OpenCV · Sentence-Transformers · Groq API · Streamlit · Plotly

## Author
Siddhi Adsul. siddhiadsul@gmail.com
