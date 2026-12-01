from llm_analysis import grade_answer

question = "Tell me about yourself and what you are learning."
answer = ("Hello everyone, my name is Sithi and I am currently studying engineering. "
          "I am interested in learning new technologies, especially artificial intelligence, "
          "machine learning and software development. Every day I try to improve my knowledge "
          "and develop new skills.")

result = grade_answer(question, answer)
for key, value in result.items():
    print(f"{key}: {value}")