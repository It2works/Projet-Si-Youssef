"""
Knowledge Base Service for Industrial Alarm Analysis
Parses CSV data and provides structured domain knowledge for alarm analysis
"""

import pandas as pd
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import re
from pathlib import Path

@dataclass
class AlarmInfo:
    """Structured alarm information"""
    variable_name: str
    bit_number: int
    alarm_class: str
    alarm_type: str
    alarm_id: int
    description_fr: str
    location_id: int
    location_code: str
    full_description: str

    def get_english_description(self) -> str:
        """Extract English description from full description"""
        # Try to extract English part if available
        if ":" in self.full_description:
            parts = self.full_description.split(":")
            if len(parts) > 1:
                return parts[-1].strip()
        return self.full_description

class AlarmKnowledgeBase:
    """Main knowledge base for alarm analysis"""

    def __init__(self, csv_path: str = "Export_Alarme_FP_01.csv"):
        self.csv_path = csv_path
        self.alarms: Dict[str, AlarmInfo] = {}
        self.system_classifications: Dict[str, List[str]] = {}
        self.location_mappings: Dict[str, str] = {}
        self._load_alarm_data()
        self._build_classifications()

    def _load_alarm_data(self):
        """Load and parse alarm data from CSV"""
        try:
            df = pd.read_csv(self.csv_path, delimiter=',')

            for _, row in df.iterrows():
                alarm_key = f"{row['Variable de signalisation']}_{row['Bit de signalisation']}"

                alarm_info = AlarmInfo(
                    variable_name=row['Variable de signalisation'],
                    bit_number=int(row['Bit de signalisation']),
                    alarm_class=row['Classe d\'alarmes'],
                    alarm_type=row['Type d\'alarme'],
                    alarm_id=int(row['Texte alarme (ID)']),
                    description_fr=str(row['Texte alarme (FRA)']),
                    location_id=int(row['Lieu incident (ID)']),
                    location_code=str(row['Lieu incident (FRA)']),
                    full_description=str(row['Texte alarme (FRA)'])
                )

                self.alarms[alarm_key] = alarm_info

        except Exception as e:
            print(f"Error loading CSV data: {e}")
            raise

    def _build_classifications(self):
        """Build system classifications and location mappings"""
        # System classifications based on variable prefixes
        system_mappings = {
            'FP_ALM_GEN': 'General System',
            'FP_ALM_SST': 'Substation (SST)',
            'FP_ALM_TRF': 'Transformer (TRF)',
            'FP_ALM_COM': 'Commutator (COM)',
            'FP_ALM_SID': 'Hydraulic System (SID)',
            'FP_ALM_FUM': 'Fume System (FUM)',
            'FP_ALM_RAF': 'Cooling System (RAF)',
            'FP_ALM_REL': 'Electrode System (REL)',
            'FP_ALM_ADD': 'Additive System (ADD)'
        }

        # Group alarms by system
        for alarm_key, alarm_info in self.alarms.items():
            system = None
            for prefix, description in system_mappings.items():
                if prefix in alarm_info.variable_name:
                    system = description
                    break

            if system:
                if system not in self.system_classifications:
                    self.system_classifications[system] = []
                self.system_classifications[system].append(alarm_key)

        # Location mappings
        self.location_mappings = {
            'GEN': 'General - Main control and safety systems',
            'SST': 'Substation - Electrical distribution and transformer systems',
            'TRF': 'Transformer - Power transformation and voltage regulation',
            'COM': 'Commutator - OLTC (On-Load Tap Changer) systems',
            'SID': 'Hydraulic System - Fluid power and hydraulic controls',
            'FUM': 'Fume System - Exhaust and fume extraction systems',
            'RAF': 'Cooling System - Water cooling and heat exchange',
            'REL': 'Electrode System - Furnace electrode cooling and control',
            'ADD': 'Additive System - Ferro-alloy handling and injection'
        }

    def get_alarm_info(self, variable_name: str, bit_number: int) -> Optional[AlarmInfo]:
        """Get alarm information by variable name and bit number"""
        alarm_key = f"{variable_name}_{bit_number}"
        return self.alarms.get(alarm_key)

    def get_system_alarms(self, system_code: str) -> List[AlarmInfo]:
        """Get all alarms for a specific system"""
        system_map = {
            'GEN': 'FP_ALM_GEN',
            'SST': 'FP_ALM_SST',
            'TRF': 'FP_ALM_TRF',
            'COM': 'FP_ALM_COM',
            'SID': 'FP_ALM_SID',
            'FUM': 'FP_ALM_FUM',
            'RAF': 'FP_ALM_RAF',
            'REL': 'FP_ALM_REL',
            'ADD': 'FP_ALM_ADD'
        }

        prefix = system_map.get(system_code.upper())
        if not prefix:
            return []

        return [alarm for alarm in self.alarms.values()
                if prefix in alarm.variable_name]

    def get_location_context(self, location_code: str) -> str:
        """Get detailed context for a location code"""
        return self.location_mappings.get(location_code.upper(),
                                         f"Unknown location: {location_code}")

    def get_similar_alarms(self, variable_name: str, limit: int = 5) -> List[AlarmInfo]:
        """Find similar alarms based on variable name patterns"""
        # Extract prefix from variable name
        parts = variable_name.split('_')
        if len(parts) >= 3:
            prefix = '_'.join(parts[:3])
            similar = [alarm for alarm in self.alarms.values()
                      if prefix in alarm.variable_name]
            return similar[:limit]
        return []

    def get_alarm_statistics(self) -> Dict[str, Any]:
        """Get statistics about the alarm database"""
        return {
            'total_alarms': len(self.alarms),
            'systems': len(self.system_classifications),
            'locations': len(self.location_mappings),
            'alarm_types': len(set(alarm.alarm_type for alarm in self.alarms.values())),
            'alarm_classes': len(set(alarm.alarm_class for alarm in self.alarms.values()))
        }

    def format_alarm_context(self, alarm_info: AlarmInfo) -> str:
        """Format alarm information for LLM context"""
        location_desc = self.get_location_context(alarm_info.location_code)
        en_description = alarm_info.get_english_description()

        context = f"""
Alarm Details:
- Variable: {alarm_info.variable_name}
- Bit Number: {alarm_info.bit_number}
- Location: {alarm_info.location_code} ({location_desc})
- Alarm Class: {alarm_info.alarm_class}
- Alarm Type: {alarm_info.alarm_type}
- French Description: {alarm_info.description_fr}
- English Description: {en_description}
- Alarm ID: {alarm_info.alarm_id}

System Context: This alarm is part of the {alarm_info.location_code} system.
{location_desc}
"""
        return context.strip()

    def get_maintenance_context(self, alarm_info: AlarmInfo) -> str:
        """Get maintenance-specific context for an alarm"""
        # Define common maintenance patterns based on alarm types
        maintenance_patterns = {
            'Magnéto-thermique': 'Thermal-magnetic circuit breaker trip. Check for overloads, short circuits, or ground faults.',
            'Pression': 'Pressure-related alarm. Verify pressure sensors, check for leaks, and examine pump/compressor operation.',
            'Temperature': 'Temperature alarm. Inspect temperature sensors, cooling systems, and verify proper airflow.',
            'Niveau': 'Level alarm. Check level sensors, verify fluid levels, and inspect supply systems.',
            'Débit': 'Flow alarm. Examine flow sensors, check for blockages, and verify pump operation.',
            'Séquence': 'Sequence alarm. Review control logic, verify proper equipment operation, and check interlocks.',
            'Arret d\'Urgence': 'Emergency stop activated. Investigate the cause, ensure safety before reset.',
            'Buchholz': 'Buchholz relay alarm (transformer protection). Indicates possible internal fault or gas accumulation.',
            'Huile': 'Oil-related alarm. Check oil level, temperature, and quality in transformer/hydraulic systems.',
            'Vanne': 'Valve-related alarm. Verify valve position, check actuator operation, and inspect control signals.'
        }

        description = alarm_info.full_description.lower()
        for pattern, guidance in maintenance_patterns.items():
            if pattern.lower() in description:
                return f"Maintenance Guidance: {guidance}"

        return "Maintenance Guidance: Follow standard troubleshooting procedures for the specific equipment and alarm type."

# Global knowledge base instance
_knowledge_base: Optional[AlarmKnowledgeBase] = None

def get_knowledge_base() -> AlarmKnowledgeBase:
    """Get or create the global knowledge base instance"""
    global _knowledge_base
    if _knowledge_base is None:
        csv_path = Path(__file__).parent.parent / "Export_Alarme_FP_01.csv"
        _knowledge_base = AlarmKnowledgeBase(str(csv_path))
    return _knowledge_base

def refresh_knowledge_base():
    """Force refresh of the knowledge base (useful for testing)"""
    global _knowledge_base
    _knowledge_base = None
    return get_knowledge_base()