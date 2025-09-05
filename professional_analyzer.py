#!/usr/bin/env python3
"""
SonicScope Professional Audio Analyzer
Phase 1 Implementation - Free Open Source Tools
"""

import re
import json
from datetime import datetime
from collections import Counter, defaultdict
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import statistics

class ProfessionalAnalyzer:
    def __init__(self):
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        self.emotion_keywords = {
            'stress': ['pressure', 'urgent', 'deadline', 'worried', 'concerned', 'anxious'],
            'confidence': ['confident', 'sure', 'certain', 'definitely', 'absolutely'],
            'engagement': ['interesting', 'great', 'excellent', 'love', 'excited'],
            'frustration': ['frustrated', 'annoying', 'difficult', 'problem', 'issue']
        }
        
        self.decision_patterns = [
            r'we (?:will|shall|are going to|decided to) (.+)',
            r'let\'s (.+)',
            r'(?:decision|decided|conclude) (?:is|to) (.+)',
            r'we agree (?:to|that) (.+)'
        ]
        
        self.commitment_patterns = [
            r'(?:I will|I\'ll|we will|we\'ll) (.+) by (.+)',
            r'(?:deadline|due) (?:is|by) (.+)',
            r'(?:promise|commit) to (.+)',
            r'(?:deliver|complete) (.+) by (.+)'
        ]
        
        self.risk_keywords = [
            'risk', 'concern', 'issue', 'problem', 'challenge', 'obstacle',
            'delay', 'behind', 'late', 'budget', 'cost', 'expensive'
        ]

    def analyze_emotions(self, segments):
        """Real-time emotion detection"""
        emotions = {}
        
        for segment in segments:
            speaker = segment['speaker']
            text = segment['text'].lower()
            
            if speaker not in emotions:
                emotions[speaker] = {
                    'stress': 0, 'confidence': 0, 'engagement': 0, 'frustration': 0,
                    'overall_sentiment': 0, 'segments_analyzed': 0
                }
            
            # Sentiment analysis
            sentiment = self.sentiment_analyzer.polarity_scores(text)
            emotions[speaker]['overall_sentiment'] += sentiment['compound']
            emotions[speaker]['segments_analyzed'] += 1
            
            # Emotion detection
            for emotion, keywords in self.emotion_keywords.items():
                score = sum(1 for keyword in keywords if keyword in text)
                emotions[speaker][emotion] += score
        
        # Calculate averages
        for speaker in emotions:
            count = emotions[speaker]['segments_analyzed']
            if count > 0:
                emotions[speaker]['overall_sentiment'] /= count
                emotions[speaker]['stress_level'] = min(emotions[speaker]['stress'] / count * 100, 100)
                emotions[speaker]['confidence_level'] = min(emotions[speaker]['confidence'] / count * 100, 100)
                emotions[speaker]['engagement_level'] = min(emotions[speaker]['engagement'] / count * 100, 100)
        
        return emotions

    def calculate_meeting_quality(self, segments, emotions):
        """Meeting quality scoring algorithm"""
        if not segments:
            return {'score': 0, 'factors': {}}
        
        # Participation balance
        speaker_times = defaultdict(int)
        total_time = 0
        
        for segment in segments:
            duration = segment.get('end_time', 0) - segment.get('start_time', 0)
            speaker_times[segment['speaker']] += duration
            total_time += duration
        
        # Calculate participation balance (0-100)
        if len(speaker_times) > 1:
            participation_balance = 100 - (statistics.stdev(speaker_times.values()) / statistics.mean(speaker_times.values()) * 100)
            participation_balance = max(0, min(100, participation_balance))
        else:
            participation_balance = 50
        
        # Average sentiment (convert from -1,1 to 0,100)
        avg_sentiment = 50
        if emotions:
            sentiments = [data['overall_sentiment'] for data in emotions.values()]
            avg_sentiment = (statistics.mean(sentiments) + 1) * 50
        
        # Engagement level
        avg_engagement = 0
        if emotions:
            engagements = [data.get('engagement_level', 0) for data in emotions.values()]
            avg_engagement = statistics.mean(engagements) if engagements else 0
        
        # Overall quality score
        quality_score = (participation_balance * 0.4 + avg_sentiment * 0.3 + avg_engagement * 0.3)
        
        return {
            'score': round(quality_score, 1),
            'factors': {
                'participation_balance': round(participation_balance, 1),
                'sentiment': round(avg_sentiment, 1),
                'engagement': round(avg_engagement, 1)
            },
            'grade': self._get_quality_grade(quality_score)
        }

    def track_decisions(self, segments):
        """Automatically identify and track decisions"""
        decisions = []
        
        for segment in segments:
            text = segment['text']
            speaker = segment['speaker']
            timestamp = segment.get('start_time', 0)
            
            for pattern in self.decision_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    decisions.append({
                        'decision': match.group(1).strip(),
                        'speaker': speaker,
                        'timestamp': timestamp,
                        'confidence': 0.8,
                        'context': text[:100] + '...' if len(text) > 100 else text
                    })
        
        return decisions

    def detect_commitments(self, segments):
        """Extract promises, deadlines, and commitments"""
        commitments = []
        
        for segment in segments:
            text = segment['text']
            speaker = segment['speaker']
            timestamp = segment.get('start_time', 0)
            
            for pattern in self.commitment_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    commitment_text = match.group(1).strip()
                    deadline = match.group(2).strip() if match.lastindex > 1 else 'Not specified'
                    
                    commitments.append({
                        'commitment': commitment_text,
                        'deadline': deadline,
                        'speaker': speaker,
                        'timestamp': timestamp,
                        'priority': self._assess_commitment_priority(text),
                        'context': text[:100] + '...' if len(text) > 100 else text
                    })
        
        return commitments

    def assess_risks(self, segments):
        """Flag potential issues or concerns"""
        risks = []
        
        for segment in segments:
            text = segment['text'].lower()
            speaker = segment['speaker']
            timestamp = segment.get('start_time', 0)
            
            risk_score = sum(1 for keyword in self.risk_keywords if keyword in text)
            
            if risk_score > 0:
                # Determine risk level
                if risk_score >= 3:
                    level = 'High'
                elif risk_score >= 2:
                    level = 'Medium'
                else:
                    level = 'Low'
                
                risks.append({
                    'risk_text': segment['text'],
                    'speaker': speaker,
                    'timestamp': timestamp,
                    'level': level,
                    'keywords_found': [kw for kw in self.risk_keywords if kw in text],
                    'score': risk_score
                })
        
        return risks

    def calculate_speaker_performance(self, segments, emotions):
        """Communication effectiveness scores"""
        performance = {}
        
        for speaker in set(seg['speaker'] for seg in segments):
            speaker_segments = [seg for seg in segments if seg['speaker'] == speaker]
            
            # Speaking time
            total_time = sum(seg.get('end_time', 0) - seg.get('start_time', 0) for seg in speaker_segments)
            
            # Word count and pace
            total_words = sum(len(seg['text'].split()) for seg in speaker_segments)
            words_per_minute = (total_words / (total_time / 60)) if total_time > 0 else 0
            
            # Sentiment and emotions
            emotion_data = emotions.get(speaker, {})
            
            # Calculate performance score
            sentiment_score = (emotion_data.get('overall_sentiment', 0) + 1) * 50
            confidence_score = emotion_data.get('confidence_level', 0)
            engagement_score = emotion_data.get('engagement_level', 0)
            
            performance_score = (sentiment_score * 0.4 + confidence_score * 0.3 + engagement_score * 0.3)
            
            performance[speaker] = {
                'speaking_time': round(total_time, 1),
                'word_count': total_words,
                'words_per_minute': round(words_per_minute, 1),
                'sentiment_score': round(sentiment_score, 1),
                'confidence_level': round(confidence_score, 1),
                'engagement_level': round(engagement_score, 1),
                'performance_score': round(performance_score, 1),
                'grade': self._get_performance_grade(performance_score)
            }
        
        return performance

    def generate_executive_summary(self, analysis_data):
        """Auto-generated executive summary"""
        summary = {
            'meeting_overview': {
                'duration': analysis_data.get('total_duration', 0),
                'speakers': analysis_data.get('total_speakers', 0),
                'quality_score': analysis_data.get('meeting_quality', {}).get('score', 0)
            },
            'key_outcomes': {
                'decisions_made': len(analysis_data.get('decisions', [])),
                'commitments_identified': len(analysis_data.get('commitments', [])),
                'risks_flagged': len(analysis_data.get('risks', []))
            },
            'action_items': analysis_data.get('action_items', []),
            'top_performers': self._get_top_performers(analysis_data.get('speaker_performance', {})),
            'recommendations': self._generate_recommendations(analysis_data)
        }
        
        return summary

    def _get_quality_grade(self, score):
        """Convert quality score to letter grade"""
        if score >= 90: return 'A+'
        elif score >= 85: return 'A'
        elif score >= 80: return 'B+'
        elif score >= 75: return 'B'
        elif score >= 70: return 'C+'
        elif score >= 65: return 'C'
        else: return 'D'

    def _get_performance_grade(self, score):
        """Convert performance score to letter grade"""
        return self._get_quality_grade(score)

    def _assess_commitment_priority(self, text):
        """Assess priority level of commitment"""
        high_priority_words = ['urgent', 'asap', 'immediately', 'critical', 'important']
        if any(word in text.lower() for word in high_priority_words):
            return 'High'
        return 'Medium'

    def _get_top_performers(self, performance_data):
        """Identify top performing speakers"""
        if not performance_data:
            return []
        
        sorted_speakers = sorted(performance_data.items(), 
                               key=lambda x: x[1]['performance_score'], 
                               reverse=True)
        
        return [{'speaker': speaker, 'score': data['performance_score']} 
                for speaker, data in sorted_speakers[:3]]

    def _generate_recommendations(self, analysis_data):
        """Generate meeting improvement recommendations"""
        recommendations = []
        
        quality = analysis_data.get('meeting_quality', {})
        factors = quality.get('factors', {})
        
        if factors.get('participation_balance', 0) < 60:
            recommendations.append("Improve participation balance - some speakers dominated the conversation")
        
        if factors.get('sentiment', 0) < 60:
            recommendations.append("Address negative sentiment - consider follow-up discussions")
        
        if len(analysis_data.get('risks', [])) > 2:
            recommendations.append("Multiple risks identified - schedule risk mitigation meeting")
        
        if len(analysis_data.get('commitments', [])) == 0:
            recommendations.append("No clear commitments made - clarify next steps and ownership")
        
        return recommendations
