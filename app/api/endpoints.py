from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    StoryInput, EpisodeDecomposition, EmotionResult, EmotionRequest,
    RetentionPrediction, RetentionRequest, CliffhangerScore, CliffhangerRequest,
    OptimizationSuggestion, OptimizationRequest, SeriesGenerationResponse, EpisodeAnalysis
)
from app.services.story_decomposer import decompose_story
from app.services.emotion_analyzer import analyze_emotion
from app.services.retention_predictor import predict_retention
from app.services.cliffhanger_scorer import score_cliffhanger
from app.services.optimization_engine import optimize_story

router = APIRouter()

@router.post("/decompose-story", response_model=list[EpisodeDecomposition])
async def api_decompose_story(request: StoryInput):
    try:
        return decompose_story(request.story_idea)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze-emotion", response_model=EmotionResult)
async def api_analyze_emotion(request: EmotionRequest):
    return analyze_emotion(request.text)

@router.post("/predict-retention", response_model=RetentionPrediction)
async def api_predict_retention(request: RetentionRequest):
    return predict_retention(request.text)

@router.post("/score-cliffhanger", response_model=CliffhangerScore)
async def api_score_cliffhanger(request: CliffhangerRequest):
    return score_cliffhanger(request.cliffhanger_text)

@router.post("/optimize-story", response_model=OptimizationSuggestion)
async def api_optimize_story(request: OptimizationRequest):
    return optimize_story(request.content, request.cliffhanger)

@router.post("/generate-series", response_model=SeriesGenerationResponse)
async def api_generate_series(request: StoryInput):
    try:
        print(f"Decomposing story...")
        episodes_raw = decompose_story(request.story_idea)
        
        episodes_analysis = []
        for ep in episodes_raw:
            print(f"Analyzing episode {ep.get('episode_number')}...")
            content = ep.get('content', '')
            cliffhanger = ep.get('cliffhanger', '')
            full_text = content + " " + cliffhanger
            
            emotion = analyze_emotion(full_text)
            retention = predict_retention(full_text)
            cliff_score = score_cliffhanger(cliffhanger)
            optimization = optimize_story(content, cliffhanger)
            
            episodes_analysis.append(EpisodeAnalysis(
                episode=EpisodeDecomposition(**ep),
                emotion=EmotionResult(**emotion),
                retention=RetentionPrediction(**retention),
                cliffhanger=CliffhangerScore(**cliff_score),
                optimization=OptimizationSuggestion(**optimization)
            ))
            
        return SeriesGenerationResponse(
            story_idea=request.story_idea,
            total_episodes=len(episodes_analysis),
            episodes=episodes_analysis
        )
    except Exception as e:
        print(f"Error during series generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))
