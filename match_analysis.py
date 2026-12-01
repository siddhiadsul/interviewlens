from sentence_transformers import SentenceTransformer, util

# Load the model ONCE
model = SentenceTransformer("all-MiniLM-L6-v2")


def similarity(text1, text2):
    """Returns a score from 0 to 100 for how close two texts are in meaning."""
    vec1 = model.encode(text1)
    vec2 = model.encode(text2)
    score = util.cos_sim(vec1, vec2).item()
    return max(0, round(score * 100))


def resume_job_match(resume_text, job_text):
    return similarity(resume_text, job_text)


def answer_relevance(question, answer):
    return similarity(question, answer)