export type Severity = "critical" | "high" | "medium" | "low";
export type Priority = "immediate" | "urgent" | "normal" | "low";
export type RecommendationType = "maintenance" | "safety" | "operational";

export interface AlarmInput {
  variable_name: string;
  bit_number: number;
  timestamp?: string;
  additional_context?: string;
  value?: string | null;
  operator_notes?: string | null;
}

export interface Recommendation {
  type: RecommendationType;
  title: string;
  description: string;
  priority: Priority;
  estimated_duration?: string | null;
  required_skills?: string[] | null;
  resources_needed?: string[] | null;
}

export interface SafetyProcedure {
  procedure_type: string;
  description: string;
  required: boolean;
  ppe_required?: string[] | null;
  training_level?: string | null;
}

export interface MaintenanceAction {
  action: string;
  priority: Priority;
  estimated_time?: string | null;
  required_parts?: string[] | null;
  required_tools?: string[] | null;
  skill_level?: string | null;
  safety_precautions?: string[] | null;
}

export interface OperationalAdjustment {
  adjustment: string;
  rationale: string;
  expected_outcome: string;
  potential_risks?: string[] | null;
  monitoring_requirements?: string[] | null;
}

export interface AlarmAnalysis {
  alarm_id: string;
  severity: Severity;
  system: string;
  location: string;
  description: string;
  technical_details: Record<string, unknown>;
  recommendations: Recommendation[];
  safety_procedures: SafetyProcedure[];
  maintenance_actions: MaintenanceAction[];
  operational_adjustments: OperationalAdjustment[];
  timestamp: string;
  processing_time_ms: number;
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  gpu_available: boolean;
  gpu_memory_used?: number | null;
  knowledge_base_loaded: boolean;
  total_alarms_known: number;
  uptime_seconds: number;
  version: string;
}

export type Endpoint =
  | "/api/v1/analyze"
  | "/api/v1/analyze/batch"
  | "/api/v1/monitor/stream"
  | "/api/v1/system/info";
