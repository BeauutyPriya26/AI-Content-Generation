from textblob import TextBlob
from typing import Dict, Any, List
import re
from collections import Counter

class AnalyticsEngine:
    @staticmethod
    def calculate_readability(text: str) -> float:
        """Calculate Flesch Reading Ease Score (Approximate)"""
        if not text:
            return 0.0
        
        blob = TextBlob(text)
        num_sentences = len(blob.sentences) if blob.sentences else 1
        num_words = len(blob.words)
        num_syllables = 0
        
        for word in blob.words:
            num_syllables += AnalyticsEngine.count_syllables(word)
            
        if num_words == 0 or num_sentences == 0:
            return 0.0
            
        # Flesch Reading Ease Formula
        score = 206.835 - (1.015 * (num_words / num_sentences)) - (84.6 * (num_syllables / num_words))
        return max(0.0, min(100.0, score))

    @staticmethod
    def count_syllables(word: str) -> int:
        word = word.lower()
        count = 0
        vowels = "aeiouy"
        if word[0] in vowels:
            count += 1
        for index in range(1, len(word)):
            if word[index] in vowels and word[index - 1] not in vowels:
                count += 1
        if word.endswith("e"):
            count -= 1
        if count == 0:
            count += 1
        return count

    @staticmethod
    def calculate_engagement_score(text: str, sentiment: float, subjectivity: float) -> float:
        """Estimate engagement potential based on sentiment intensity and subjectivity."""
        # Higher subjectivity (opinions) + specific sentiment often leads to higher engagement
        base_score = 50
        
        # Sentiment impact (extreme sentiment is more engaging)
        sentiment_impact = abs(sentiment) * 30 
        
        # Subjectivity impact (more personal/opinionated is often more engaging)
        subjectivity_impact = subjectivity * 20
        
        # Length penalty (too short might be less engaging)
        length_bonus = min(10, len(text.split()) / 20)
        
        score = base_score + sentiment_impact + subjectivity_impact + length_bonus
        return max(0.0, min(100.0, score))

    @staticmethod
    def get_suggestions(text: str, readability: float, sentiment: float) -> List[str]:
        suggestions = []
        
        # Readability Suggestions
        if readability < 30:
            suggestions.append("⚠️ The content is very difficult to read. Consider simple sentences and shorter words.")
        elif readability < 50:
            suggestions.append("ℹ️ The text is somewhat complex. Try to simplify for a broader audience.")
        
        # Sentiment Suggestions
        if -0.1 <= sentiment <= 0.1:
            suggestions.append("💡 The tone is very neutral. Consider using more emotive language to drive engagement.")
        
        # Structure Suggestions
        if text.count('\n') < 2 and len(text.split()) > 50:
            suggestions.append("📝 Consider breaking the text into paragraphs for better readability.")
            
        if "?" not in text:
            suggestions.append("❓ Try adding a question to encourage audience interaction.")

        return suggestions

    @staticmethod
    def analyze_content(text: str) -> Dict[str, Any]:
        if not text:
            return {
                "word_count": 0,
                "character_count": 0,
                "sentiment_polarity": 0.0,
                "sentiment_subjectivity": 0.0,
                "avg_sentence_length": 0,
                "readability_score": 0,
                "engagement_score": 0,
                "keyword_density": {},
                "suggestions": []
            }

        try:
            blob = TextBlob(text)
            sentiment_polarity = blob.sentiment.polarity
            sentiment_subjectivity = blob.sentiment.subjectivity
            num_sentences = len(blob.sentences) if blob.sentences else 1 
            avg_sentence_length = len(blob.words) / num_sentences
        except Exception:
            # Fallback
             sentiment_polarity = 0.0
             sentiment_subjectivity = 0.0
             avg_sentence_length = 0
             blob = None

        # Advanced Metrics
        readability = AnalyticsEngine.calculate_readability(text)
        engagement = AnalyticsEngine.calculate_engagement_score(text, sentiment_polarity, sentiment_subjectivity)
        suggestions = AnalyticsEngine.get_suggestions(text, readability, sentiment_polarity)

        # Basic Stats
        words = text.split()
        word_count = len(words)
        character_count = len(text)
        
        # Keyword Density
        filtered_words = [w.lower() for w in words if len(w) > 4]
        keyword_counts = Counter(filtered_words).most_common(5)
        keyword_density = {k: v for k, v in keyword_counts}

        return {
            "word_count": word_count,
            "character_count": character_count,
            "sentiment_polarity": round(sentiment_polarity, 2),
            "sentiment_subjectivity": round(sentiment_subjectivity, 2),
            "avg_sentence_length": round(avg_sentence_length, 2),
            "readability_score": round(readability, 1),
            "engagement_score": round(engagement, 1),
            "keyword_density": keyword_density,
            "suggestions": suggestions
        }
