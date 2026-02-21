export interface RiskClause {
  clause_type: string;
  clause_text: string;
  description: string;
  severity: string;
  recommendation: string;
}

export interface ComplianceItem {
  item: string;
  status: 'pass' | 'fail' | 'warning';
  notes: string;
}

export interface ContractAnalysisResult {
  analysis_id: number;
  risk_level: string;
  financial_impact: string;
  negotiation_suggestions: string[];
  redline_recommendations: string[];
  compliance_checklist: ComplianceItem[];
  risk_clauses: RiskClause[];
}

export interface ServiceStatus {
  status: string;
  message: string;
  gemini_enabled: boolean;
  database_connected: boolean;
}

export type RiskLevel = 'low' | 'medium' | 'high';

export interface ContractAnalysisRequest {
  contract_title?: string;
  contract_text: string;
}
