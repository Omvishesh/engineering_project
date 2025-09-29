# File: summarizer.py

import os
import json
import argparse
from groq import Groq
from dotenv import load_dotenv

def summarize_with_groq(client: Groq, title: str, abstract: str) -> str:
    """
    Generates a summary for a paper's title and abstract using the Groq API.
    """
    print("\n[INFO] Sending data to Groq for summarization...")
    
    # We use a system prompt to give the LLM its persona and goal.
    system_prompt = (
        "You are an expert research assistant. Your task is to create a concise, "
        "one-paragraph summary of an academic paper based on its title and abstract. "
        "Explain the core problem, the proposed solution, and the main outcome in a way "
        "that is easy for a non-expert to understand."
    )
    
    # The user prompt contains the specific data for the task.
    user_prompt = (
        f"Please summarize the following paper:\n\n"
        f"**Title:** {title}\n\n"
        f"**Abstract:** {abstract}"
    )

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                }
            ],
            model="openai/gpt-oss-20b", # A great, fast model on Groq
            temperature=0.7,
            max_tokens=250,
        )
        summary = chat_completion.choices[0].message.content
        print("[INFO] Summary received successfully!")
        return summary
    except Exception as e:
        print(f"[ERROR] Failed to get summary from Groq API: {e}")
        return None

def main():
    # --- Setup ---
    load_dotenv() # Loads the GROQ_API_KEY from the .env file
    
    # parser = argparse.ArgumentParser(description="Summarize a paper using its metadata JSON file and the Groq API.")
    # parser.add_argument("E:\\Engineering Project\\paper_data\\Proceedings_of_the_AAAI_Conference_on_Artificial_Intelligence_35\\No_1_AAAI-21_Technical_Tracks_1Volume\\paper1.json", type=str, help="The path to the JSON file containing the paper's metadata.")
    # args = parser.parse_args()

    file_path = "E:\\Engineering Project\\paper_data\\Proceedings_of_the_AAAI_Conference_on_Artificial_Intelligence_35\\No_1_AAAI-21_Technical_Tracks_1Volume\\paper1.json"
    # --- API Key Check ---
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("[ERROR] GROQ_API_KEY not found. Please create a .env file with your key.")
        return
        
    client = Groq(api_key=api_key)

    # --- File Reading and Validation ---
    try:
        print(f"[INFO] Reading metadata from: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Ensure the necessary keys exist in the JSON file
        title = data.get("title")
        abstract = data.get("abstract")
        
        if not title or not abstract:
            print("[ERROR] JSON file must contain 'title' and 'abstract' keys.")
            return

    except FileNotFoundError:
        print(f"[ERROR] The file '{args.file_path}' was not found.")
        return
    except json.JSONDecodeError:
        print(f"[ERROR] The file '{args.file_path}' is not a valid JSON file.")
        return
    
    # --- Generate Summary ---
    summary = summarize_with_groq(client, title, abstract)
    
    if summary:
        print("\n" + "="*20 + " Paper Summary " + "="*20)
        print(f"\nTitle: {title}\n")
        print(summary)
        print("\n" + "="*57)

if __name__ == "__main__":
    main()