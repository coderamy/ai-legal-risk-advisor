"""
AI Legal Risk Advisor - Gemini AI Service
Uses Google Gemini API for contract analysis
"""

import json
import logging
import re
from typing import Dict, List, Any, Optional

import google.genai as genai
from django.conf import settings

logger = logging.getLogger(__name__)


class ContractAnalysisResult:
    """Data class for contract analysis results."""
    
    def __init__(
        self,
        risk_level: str,
        financial_impact: str,
        negotiation_suggestions: List[str],
        redline_recommendations: List[str],
        compliance_checklist: List[Dict[str, Any]],
        risk_clauses: List[Dict[str, Any]],
    ):
        self.risk_level = risk_level
        self.financial_impact = financial_impact
        self.negotiation_suggestions = negotiation_suggestions
        self.redline_recommendations = redline_recommendations
        self.compliance_checklist = compliance_checklist
        self.risk_clauses = risk_clauses


class LegalAIService:
    """Service for analyzing legal contracts using Gemini AI."""
    
    def __init__(self):
        self.api_key = getattr(settings, 'GEMINI_API_KEY', None)
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the Gemini model."""
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not configured. Using fallback analysis.")
            return
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("Gemini model initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini model: {e}")
            self.model = None
    
    def is_available(self) -> bool:
        """Check if AI service is available."""
        return self.model is not None
    
    def analyze_contract(self, contract_text: str, contract_title: str = "") -> ContractAnalysisResult:
        """
        Analyze a legal contract and identify risks.
        
        Args:
            contract_text: The text content of the contract
            contract_title: Optional title of the contract
            
        Returns:
            ContractAnalysisResult with identified risks and recommendations
        """
        if self.model:
            return self._analyze_with_ai(contract_text, contract_title)
        else:
            return self._analyze_fallback(contract_text, contract_title)
    
    def _analyze_with_ai(self, contract_text: str, contract_title: str) -> ContractAnalysisResult:
        """Analyze contract using Gemini AI."""
        
        prompt = self._build_analysis_prompt(contract_text, contract_title)
        
        try:
            response = self.model.generate_content(prompt)
            analysis_text = response.text
            
            return self._parse_ai_response(analysis_text)
            
        except Exception as e:
            logger.error(f"Error during AI analysis: {e}")
            return self._analyze_fallback(contract_text, contract_title)
    
    def _build_analysis_prompt(self, contract_text: str, contract_title: str) -> str:
        """Build the prompt for contract analysis."""
        
        return f"""You are an AI Legal Risk Advisor. Analyze the following contract and identify potential risks.

Contract Title: {contract_title or 'Untitled'}

Contract Text:
{contract_text}

Provide a comprehensive analysis in JSON format with the following structure:

{{
    "risk_level": "low|medium|high",
    "financial_impact": "Description of potential financial exposure",
    "negotiation_suggestions": [
        "Suggestion 1",
        "Suggestion 2",
        "Suggestion 3"
    ],
    "redline_recommendations": [
        "Recommendation 1 - specific clause change",
        "Recommendation 2"
    ],
    "compliance_checklist": [
        {{"item": "Check item", "status": "pass|fail|warning", "notes": "Additional notes"}},
    ],
    "risk_clauses": [
        {{
            "clause_type": "risky|ambiguity|financial|termination|compliance",
            "clause_text": "The problematic clause text",
            "description": "Why this is a risk",
            "severity": "low|medium|high",
            "recommendation": "How to address this"
        }}
    ]
}}

Think defensively and protect long-term interests. Be thorough in identifying:
- Risky clauses
- Ambiguities that could lead to disputes
- Financial exposure (penalties, liabilities, indemnification)
- Termination risks (one-sided termination, short notice periods)
- Compliance gaps (missing clauses, regulatory issues)

