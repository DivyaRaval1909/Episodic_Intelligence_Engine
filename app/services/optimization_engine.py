import ollama
import json
import re

def optimize_story(content: str, cliffhanger: str):
    prompt = f"""
    Analyze this vertical storytelling episode and suggest pacing, tension, and engagement improvements.
    Output ONLY a JSON object in the exact format, no markdown: 
    {{"pacing_suggestion": "...", "tension_suggestion": "...", "engagement_suggestion": "..."}}
    
    Content: {content}
    Cliffhanger: {cliffhanger}
    """
    
    response = ollama.chat(model='llama3', messages=[
        {'role': 'system', 'content': 'You output valid JSON only.'},
        {'role': 'user', 'content': prompt}
    ])
    
    res = response['message']['content']
    match = re.search(r'\{.*\}', res, re.DOTALL)
    if match:
        res = match.group(0)
        
    try:
        data = json.loads(res)
        return data
    except Exception as e:
        print(f"Failed to parse optimization: {e}, payload: {res}")
        return {
            "pacing_suggestion": "Ensure the acts move swiftly given the short format.",
            "tension_suggestion": "Raise stakes earlier in the episode.",
            "engagement_suggestion": "Open with a visual hook."
        }
