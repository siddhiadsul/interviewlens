from match_analysis import resume_job_match, answer_relevance
from speech_analysis import analyze_speech

# 1. Resume vs job
resume = "I am an engineering student. I built a machine learning project using Python and I know software development."
job = "We are looking for an AI intern with Python and machine learning skills."
print("Resume vs job match:", resume_job_match(resume, job), "%")

# 2. Question vs your real spoken answer (from Whisper)
question = "Tell me about yourself and what you are learning."
speech = analyze_speech("test.mp3")
print("Answer relevance   :", answer_relevance(question, speech["transcript"]), "%")

# 3. A wrong answer, to prove it can tell the difference
wrong_answer = "My favourite food is pizza and I like watching cricket."
print("Wrong answer score :", answer_relevance(question, wrong_answer), "%")