import json
import re
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
# Set up the OpenAI client with the provided key
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def score_cliffhanger(cliffhanger_text: str):
    # Base heuristic checks
    heuristic_score = 2.0 # starting base
    reasons = []

    # Does it end with an open question?
    if '?' in cliffhanger_text[-20:]:  
        heuristic_score += 1.5
        reasons.append("Ends with a direct open question.")
        
    # Is there a sudden exclamation or shock?
    if '!' in cliffhanger_text:
        heuristic_score += 0.5
        reasons.append("Contains high-energy exclamation.")

    # Extremely short cliffhangers are usually punchier
    if len(cliffhanger_text.split()) < 15:
        heuristic_score += 0.5
        reasons.append("Punchy, short duration.")
        
    heuristic_score = min(heuristic_score, 5.0)

    # LLM qualitative analysis
    prompt = f"""
    Analyze the following cliffhanger for a vertical short-form series. 
    Assign a creative strength score from 0 to 5, where 5 is extremely compelling.
    Respond ONLY with a JSON object in the exact format below, without markdown:
    {{"score": 4.5, "explanation": "Why you gave this score"}}
    
    Cliffhanger: {cliffhanger_text}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You output valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        content = response.choices[0].message.content
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            content = match.group(0)
            
        data = json.loads(content)
        llm_score = float(data.get('score', 3.0))
        llm_explanation = data.get('explanation', "No explanation provided.")
    except Exception as e:
        print(f"Failed to parse OpenAI score: {e}")
        llm_score = 3.0
        llm_explanation = "Fallback score due to parsing error."

    # Combine scores (50/50 weighting)
    final_score = round((heuristic_score + llm_score) / 2, 2)
    
    full_explanation = f"Heuristics detected: {' '.join(reasons)} | AI Analysis: {llm_explanation}"

    return {
        "score": final_score, 
        "explanation": full_explanation,
        "heuristic_breakdown": {
            "score": heuristic_score,
            "reasons": reasons
        },
        "llm_breakdown": {
            "score": llm_score,
            "explanation": llm_explanation
        }
    }
