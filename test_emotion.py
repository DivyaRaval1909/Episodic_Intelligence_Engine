from app.services.emotion_analyzer import analyze_emotion

test_text = "Episode Title\nDetailed summary of the episode...\nThe cliffhanger ending of the episode"

try:
    print("Testing standard Phase 2 input...")
    result = analyze_emotion(test_text)
    print("Success. Result:")
    import json
    print(json.dumps(result, indent=2))
except Exception as e:
    print(f"Error occurred: {e}")
