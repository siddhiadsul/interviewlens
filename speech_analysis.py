from faster_whisper import WhisperModel

# Always fillers
HARD_FILLERS = {"um", "umm", "uh", "uhh", "hmm", "er", "erm"}
# Fillers only when followed by a comma (a spoken pause)
SOFT_FILLERS = {"like", "so", "basically", "actually"}

PROMPT = "Umm, let me think like, hmm... Okay, here's what I'm, like, thinking. Uh, so basically, you know, I um..."
MODEL_SIZE = "base"   # change to "small" for better accuracy (slower)

# Load the model ONCE
model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")


def analyze_speech(audio_file):
    segments, info = model.transcribe(
        audio_file,
        word_timestamps=True,
        initial_prompt=PROMPT,
    )

    words = []
    raw_parts = []   # original text, with capitals and punctuation
    for segment in segments:
        for w in segment.words:
            raw = w.word.strip()
            clean = raw.lower().strip(".,!?;:\"'")
            words.append({"word": clean, "raw": raw, "start": w.start, "end": w.end})
            raw_parts.append(w.word)

    if len(words) == 0:
        return {"error": "No speech detected"}

    transcript = "".join(raw_parts).strip()

    # Fillers
    found_fillers = []
    for w in words:
        if w["word"] in HARD_FILLERS:
            found_fillers.append(w["word"])
        elif w["word"] in SOFT_FILLERS and w["raw"].endswith(","):
            found_fillers.append(w["word"])

    # Pace
    duration = words[-1]["end"] - words[0]["start"]
    wpm = len(words) / (duration / 60)

    # Pauses
    pauses = []
    for i in range(1, len(words)):
        gap = words[i]["start"] - words[i - 1]["end"]
        if gap > 1.0:
            pauses.append(round(float(gap), 1))

    return {
        "transcript": transcript,
        "total_words": len(words),
        "duration": round(float(duration), 1),
        "wpm": round(float(wpm)),
        "filler_count": len(found_fillers),
        "fillers": found_fillers,
        "pauses": pauses,
    }