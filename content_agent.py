import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv

MODEL = "claude-sonnet-4-5"
OUTPUT_PATH = Path("output/posts.json")


SYSTEM_PROMPT = """
You are the writing brain for a sharp social media automation agent.

Brand voice:
- Clear, direct, opinionated, and specific.
- Write like a smart operator, not a corporate marketer.
- Avoid generic phrases like "in today's fast-paced world," "unlock your potential," or "game-changing."
- Prefer concrete examples, punchy hooks, and useful takeaways.
- The writing should feel human, practical, and slightly bold.
"""


def get_client():
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Missing ANTHROPIC_API_KEY. Add it to your .env file."
        )

    return Anthropic(api_key=api_key)


def call_claude(client, user_prompt, max_tokens=800):
    try:
        response = client.messages.create(
            model=MODEL,
            max_tokens=max_tokens,
            temperature=0.7,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": user_prompt}
            ],
        )

        text = response.content[0].text.strip()

        if not text:
            raise RuntimeError("Claude returned an empty response.")

        return text

    except Exception as e:
        raise RuntimeError(f"Claude API call failed: {e}")


def generate_ideas(client, topic, platform=None):
    platform_instruction = (
        f"The user requested this platform: {platform}."
        if platform
        else "Choose the best platform for each idea: LinkedIn, Twitter/X, or Instagram."
    )

    prompt = f"""
Generate 3 social media post ideas for this topic:

Topic: {topic}

{platform_instruction}

Return exactly 3 ideas.

Format each idea like this:
1. [Platform] Tone — Short concept

Rules:
- Be specific.
- Avoid generic or corporate language.
- Each idea should be distinct.
- Make the ideas useful for a founder, operator, or ambitious professional.
"""

    return call_claude(client, prompt)


def get_valid_choice():
    while True:
        choice = input("\nSelect an idea (1-3): ").strip()

        if choice in ["1", "2", "3"]:
            return int(choice)

        print("Invalid selection. Please choose 1, 2, or 3.")


def draft_post(client, topic, ideas_text, selected_number):
    prompt = f"""
The user gave this topic:

{topic}

Claude generated these ideas:

{ideas_text}

The user selected idea #{selected_number}.

Draft the full social media post for that selected idea.

Rules:
- Make it platform-appropriate.
- Use a strong hook.
- Avoid generic corporate language.
- Write in a clear, sharp, opinionated operator voice.
- Keep it readable and practical.
- Do not include hashtags unless they genuinely help.
- Return only the final post content.
"""

    return call_claude(client, prompt, max_tokens=1000)


def revise_post(client, current_post, feedback):
    prompt = f"""
Revise this social media post based on the user's feedback.

Current post:
{current_post}

User feedback:
{feedback}

Rules:
- Keep the same core idea.
- Make the requested changes.
- Keep the voice sharp, specific, and non-corporate.
- Return only the revised post.
"""

    return call_claude(client, prompt, max_tokens=1000)


def save_post(topic, platform, content):
    OUTPUT_PATH.parent.mkdir(exist_ok=True)

    post_record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "topic": topic,
        "platform": platform,
        "content": content,
    }

    if OUTPUT_PATH.exists():
        try:
            with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
                posts = json.load(file)
        except json.JSONDecodeError:
            posts = []
    else:
        posts = []

    posts.append(post_record)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(posts, file, indent=2)

    print(f"\nSaved approved post to {OUTPUT_PATH}")


def guess_platform_from_idea(ideas_text, selected_number):
    lines = [line.strip() for line in ideas_text.splitlines() if line.strip()]
    selected_line = ""

    for line in lines:
        if line.startswith(f"{selected_number}."):
            selected_line = line
            break

    if "[LinkedIn]" in selected_line:
        return "LinkedIn"
    if "[Twitter" in selected_line or "[X]" in selected_line:
        return "Twitter/X"
    if "[Instagram]" in selected_line:
        return "Instagram"

    return "Unknown"


def main():
    parser = argparse.ArgumentParser(description="AI social media content agent using Claude.")
    parser.add_argument("--topic", type=str, help="Topic to generate content about.")
    parser.add_argument("--platform", type=str, choices=["LinkedIn", "Twitter", "Instagram"], help="Optional platform override.")

    args = parser.parse_args()

    topic = args.topic
    if not topic:
        topic = input("Enter a topic: ").strip()

    if not topic:
        print("Topic cannot be empty.")
        return

    client = get_client()

    print("\nGenerating ideas...")
    ideas = generate_ideas(client, topic, args.platform)
    print("\n" + ideas)

    selected_number = get_valid_choice()
    platform = args.platform or guess_platform_from_idea(ideas, selected_number)

    print("\nDrafting post...")
    post = draft_post(client, topic, ideas, selected_number)

    while True:
        print("\n--- Draft ---\n")
        print(post)
        print("\n-------------")

        feedback = input("\nApprove or give feedback: ").strip()

        if feedback.lower() == "approve":
            save_post(topic, platform, post)
            break

        if not feedback:
            print("Please type 'approve' or give revision feedback.")
            continue

        print("\nRevising...")
        post = revise_post(client, post, feedback)


if __name__ == "__main__":
    main()
