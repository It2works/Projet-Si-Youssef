"""
Alarm Analyzer Service
Core business logic for analyzing industrial alarms and generating recommendations
"""

import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import re

from api.models import (
    AlarmInput, AlarmAnalysis, Recommendation, SafetyProcedure,
    MaintenanceAction, OperationalAdjustment, AlarmSeverity,
    RecommendationType, PriorityLevel
)
from services.knowledge_base import get_knowledge_base, AlarmKnowledgeBase
from services.ollama_service import get_ollama_service, OllamaLLMService
from prompts.system_prompts import PromptBuilder, AlarmAnalysisPrompts

class AlarmAnalyzer:
    """Main alarm analyzer service using Ollama"""

    def __init__(self):
        self.knowledge_base = get_knowledge_base()
        self.llm_service = get_ollama_service()
        self.prompt_builder = PromptBuilder()
        self.logger = logging.getLogger(__name__)

    def analyze_single_alarm(self, alarm_input: AlarmInput) -> AlarmAnalysis:
        """
        Analyze a single alarm and generate comprehensive recommendations

        Args:
            alarm_input: Alarm input data

        Returns:
            Complete alarm analysis with recommendations
        """
        start_time = datetime.now()

        try:
            # Get alarm information from knowledge base
            alarm_info = self.knowledge_base.get_alarm_info(
                alarm_input.variable_name,
                alarm_input.bit_number
            )

            if not alarm_info:
                self.logger.warning(f"No alarm info found for {alarm_input.variable_name}_{alarm_input.bit_number}")
                return self._create_unknown_alarm_analysis(alarm_input)

            # Format context for LLM
            alarm_context = self.knowledge_base.format_alarm_context(alarm_info)

            # Build prompt with additional context
            additional_context = alarm_input.additional_context or ""
            if alarm_input.operator_notes:
                additional_context += f"\nOperator Notes: {alarm_input.operator_notes}"
            if alarm_input.value:
                additional_context += f"\nCurrent Value: {alarm_input.value}"

            # Determine if safety-critical alarm
            is_safety_critical = self._is_safety_critical(alarm_info)
            if is_safety_critical:
                prompt = self.prompt_builder.build_safety_critical_prompt(alarm_info)
            else:
                prompt = self.prompt_builder.build_single_alarm_prompt(
                    alarm_info, additional_context
                )

            # Generate LLM response
            llm_response = self.llm_service.generate_response(
                prompt,
                max_tokens=2048,
                temperature=0.7
            )

            # Parse LLM response into structured format
            analysis = self._parse_llm_response(
                llm_response, alarm_info, alarm_input, start_time
            )

            return analysis

        except Exception as e:
            self.logger.error(f"Error analyzing alarm: {e}")
            return self._create_error_analysis(alarm_input, str(e))

    def analyze_batch_alarms(self, alarm_batch: List[AlarmInput]) -> Dict[str, Any]:
        """
        Analyze multiple alarms and provide batch analysis

        Args:
            alarm_batch: List of alarms to analyze

        Returns:
            Batch analysis results with correlations
        """
        start_time = datetime.now()

        try:
            # Analyze each alarm individually
            individual_analyses = []
            for alarm in alarm_batch:
                analysis = self.analyze_single_alarm(alarm)
                individual_analyses.append(analysis)

            # Create batch analysis prompt
            alarm_descriptions = [
                f"{alarm.variable_name} (Bit {alarm.bit_number}): {alarm.additional_context}"
                for alarm in alarm_batch
            ]
            batch_prompt = self.prompt_builder.build_batch_prompt(alarm_descriptions)

            # Generate batch analysis
            batch_response = self.llm_service.generate_response(
                batch_prompt,
                max_tokens=2048,
                temperature=0.7
            )

            # Parse batch response
            batch_result = self._parse_batch_response(
                batch_response, individual_analyses, start_time
            )

            return batch_result

        except Exception as e:
            self.logger.error(f"Error in batch analysis: {e}")
            return {
                "error": str(e),
                "individual_analyses": individual_analyses if individual_analyses else []
            }

    def analyze_stream_alarm(self, stream_alarm: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze alarm from real-time stream

        Args:
            stream_alarm: Stream alarm data

        Returns:
            Stream analysis response
        """
        try:
            # Convert stream alarm to AlarmInput
            alarm_input = AlarmInput(
                variable_name=stream_alarm['variable_name'],
                bit_number=stream_alarm['bit_number'],
                timestamp=datetime.fromisoformat(stream_alarm['timestamp']),
                value=stream_alarm.get('value')
            )

            # Analyze the alarm
            analysis = self.analyze_single_alarm(alarm_input)

            # Add stream-specific analysis
            stream_response = {
                "stream_analysis": {
                    "requires_immediate_attention": analysis.severity in [AlarmSeverity.CRITICAL, AlarmSeverity.HIGH],
                    "trend_analysis": self._analyze_trends(stream_alarm),
                    "predictive_assessment": self._predict_developments(analysis)
                },
                "alarm_analysis": analysis.dict(),
                "timestamp": datetime.now().isoformat()
            }

            return stream_response

        except Exception as e:
            self.logger.error(f"Error in stream analysis: {e}")
            return {"error": str(e)}

    def _is_safety_critical(self, alarm_info) -> bool:
        """Determine if alarm is safety-critical"""
        safety_keywords = [
            'Arret d\'Urgence', 'Emergency', 'Fire', 'Explosion',
            'Buchholz', 'High Temperature', 'Overpressure', 'Gas'
        ]

        description_lower = alarm_info.full_description.lower()
        return any(keyword.lower() in description_lower for keyword in safety_keywords)

    def _parse_llm_response(self,
                           llm_response: str,
                           alarm_info,
                           alarm_input: AlarmInput,
                           start_time: datetime) -> AlarmAnalysis:
        """Parse LLM response into structured alarm analysis"""

        # Extract severity
        severity = self._extract_severity(llm_response)

        # Extract recommendations
        recommendations = self._extract_recommendations(llm_response)

        # Extract safety procedures
        safety_procedures = self._extract_safety_procedures(llm_response)

        # Extract maintenance actions
        maintenance_actions = self._extract_maintenance_actions(llm_response)

        # Extract operational adjustments
        operational_adjustments = self._extract_operational_adjustments(llm_response)

        # Calculate processing time
        processing_time = int((datetime.now() - start_time).total_seconds() * 1000)

        # Create alarm analysis
        analysis = AlarmAnalysis(
            alarm_id=f"{alarm_info.variable_name}_{alarm_info.bit_number}",
            severity=severity,
            system=alarm_info.location_code,
            location=self.knowledge_base.get_location_context(alarm_info.location_code),
            description=alarm_info.get_english_description(),
            technical_details={
                "variable_name": alarm_info.variable_name,
                "bit_number": alarm_info.bit_number,
                "alarm_class": alarm_info.alarm_class,
                "alarm_type": alarm_info.alarm_type,
                "alarm_id": alarm_info.alarm_id,
                "french_description": alarm_info.description_fr
            },
            recommendations=recommendations,
            safety_procedures=safety_procedures,
            maintenance_actions=maintenance_actions,
            operational_adjustments=operational_adjustments,
            timestamp=alarm_input.timestamp or datetime.now(),
            processing_time_ms=processing_time
        )

        return analysis

    def _extract_severity(self, response: str) -> AlarmSeverity:
        """Extract severity from LLM response"""
        response_upper = response.upper()

        if 'CRITICAL' in response_upper or 'IMMEDIATE' in response_upper:
            return AlarmSeverity.CRITICAL
        elif 'HIGH' in response_upper or 'URGENT' in response_upper:
            return AlarmSeverity.HIGH
        elif 'MEDIUM' in response_upper or 'MODERATE' in response_upper:
            return AlarmSeverity.MEDIUM
        else:
            return AlarmSeverity.LOW

    def _extract_recommendations(self, response: str) -> List[Recommendation]:
        """Extract recommendations from LLM response"""
        recommendations = []

        # Look for recommendation sections
        sections = re.split(r'##|\n\n', response)

        for section in sections:
            if 'recommendation' in section.lower():
                lines = section.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and (line.startswith('-') or line.startswith('*') or line[0].isdigit()):
                        # Extract recommendation details
                        rec_text = re.sub(r'^[\-\*\d+\.\)]+\s*', '', line).strip()
                        if rec_text and len(rec_text) > 10:
                            # Determine type and priority
                            rec_type = self._determine_recommendation_type(rec_text)
                            priority = self._determine_priority(rec_text)

                            recommendations.append(Recommendation(
                                type=rec_type,
                                title=rec_text[:50] + "..." if len(rec_text) > 50 else rec_text,
                                description=rec_text,
                                priority=priority
                            ))

        return recommendations[:5] if recommendations else self._create_default_recommendations()

    def _extract_safety_procedures(self, response: str) -> List[SafetyProcedure]:
        """Extract safety procedures from LLM response"""
        safety_procedures = []

        safety_section = None
        sections = re.split(r'##|\n\n', response)

        for section in sections:
            if 'safety' in section.lower():
                safety_section = section
                break

        if safety_section:
            lines = safety_section.split('\n')
            for line in lines:
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('*') or line[0].isdigit()):
                    proc_text = re.sub(r'^[\-\*\d+\.\)]+\s*', '', line).strip()
                    if proc_text and len(proc_text) > 5:
                        safety_procedures.append(SafetyProcedure(
                            procedure_type="Precaution",
                            description=proc_text,
                            required=self._is_required_safety(proc_text)
                        ))

        return safety_procedures if safety_procedures else self._create_default_safety()

    def _extract_maintenance_actions(self, response: str) -> List[MaintenanceAction]:
        """Extract maintenance actions from LLM response"""
        maintenance_actions = []

        maintenance_section = None
        sections = re.split(r'##|\n\n', response)

        for section in sections:
            if 'maintenance' in section.lower():
                maintenance_section = section
                break

        if maintenance_section:
            lines = maintenance_section.split('\n')
            for line in lines:
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('*') or line[0].isdigit()):
                    action_text = re.sub(r'^[\-\*\d+\.\)]+\s*', '', line).strip()
                    if action_text and len(action_text) > 5:
                        priority = self._determine_priority(action_text)
                        maintenance_actions.append(MaintenanceAction(
                            action=action_text,
                            priority=priority,
                            estimated_time=self._estimate_time(action_text)
                        ))

        return maintenance_actions if maintenance_actions else self._create_default_maintenance()

    def _extract_operational_adjustments(self, response: str) -> List[OperationalAdjustment]:
        """Extract operational adjustments from LLM response"""
        operational_adjustments = []

        operational_section = None
        sections = re.split(r'##|\n\n', response)

        for section in sections:
            if 'operational' in section.lower():
                operational_section = section
                break

        if operational_section:
            lines = operational_section.split('\n')
            for line in lines:
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('*') or line[0].isdigit()):
                    adj_text = re.sub(r'^[\-\*\d+\.\)]+\s*', '', line).strip()
                    if adj_text and len(adj_text) > 5:
                        operational_adjustments.append(OperationalAdjustment(
                            adjustment=adj_text,
                            rationale="Based on alarm analysis",
                            expected_outcome="Improved system stability"
                        ))

        return operational_adjustments if operational_adjustments else self._create_default_operational()

    def _determine_recommendation_type(self, text: str) -> RecommendationType:
        """Determine recommendation type from text"""
        text_lower = text.lower()

        if any(word in text_lower for word in ['repair', 'replace', 'inspect', 'check', 'maintenance']):
            return RecommendationType.MAINTENANCE
        elif any(word in text_lower for word in ['safety', 'protect', 'hazard', 'emergency', 'ppe']):
            return RecommendationType.SAFETY
        else:
            return RecommendationType.OPERATIONAL

    def _determine_priority(self, text: str) -> PriorityLevel:
        """Determine priority from text"""
        text_lower = text.lower()

        if any(word in text_lower for word in ['immediate', 'urgent', 'critical', 'emergency']):
            return PriorityLevel.IMMEDIATE
        elif any(word in text_lower for word in ['important', 'significant', 'priority']):
            return PriorityLevel.URGENT
        elif any(word in text_lower for word in ['normal', 'routine', 'regular']):
            return PriorityLevel.NORMAL
        else:
            return PriorityLevel.LOW

    def _is_required_safety(self, text: str) -> bool:
        """Determine if safety procedure is required"""
        required_keywords = ['required', 'must', 'mandatory', 'critical', 'never']
        return any(keyword in text.lower() for keyword in required_keywords)

    def _estimate_time(self, text: str) -> Optional[str]:
        """Estimate time required for action"""
        if 'quick' in text.lower() or 'simple' in text.lower():
            return "15-30 minutes"
        elif 'complex' in text.lower() or 'thorough' in text.lower():
            return "2-4 hours"
        elif 'immediate' in text.lower():
            return "Immediate"
        else:
            return "1-2 hours"

    def _analyze_trends(self, stream_alarm: Dict[str, Any]) -> str:
        """Analyze trends in alarm data"""
        # Placeholder for trend analysis
        return "Monitoring for patterns and frequency changes"

    def _predict_developments(self, analysis: AlarmAnalysis) -> str:
        """Predict potential developments based on analysis"""
        if analysis.severity == AlarmSeverity.CRITICAL:
            return "High risk of system escalation if not addressed immediately"
        elif analysis.severity == AlarmSeverity.HIGH:
            return "Potential for cascade effects to related systems"
        else:
            return "Monitor for changes in alarm frequency or severity"

    def _parse_batch_response(self, response: str, analyses: List[AlarmAnalysis], start_time: datetime) -> Dict[str, Any]:
        """Parse batch analysis response"""
        return {
            "batch_id": f"batch_{start_time.strftime('%Y%m%d_%H%M%S')}",
            "total_alarms": len(analyses),
            "system_status": "DEGRADED" if any(a.severity == AlarmSeverity.CRITICAL for a in analyses) else "ATTENTION",
            "overall_severity": max(a.severity for a in analyses),
            "prioritized_actions": [
                {
                    "priority": "immediate" if a.severity == AlarmSeverity.CRITICAL else "normal",
                    "alarm_id": a.alarm_id,
                    "actions": [rec.description for rec in a.recommendations[:3]]
                }
                for a in analyses
            ],
            "correlations": [
                {
                    "correlation_type": "same_system",
                    "alarms": [a.alarm_id for a in analyses if a.system == analyses[0].system]
                }
            ] if len(analyses) > 1 else [],
            "individual_analyses": [a.dict() for a in analyses],
            "recommendations_summary": response,
            "timestamp": datetime.now().isoformat(),
            "processing_time_ms": int((datetime.now() - start_time).total_seconds() * 1000)
        }

    def _create_unknown_alarm_analysis(self, alarm_input: AlarmInput) -> AlarmAnalysis:
        """Create analysis for unknown alarm"""
        return AlarmAnalysis(
            alarm_id=f"{alarm_input.variable_name}_{alarm_input.bit_number}",
            severity=AlarmSeverity.MEDIUM,
            system="UNKNOWN",
            location="Unknown location",
            description=f"Unknown alarm: {alarm_input.variable_name} bit {alarm_input.bit_number}",
            technical_details={"error": "Alarm not found in knowledge base"},
            recommendations=self._create_default_recommendations(),
            safety_procedures=self._create_default_safety(),
            maintenance_actions=self._create_default_maintenance(),
            operational_adjustments=self._create_default_operational(),
            timestamp=alarm_input.timestamp or datetime.now(),
            processing_time_ms=0
        )

    def _create_error_analysis(self, alarm_input: AlarmInput, error: str) -> AlarmAnalysis:
        """Create analysis for error condition"""
        return AlarmAnalysis(
            alarm_id=f"{alarm_input.variable_name}_{alarm_input.bit_number}",
            severity=AlarmSeverity.MEDIUM,
            system="ERROR",
            location="Error in analysis",
            description=f"Error analyzing alarm: {error}",
            technical_details={"error": error},
            recommendations=[],
            safety_procedures=[],
            maintenance_actions=[],
            operational_adjustments=[],
            timestamp=alarm_input.timestamp or datetime.now(),
            processing_time_ms=0
        )

    def _create_default_recommendations(self) -> List[Recommendation]:
        """Create default recommendations"""
        return [
            Recommendation(
                type=RecommendationType.OPERATIONAL,
                title="Monitor alarm conditions",
                description="Continue monitoring alarm conditions and system parameters",
                priority=PriorityLevel.NORMAL
            )
        ]

    def _create_default_safety(self) -> List[SafetyProcedure]:
        """Create default safety procedures"""
        return [
            SafetyProcedure(
                procedure_type="General Safety",
                description="Follow standard safety procedures for industrial equipment",
                required=True
            )
        ]

    def _create_default_maintenance(self) -> List[MaintenanceAction]:
        """Create default maintenance actions"""
        return [
            MaintenanceAction(
                action="Inspect affected equipment",
                priority=PriorityLevel.NORMAL,
                estimated_time="30 minutes"
            )
        ]

    def _create_default_operational(self) -> List[OperationalAdjustment]:
        """Create default operational adjustments"""
        return [
            OperationalAdjustment(
                adjustment="Monitor system parameters",
                rationale="Ensure continued safe operation",
                expected_outcome="Early detection of any developing issues"
            )
        ]

# Global analyzer instance
_alarm_analyzer: Optional[AlarmAnalyzer] = None

def get_alarm_analyzer() -> AlarmAnalyzer:
    """Get or create the global alarm analyzer instance"""
    global _alarm_analyzer
    if _alarm_analyzer is None:
        _alarm_analyzer = AlarmAnalyzer()
    return _alarm_analyzer