from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import re

model = SentenceTransformer('all-MiniLM-L6-v2')

def predict_retention(text: str):
    # 1. Chunk text into rough sequences to simulate time passing (90s total)
    raw_chunks = re.split(r'(?<=[.!?]) +', text.strip())
    chunks = [c for c in raw_chunks if len(c.strip()) > 5]
    if not chunks:
        chunks = [text]
        
    num_chunks = len(chunks)
    
    # We want to map these to 6 time blocks for a 90s video (15s each)
    TIME_BLOCKS = 6
    block_size = max(1, num_chunks // TIME_BLOCKS)
    
    timeline = []
    
    # Analyze similarities between consecutive blocks to judge pacing/risk
    for i in range(TIME_BLOCKS):
        start_idx = i * block_size
        # The last block takes any remaining chunks
        end_idx = (i + 1) * block_size if i < TIME_BLOCKS - 1 else num_chunks
        
        block_text = " ".join(chunks[start_idx:end_idx])
        if not block_text.strip():
            continue
            
        time_label = f"{i*15}-{(i+1)*15}s"
        
        emb = model.encode([block_text])[0]
        
        timeline.append({
            "time_block": time_label,
            "text": block_text,
            "embedding": emb,
        })
        
    results = []
    high_risk_zones = []
    
    overall_risk = 0.0
    
    for j in range(len(timeline)):
        # Calculate heuristics for risk: length/pacing + semantic change
        current_len = len(timeline[j]["text"].split())
        
        # If pacing is too slow/fast
        pacing_risk = 0.0
        if current_len > 60: # Too much dialogue/action for 15s
            pacing_risk += 0.3
        elif current_len < 10: # Too little happening
            pacing_risk += 0.2
            
        # Semantic similarity with previous block (are we repeating ourselves?)
        semantic_risk = 0.0
        if j > 0:
            sim = cosine_similarity(
                [timeline[j]['embedding']], 
                [timeline[j-1]['embedding']]
            )[0][0]
            
            # If similarity is very high, the plot isn't moving
            if sim > 0.85:
                semantic_risk += 0.5
            elif sim > 0.7:
                semantic_risk += 0.3
        
        block_risk_score = min(pacing_risk + semantic_risk + 0.1, 1.0) # Base 0.1 risk
        overall_risk += block_risk_score
        
        if block_risk_score > 0.6:
            r_level = "High"
            r_reason = "Pacing issue or plot stagnation detected."
        elif block_risk_score > 0.4:
            r_level = "Medium"
            r_reason = "Slight drop in engagement momentum."
        else:
            r_level = "Low"
            r_reason = "Strong plot progression."
            
        results.append({
            "time_block": timeline[j]["time_block"],
            "risk_score": round(block_risk_score, 2),
            "risk_level": r_level,
            "reason": r_reason
        })
        
        if r_level == "High":
             high_risk_zones.append(results[-1])

    # Average the risk overall, but the value is in the time blocks
    avg_risk = overall_risk / max(1, len(results))
    
    if avg_risk > 0.5:
        overall_level = "High"
    elif avg_risk > 0.3:
        overall_level = "Medium"
    else:
        overall_level = "Low"

    return {
        "overall_risk_score": round(avg_risk, 2),
        "overall_risk_level": overall_level,
        "time_blocks": results,
        "high_risk_zones": high_risk_zones
    }
