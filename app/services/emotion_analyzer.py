from transformers import pipeline
import re

# Load pipeline but handle the case where it downloads models on first run
emotion_classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", return_all_scores=True)

def analyze_emotion(text: str):
    # 1. Chunk text into rough "sentences" or sequences to simulate time passing
    # A simple split by punctuation
    raw_chunks = re.split(r'(?<=[.!?]) +', text.strip())
    # Filter out empty strings and overly short chunks that might just be punctuation
    chunks = [c for c in raw_chunks if len(c.strip()) > 5]
    
    # If the text is very short and didn't split, just treat it as one chunk
    if not chunks:
        chunks = [text]

    arc = []
    overall_scores = {}
    
    # Track previous chunks to find "flat zones"
    # A flat zone occurs when the dominant emotion doesn't change for several chunks
    flat_zones = []
    current_flat_start = 0
    current_emotion = None
    flat_streak = 0

    for i, chunk in enumerate(chunks):
        # Truncate to avoid model errors, though sentences should be short enough
        results = emotion_classifier(chunk[:512])
        scores = {res['label']: float(res['score']) for res in results[0]}
        
        # Accumulate overall scores
        for label, score in scores.items():
            overall_scores[label] = overall_scores.get(label, 0) + score
            
        dominant = max(scores, key=scores.get)
        
        # Add to the timeline arc
        arc.append({
            "chunk_index": i,
            "text": chunk,
            "dominant_emotion": dominant,
            "confidence": scores[dominant]
        })
        
        # Flat zone detection logic (e.g., if emotion is same for 3+ chunks)
        if dominant == current_emotion:
            flat_streak += 1
        else:
            if flat_streak >= 3:
                flat_zones.append({
                    "start_index": current_flat_start,
                    "end_index": i - 1,
                    "emotion": current_emotion,
                    "length": flat_streak,
                    "reason": f"No emotional shift for {flat_streak} consecutive beats."
                })
            current_emotion = dominant
            current_flat_start = i
            flat_streak = 1

    # Check for a flat zone at the very end
    if flat_streak >= 3:
        flat_zones.append({
            "start_index": current_flat_start,
            "end_index": len(chunks) - 1,
            "emotion": current_emotion,
            "length": flat_streak,
            "reason": f"No emotional shift for {flat_streak} consecutive beats."
        })

    # Average out the overall scores
    num_chunks = len(chunks)
    for label in overall_scores:
        overall_scores[label] = overall_scores[label] / num_chunks
        
    overall_dominant = max(overall_scores, key=overall_scores.get)

    return {
        "overall_dominant_emotion": overall_dominant,
        "overall_emotion_scores": overall_scores,
        "emotional_arc": arc,
        "flat_zones": flat_zones,
        "total_chunks": num_chunks
    }
