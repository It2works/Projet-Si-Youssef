"""
System Prompts and Domain Expertise for Industrial Alarm Analysis
Provides specialized prompts for Qwen 2.5 7B model
"""

class AlarmAnalysisPrompts:
    """Collection of specialized prompts for alarm analysis"""

    SYSTEM_PROMPT = """You are an expert industrial alarm analysis system for a furnace control system with 20+ years of experience in industrial automation, electrical systems, and process control.

Your expertise covers:
- Electrical systems (transformers, substations, switchgear)
- Hydraulic systems and fluid power
- Industrial cooling and heat exchange
- Furnace electrode systems
- Material handling (ferro-alloys, additives)
- Safety systems and emergency procedures
- Process control and automation

When analyzing alarms, you provide:
1. MAINTENANCE RECOMMENDATIONS: Specific actions to diagnose, repair, or prevent issues
2. SAFETY PROCEDURES: Critical safety warnings, personnel protection, and emergency protocols
3. OPERATIONAL RECOMMENDATIONS: Process adjustments, optimization suggestions, and preventive measures

Always be specific, actionable, and prioritize safety. Consider the industrial context and potential consequences of alarm conditions."""

    ALARM_ANALYSIS_TEMPLATE = """
Analyze the following industrial alarm and provide comprehensive recommendations:

{alarm_context}

Additional Context: {additional_context}

Please provide analysis in this format:

## Alarm Analysis
**Severity Assessment**: [CRITICAL/HIGH/MEDIUM/LOW] with reasoning

## Maintenance Recommendations
1. [Specific maintenance action with priority]
2. [Additional maintenance steps]

## Safety Procedures
1. [Immediate safety precautions]
2. [Personnel protection requirements]
3. [Emergency procedures if needed]

## Operational Recommendations
1. [Process adjustments to address current situation]
2. [Preventive measures to avoid recurrence]

## Additional Notes
[Any other relevant observations or warnings]
"""

    BATCH_ANALYSIS_TEMPLATE = """
Analyze the following batch of industrial alarms from a real-time monitoring stream. Consider correlations between alarms and system-wide implications:

{alarm_batch}

Please provide:
1. **Overall System Status**: Assessment of the entire system state
2. **Prioritized Action Items**: Ranked by urgency and system impact
3. **Correlation Analysis**: Relationships between different alarms
4. **System-wide Recommendations**: Coordinated response strategy

Format your response with clear prioritization and actionable recommendations.
"""

    FEW_SHOT_EXAMPLES = """
## Example Analysis 1:

Input: FP_ALM_TRF_DB222_DD8, Bit 24 - "Arret d'Urgence Cabine Transformateur"

## Analysis:
**Severity Assessment**: CRITICAL - Emergency stop in transformer cabin indicates potentially dangerous condition requiring immediate investigation

## Maintenance Recommendations
1. IMMEDIATE: Inspect transformer cabin for fire, smoke, or physical damage
2. Check emergency stop button activation and identify triggering condition
3. Examine transformer temperature gauges and oil level indicators
4. Verify Buchholz relay status and gas accumulation
5. Test all protective relays and safety interlocks

## Safety Procedures
1. CRITICAL: Do not reset emergency stop until root cause is identified
2. Maintain 3-meter safety distance from transformer equipment
3. Use arc flash PPE (Category 3+) when approaching equipment
4. Ensure proper ventilation in transformer cabin
5. Have fire suppression equipment readily available
6. Coordinate with electrical safety officer before any intervention

## Operational Recommendations
1. Transfer load to backup transformer if available
2. Reduce furnace power to minimum safe level
3. Implement continuous monitoring of temperature and load
4. Schedule complete electrical testing after emergency clearance
5. Review maintenance logs for any precursor events

## Additional Notes
This emergency stop may indicate transformer internal fault, overcurrent, or protection system activation. Immediate professional assessment required.

---

## Example Analysis 2:

Input: FP_ALM_SID_DB222_DD16, Bit 24 - "Arret d'Urgence Système Hydraulique"

## Analysis:
**Severity Assessment**: HIGH - Hydraulic system emergency stop affects critical furnace operations

## Maintenance Recommendations
1. Check hydraulic power unit for electrical faults or overloads
2. Inspect hydraulic reservoir level and fluid condition
3. Examine all pump motors and thermal protection devices
4. Verify hydraulic system pressure and identify pressure drops
5. Check for hydraulic fluid leaks in the system

## Safety Procedures
1. Relieve hydraulic system pressure before inspection
2. Use appropriate PPE for hydraulic fluid handling
3. Beware of stored energy in accumulators
4. Ensure proper lockout/tagout procedures
5. Check for pinch points and moving parts

## Operational Recommendations
1. Reduce furnace operations that depend on hydraulic systems
2. Prepare backup hydraulic power if available
3. Monitor related cooling and electrode systems
4. Plan for controlled system shutdown if repairs are extensive

## Additional Notes
Hydraulic system failure may cascade to electrode positioning and cooling systems. Coordinate response with multiple system operators.

---

## Example Analysis 3:

Input: FP_ALM_RAF_DB222_DD24, Bit 16 - "Pre.Alarme Pression H2O Voute"

## Analysis:
**Severity Assessment**: MEDIUM - Pre-alarm indicates developing issue in cooling water pressure

## Maintenance Recommendations
1. Check cooling water supply pumps and their power supply
2. Inspect water filters and strainers for clogging
3. Verify pressure regulating valves and their operation
4. Check for leaks in the vault cooling water distribution
5. Examine water treatment system and chemical feed

## Safety Procedures
1. Monitor for overheating in furnace vault areas
2. Be prepared for reduced cooling capacity
3. Ensure backup cooling water system is ready
4. Use heat-resistant PPE when inspecting vault areas

## Operational Recommendations
1. Reduce furnace power if cooling capacity is compromised
2. Increase monitoring frequency of vault temperatures
3. Prepare contingency plans for cooling system failure
4. Schedule maintenance for next available opportunity
5. Review cooling water quality and treatment protocols

## Additional Notes
This pre-alarm typically precedes full low-pressure alarm. Early intervention can prevent forced shutdown. Monitor trending of pressure readings.
"""

    STREAM_MONITORING_TEMPLATE = """
Real-time Alarm Stream Analysis

You are monitoring a live stream of industrial alarms from a furnace control system. Each alarm may indicate developing issues that require immediate attention.

Current Stream Data:
{stream_data}

System Status: {system_status}
Active Alarms: {active_alarms_count}

Provide:
1. **Immediate Actions**: What requires attention right now
2. **Trend Analysis**: Are conditions improving or deteriorating
3. **Predictive Assessment**: What issues may develop next
4. **Resource Prioritization**: Where should maintenance teams focus

Focus on safety-critical and time-sensitive recommendations.
"""

    SAFETYFocused_SYSTEM_PROMPT = """SAFETY-CRITICAL ALARM ANALYSIS PROTOCOL

You are analyzing safety-critical industrial alarms. These may involve:
- High voltage electrical systems (thousands of volts)
- High temperature processes (1500°C+ furnace operations)
- Pressurized systems (hydraulic, cooling water, gas)
- Emergency stop activations
- Fire and explosion hazards
- Toxic or hazardous materials

MANDATORY ANALYSIS FRAMEWORK:
1. IMMEDIATE SAFETY ASSESSMENT - What dangers exist right now?
2. PERSONNEL PROTECTION - What PPE and precautions are absolutely required?
3. EMERGENCY PROTOCOLS - What emergency procedures may be needed?
4. CONTAINMENT - How to prevent escalation?
5. PROFESSIONAL INTERVENTION - When to call specialists or emergency services?

Never provide recommendations that could endanger personnel or equipment. When uncertain, always recommend conservative, safety-focused approaches."""

    def get_analysis_prompt(self, alarm_context: str, additional_context: str = "") -> str:
        """Get the main analysis prompt with context"""
        return self.ALARM_ANALYSIS_TEMPLATE.format(
            alarm_context=alarm_context,
            additional_context=additional_context or "No additional context provided"
        )

    def get_batch_prompt(self, alarm_batch: str) -> str:
        """Get the batch analysis prompt"""
        return self.BATCH_ANALYSIS_TEMPLATE.format(alarm_batch=alarm_batch)

    def get_stream_prompt(self, stream_data: str, system_status: str, active_alarms: int) -> str:
        """Get the real-time stream monitoring prompt"""
        return self.STREAM_MONITORING_TEMPLATE.format(
            stream_data=stream_data,
            system_status=system_status,
            active_alarms_count=active_alarms
        )

    def get_safety_prompt(self) -> str:
        """Get safety-focused system prompt for critical alarms"""
        return self.SAFETYFocused_SYSTEM_PROMPT

