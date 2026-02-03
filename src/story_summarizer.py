import openai
import os

# Ensure your key is set as an environment variable
openai.api_key = os.getenv("OPENAI_API_KEY")
def summarize_text_gpt(text, category, month):
    if not text.strip():
        return "No relevant email content to summarize."

    prompt = (
        f"Summarize the following set of internal emails related to '{category}' for the month '{month}'. "
        f"Write a brief story-style summary that highlights the main events, issues, or discussions:\n\n{text[:10000]}"
    )

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=300
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Error: {e}"
