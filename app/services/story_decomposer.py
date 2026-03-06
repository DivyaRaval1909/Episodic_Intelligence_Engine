import json
import re
from openai import OpenAI
import os
from dotenv import load_dotenv

# Set up the OpenAI client with the provided key
load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def decompose_story(story_idea: str):
    prompt = f"""
    You are an expert vertical series scriptwriter (like TikTok/Shorts series).
    Convert the following short story idea into a structured 5 to 8 episode series.
    Each episode should be roughly 90 seconds of content.
    Return ONLY a JSON array with the following format for each object, without any markdown formatting or extra text:
    [{{
        "episode_number": 1,
        "title": "Episode Title",
        "content": "Detailed summary of the episode...",
        "cliffhanger": "The cliffhanger ending of the episode"
    }}]

    Story Idea: {story_idea}
    """
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You output valid JSON arrays only."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )
    
    content = response.choices[0].message.content
    
    # Try to extract the JSON array if there's markdown
    match = re.search(r'\[.*\]', content, re.DOTALL)
    if match:
        content = match.group(0)
        
    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        print(f"Failed to parse OpenAI response: {content}")
        raise e
