from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class StoryInput(BaseModel):
    story_idea: str = Field(..., description="The short story idea to generate episodes from.")

class EpisodeDecomposition(BaseModel):
    episode_number: int
    title: str
    content: str
    cliffhanger: str

class EmotionResult(BaseModel):
    dominant_emotion: str
    emotion_scores: Dict[str, float]

class EmotionRequest(BaseModel):
    text: str

class RetentionPrediction(BaseModel):
    risk_score: float
    risk_level: str
    drop_off_reason: Optional[str] = None

class RetentionRequest(BaseModel):
    text: str

class CliffhangerScore(BaseModel):
    score: float
    explanation: str
    
class CliffhangerRequest(BaseModel):
    cliffhanger_text: str

class OptimizationSuggestion(BaseModel):
    pacing_suggestion: str
    tension_suggestion: str
    engagement_suggestion: str

class OptimizationRequest(BaseModel):
    content: str
    cliffhanger: str

class EpisodeAnalysis(BaseModel):
    episode: EpisodeDecomposition
    emotion: EmotionResult
    retention: RetentionPrediction
    cliffhanger: CliffhangerScore
    optimization: OptimizationSuggestion

class SeriesGenerationResponse(BaseModel):
    story_idea: str
    total_episodes: int
    episodes: List[EpisodeAnalysis]
