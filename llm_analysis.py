import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq()

# Model name lives in ONE place, so a rename is a one-line fix
MODEL = "openai/gpt-oss-120b"


def grade_answer(question, answer):
    prompt = f"""You are a strict but kind interviewer. Grade this interview answer.

Question: {question}
Answer: {answer}

RULES:
- The answer is an automatic speech transcript. It may contain misheard words. Do NOT judge spelling or punctuation, judge the content and structure.
- Only use facts that appear in the answer. NEVER invent degrees, years, projects or skills.
- If a phrase looks misheard or unclear, do not repeat it. Use a placeholder like [add the course name here] instead.
- In "better_answer", where a real example would help, write a placeholder like [add your project name here].

Reply with ONLY valid JSON in exactly this shape:
{{
  "clarity": <0-10>,
  "structure": <0-10>,
  "depth": <0-10>,
  "relevance": <0-10>,
  "good": "<one sentence on what was good>",
  "improve": "<one sentence on what to improve>",
  "better_answer": "<a better version, 3-4 sentences, using only facts from the answer plus [placeholders]>"
}}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        max_completion_tokens=2000,
        temperature=0,
    )

    text = response.choices[0].message.content or ""
    text = text[text.find("{"): text.rfind("}") + 1]

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"error": "The AI reply could not be read. Please try again."}

    