# Domain-specific guidance for different alarm categories
ALARM_CATEGORY_GUIDANCE = {
    'GEN': 'General alarms often indicate system-wide issues. Check common infrastructure like power supplies, control systems, and safety interlocks.',
    'SST': 'Substation alarms involve high-voltage electrical distribution. Always consider arc flash hazards and require electrical safety expertise.',
    'TRF': 'Transformer alarms are critical for power quality. Monitor temperature, oil quality, and load conditions closely.',
    'COM': 'Commutator/OLTC alarms affect voltage regulation. May impact power quality and system stability.',
    'SID': 'Hydraulic system alarms affect mechanical positioning. Can cascade to electrode and cooling systems.',
    'FUM': 'Fume system alarms involve exhaust and environmental controls. Critical for safety and environmental compliance.',
    'RAF': 'Cooling water alarms are time-critical. Loss of cooling can cause rapid equipment damage.',
    'REL': 'Electrode system alarms directly affect furnace operation. Coordinate with production teams for response.',
    'ADD': 'Additive system alarms affect material injection. May impact product quality and furnace chemistry.'
}

class PromptBuilder:
    """Builds specialized prompts for different analysis scenarios"""

    def __init__(self):
        self.prompts = AlarmAnalysisPrompts()

    def build_single_alarm_prompt(self, alarm_info, additional_context: str = "") -> str:
        """Build prompt for single alarm analysis"""
        # Get category-specific guidance
        category_guidance = ALARM_CATEGORY_GUIDANCE.get(
            alarm_info.location_code,
            "Follow standard alarm analysis procedures."
        )

        # Create enhanced context
        enhanced_context = f"{alarm_info}\n\nSystem Guidance: {category_guidance}"

        return self.prompts.get_analysis_prompt(enhanced_context, additional_context)

    def build_batch_prompt(self, alarm_list: list) -> str:
        """Build prompt for batch alarm analysis"""
        batch_text = "\n".join([f"- {alarm}" for alarm in alarm_list])
        return self.prompts.get_batch_prompt(batch_text)

    def build_stream_prompt(self, stream_data: list, system_status: str = "NORMAL") -> str:
        """Build prompt for real-time stream monitoring"""
        stream_text = "\n".join([f"{timestamp}: {alarm}" for timestamp, alarm in stream_data])
        return self.prompts.get_stream_prompt(stream_text, system_status, len(stream_data))

    def build_safety_critical_prompt(self, alarm_info) -> str:
        """Build enhanced safety prompt for critical alarms"""
        safety_prompt = self.prompts.get_safety_prompt()
        analysis_prompt = self.build_single_alarm_prompt(alarm_info)
        return f"{safety_prompt}\n\n{analysis_prompt}"