Return ONLY valid JSON, no additional text."""
    
    def _parse_ai_response(self, response_text: str) -> ContractAnalysisResult:
        """Parse AI response into structured result."""
        
        # Extract JSON from response
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                data = json.loads(json_match.group())
            else:
                data = json.loads(response_text)
            
            return ContractAnalysisResult(
                risk_level=data.get('risk_level', 'medium'),
                financial_impact=data.get('financial_impact', 'Analysis unavailable'),
                negotiation_suggestions=data.get('negotiation_suggestions', []),
                redline_recommendations=data.get('redline_recommendations', []),
                compliance_checklist=data.get('compliance_checklist', []),
                risk_clauses=data.get('risk_clauses', []),
            )
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response: {e}")
            return self._create_error_result("Failed to parse AI analysis")
    
    def _analyze_fallback(self, contract_text: str, contract_title: str) -> ContractAnalysisResult:
        """
        Fallback analysis using rule-based approach when AI is not available.
        """
        
        risk_clauses = []
        risk_keywords = {
            'indemnification': {
                'type': 'financial',
                'severity': 'high',
                'description': 'Indemnification clause found - potential significant financial liability'
            },
            'unlimited liability': {
                'type': 'financial',
                'severity': 'high',
                'description': 'Unlimited liability exposure detected'
            },
            'liquidated damages': {
                'type': 'financial',
                'severity': 'medium',
                'description': 'Liquidated damages clause - fixed penalty regardless of actual damage'
            },
            'penalty': {
                'type': 'financial',
                'severity': 'medium',
                'description': 'Penalty clause detected - may be unenforceable'
            },
            'waive': {
                'type': 'risky',
                'severity': 'medium',
                'description': 'Waiver clause - rights may be permanently given up'
            },
            'exclusive': {
                'type': 'risky',
                'severity': 'medium',
                'description': 'Exclusivity clause - limits future options'
            },
            'sole discretion': {
                'type': 'ambiguity',
                'severity': 'medium',
                'description': 'Sole discretion language - one-sided decision making'
            },
            'without limitation': {
                'type': 'ambiguity',
                'severity': 'low',
                'description': 'Unlimited scope language - scope may be overly broad'
            },
            'terminate': {
                'type': 'termination',
                'severity': 'medium',
                'description': 'Termination clause - review notice periods and conditions'
            },
            'cancellation': {
                'type': 'termination',
                'severity': 'medium',
                'description': 'Cancellation clause - check penalties and notice requirements'
            },
            'force majeure': {
                'type': 'compliance',
                'severity': 'low',
                'description': 'Force majeure clause - review covered events'
            },
            'confidential': {
                'type': 'compliance',
                'severity': 'low',
                'description': 'Confidentiality clause - ensure adequate protection'
            },
            'non-compete': {
                'type': 'risky',
                'severity': 'high',
                'description': 'Non-compete clause - may be overly restrictive'
            },
            'assignment': {
                'type': 'risky',
                'severity': 'medium',
                'description': 'Assignment clause - check consent requirements'
            },
        }
        
        contract_lower = contract_text.lower()
        
        for keyword, info in risk_keywords.items():
            if keyword in contract_lower:
                # Find the context around the keyword
                index = contract_lower.find(keyword)
                start = max(0, index - 50)
                end = min(len(contract_text), index + len(keyword) + 50)
                clause_text = contract_text[start:end]
                
                risk_clauses.append({
                    'clause_type': info['type'],
                    'clause_text': clause_text,
                    'description': info['description'],
                    'severity': info['severity'],
                    'recommendation': self._get_recommendation(info['type'], keyword)
                })
        
        # Determine overall risk level
        high_severity_count = sum(1 for c in risk_clauses if c['severity'] == 'high')
        medium_severity_count = sum(1 for c in risk_clauses if c['severity'] == 'medium')
        
        if high_severity_count > 0:
            risk_level = 'high'
        elif medium_severity_count > 2:
            risk_level = 'high'
        elif medium_severity_count > 0:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        # Generate negotiation suggestions
        negotiation_suggestions = self._generate_negotiation_suggestions(risk_clauses)
        
        # Generate redline recommendations
        redline_recommendations = self._generate_redline_recommendations(risk_clauses)
        
        # Generate compliance checklist
        compliance_checklist = self._generate_compliance_checklist(contract_text)
        
        # Financial impact assessment
        financial_impact = self._assess_financial_impact(risk_clauses)
        
        return ContractAnalysisResult(
            risk_level=risk_level,
            financial_impact=financial_impact,
            negotiation_suggestions=negotiation_suggestions,
            redline_recommendations=redline_recommendations,
            compliance_checklist=compliance_checklist,
            risk_clauses=risk_clauses,
        )
    
    def _get_recommendation(self, clause_type: str, keyword: str) -> str:
        """Get recommendation based on clause type."""
        
        recommendations = {
            'financial': f"Review {keyword} clause carefully. Consider caps on liability and scope limitations.",
            'risky': f"Negotiate more balanced terms for {keyword} provision. Ensure mutual obligations.",
            'ambiguity': f"Seek clarification on {keyword} language. Define specific criteria and conditions.",
            'termination': f"Review notice periods and conditions. Ensure reasonable termination rights.",
            'compliance': f"Verify {keyword} meets regulatory requirements. Document compliance measures."
        }
        
        return recommendations.get(clause_type, f"Review {keyword} clause with legal counsel.")
    
    def _generate_negotiation_suggestions(self, risk_clauses: List[Dict]) -> List[str]:
        """Generate negotiation suggestions based on identified risks."""
        
        suggestions = []
        clause_types = set(c['clause_type'] for c in risk_clauses)
        
        if 'financial' in clause_types:
            suggestions.append("Negotiate liability caps to limit financial exposure")
            suggestions.append("Request carve-outs for certain types of damages")
        
        if 'termination' in clause_types:
            suggestions.append("Ensure mutual termination rights with reasonable notice periods")
            suggestions.append("Include termination for convenience clause with defined process")
        
        if 'ambiguity' in clause_types:
            suggestions.append("Define ambiguous terms with specific, measurable criteria")
            suggestions.append("Add definitions section to clarify key terms")
        
        if 'risky' in clause_types:
            suggestions.append("Request mutual obligations and symmetric terms")
            suggestions.append("Negotiate carve-outs for common industry exceptions")
        
        if 'compliance' in clause_types:
            suggestions.append("Add compliance certification requirements")
            suggestions.append("Include regulatory change notification provisions")
        
        if not suggestions:
            suggestions.append("Review standard terms for industry-specific risks")
            suggestions.append("Consider adding dispute resolution mechanism")
        
        return suggestions[:5]  # Limit to 5 suggestions
    
    def _generate_redline_recommendations(self, risk_clauses: List[Dict]) -> List[str]:
        """Generate specific redline recommendations."""
        
        recommendations = []
        
        for clause in risk_clauses:
            clause_type = clause['clause_type']
            keyword = clause.get('clause_text', '')[:30]
            
            if clause_type == 'financial':
                recommendations.append(f"Add liability cap to: '{keyword}...'")
            elif clause_type == 'termination':
                recommendations.append(f"Add reasonable notice period to: '{keyword}...'")
            elif clause_type == 'ambiguity':
                recommendations.append(f"Define specific criteria for: '{keyword}...'")
            elif clause_type == 'risky':
                recommendations.append(f"Add mutual obligation to: '{keyword}...'")
            elif clause_type == 'compliance':
                recommendations.append(f"Add compliance certification for: '{keyword}...'")
        
        return recommendations[:5]  # Limit to 5 recommendations
    
    def _generate_compliance_checklist(self, contract_text: str) -> List[Dict[str, Any]]:
        """Generate compliance checklist."""
        
        checklist = []
        contract_lower = contract_text.lower()
        
        # Check for essential clauses
        checklist.append({
            'item': 'Governing Law',
            'status': 'pass' if 'governing law' in contract_lower or 'jurisdiction' in contract_lower else 'fail',
            'notes': 'Ensure proper jurisdiction is specified'
        })
        
        checklist.append({
            'item': 'Dispute Resolution',
            'status': 'pass' if 'arbitration' in contract_lower or 'mediation' in contract_lower else 'warning',
            'notes': 'Consider adding dispute resolution mechanism'
        })
        
        checklist.append({
            'item': 'Force Majeure',
            'status': 'pass' if 'force majeure' in contract_lower else 'warning',
            'notes': 'Add force majeure clause for unforeseen events'
        })
        
        checklist.append({
            'item': 'Confidentiality',
            'status': 'pass' if 'confidential' in contract_lower else 'warning',
            'notes': 'Ensure confidentiality provisions are included'
        })
        
        checklist.append({
            'item': 'Indemnification',
            'status': 'pass' if 'indemnif' in contract_lower else 'warning',
            'notes': 'Review indemnification provisions'
        })
        
        checklist.append({
            'item': 'Limitation of Liability',
            'status': 'pass' if 'limitation of liability' in contract_lower or 'limit liability' in contract_lower else 'fail',
            'notes': 'Critical: Add limitation of liability clause'
        })
        
        checklist.append({
            'item': 'Termination Rights',
            'status': 'pass' if 'terminat' in contract_lower else 'fail',
            'notes': 'Ensure clear termination rights are specified'
        })
        
        checklist.append({
            'item': 'Assignment Clause',
            'status': 'pass' if 'assign' in contract_lower else 'warning',
            'notes': 'Add assignment clause for clarity'
        })
        
        return checklist
    
    def _assess_financial_impact(self, risk_clauses: List[Dict]) -> str:
        """Assess potential financial impact."""
        
        high_impact_clauses = [c for c in risk_clauses if c['severity'] == 'high']
        
        if len(high_impact_clauses) >= 3:
            return "HIGH: Multiple high-severity clauses detected. Potential for significant financial liability. Recommend immediate legal review."
        elif len(high_impact_clauses) >= 1:
            return "MEDIUM-HIGH: High-severity financial exposure detected. Negotiate liability caps and review indemnification provisions."
        elif any(c['clause_type'] == 'financial' for c in risk_clauses):
            return "MEDIUM: Financial exposure present. Review penalty, indemnification, and liability clauses carefully."
        else:
            return "LOW: Limited financial exposure detected. Standard risk assessment applies."
    
    def _create_error_result(self, error_message: str) -> ContractAnalysisResult:
        """Create error result."""
        
        return ContractAnalysisResult(
            risk_level='unknown',
            financial_impact=error_message,
            negotiation_suggestions=['Unable to analyze. Please try again.'],
            redline_recommendations=['Review manually with legal counsel.'],
            compliance_checklist=[],
            risk_clauses=[]
        )


# Singleton instance
ai_service = LegalAIService()
