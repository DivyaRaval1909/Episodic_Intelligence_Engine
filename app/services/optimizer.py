def generate_optimizations(emotion_data, retention_data):
    suggestions = []

    # 1. Analyze Flat Zones from the Emotion Analyzer
    flat_zones = emotion_data.get('flat_zones', [])
    if flat_zones:
        for zone in flat_zones:
            suggestions.append({
                "type": "Emotional Pacing",
                "issue": f"Flat emotional engagement ({zone['emotion']}) detected for {zone['length']} chunks.",
                "fix": f"Try introducing a sudden conflict or change in tone to break up the static '{zone['emotion']}' feeling."
            })
    else:
        suggestions.append({
            "type": "Emotional Pacing",
            "issue": "None detected.",
            "fix": "Your emotional pacing shifts dynamically. Great job!"
        })

    # 2. Analyze High Risk Zones from the Retention Predictor
    high_risk_zones = retention_data.get('high_risk_zones', [])
    if high_risk_zones:
        for zone in high_risk_zones:
            suggestions.append({
                "type": "Retention Risk",
                "issue": f"High drop-off risk predicted between {zone['time_block']}. Reason: {zone['reason']}",
                "fix": "Speed up the dialogue, cut exposition, or add visual action specifically in this time window."
            })
    else:
        suggestions.append({
            "type": "Retention Risk",
            "issue": "No significant drop-off zones detected.",
            "fix": "The pacing and semantic variation look solid across all time blocks."
        })
        
    # 3. Overall Script Health
    total_risk = retention_data.get('overall_risk_score', 0)
    if total_risk > 0.6:
         suggestions.append({
            "type": "Overall Health",
            "issue": "The overall pacing of the episode is sluggish.",
            "fix": "Consider condensing the episode entirely. Ensure the plot moves forward in every 15-second block."
        })

    return {
        "suggestions": suggestions,
        "total_issues_found": len([s for s in suggestions if "None detected" not in s["issue"] and "No significant drop" not in s["issue"]])
    }
