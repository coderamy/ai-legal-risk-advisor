"""
API Views for Legal Risk Advisor
"""

import logging

from django.db import connection
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .ai_service import ai_service
from .models import ContractAnalysis, RiskClause
from .serializers import (
    ContractAnalyzeRequestSerializer,
    ContractAnalysisSerializer,
    StatusResponseSerializer,
)

logger = logging.getLogger(__name__)


@api_view(['POST'])
def analyze_contract(request):
    """
    Analyze a legal contract and identify risks.
    
    POST /api/contracts/analyze
    
    Request body:
    {
        "contract_title": "Optional title",
        "contract_text": "The contract text to analyze"
    }
    """
    serializer = ContractAnalyzeRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {'error': 'Validation failed', 'details': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    contract_title = serializer.validated_data.get('contract_title', '')
    contract_text = serializer.validated_data['contract_text']
    
    logger.info(f"Analyzing contract: {contract_title or 'Untitled'}")
    
    # Analyze contract using AI service
    analysis_result = ai_service.analyze_contract(contract_text, contract_title)
    
    # Save analysis to database
    try:
        contract_analysis = ContractAnalysis.objects.create(
            contract_title=contract_title,
            contract_text=contract_text[:10000],  # Limit text stored
            risk_level=analysis_result.risk_level,
            financial_impact=analysis_result.financial_impact,
            negotiation_suggestions=analysis_result.negotiation_suggestions,
            redline_recommendations=analysis_result.redline_recommendations,
            compliance_checklist=analysis_result.compliance_checklist,
            raw_analysis=str(analysis_result.risk_clauses),
        )
        
        # Save risk clauses
        for clause_data in analysis_result.risk_clauses:
            RiskClause.objects.create(
                analysis=contract_analysis,
                clause_type=clause_data.get('clause_type', 'risky'),
                clause_text=clause_data.get('clause_text', ''),
                description=clause_data.get('description', ''),
                severity=clause_data.get('severity', 'medium'),
                recommendation=clause_data.get('recommendation', ''),
            )
        
        logger.info(f"Contract analysis saved with ID: {contract_analysis.id}")
        
    except Exception as e:
        logger.error(f"Failed to save analysis: {e}")
        # Continue even if save fails - still return results
    
    # Build response
    response_data = {
        'analysis_id': contract_analysis.id if 'contract_analysis' in locals() else None,
        'risk_level': analysis_result.risk_level,
        'financial_impact': analysis_result.financial_impact,
        'negotiation_suggestions': analysis_result.negotiation_suggestions,
        'redline_recommendations': analysis_result.redline_recommendations,
        'compliance_checklist': analysis_result.compliance_checklist,
        'risk_clauses': [
            {
                'clause_type': c.get('clause_type', ''),
                'clause_text': c.get('clause_text', ''),
                'description': c.get('description', ''),
                'severity': c.get('severity', ''),
                'recommendation': c.get('recommendation', ''),
            }
            for c in analysis_result.risk_clauses
        ],
    }
    
    return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET'])
def service_status(request):
    """
    Get the service status.
    
    GET /api/contracts/status
    """
    # Check database connection
    database_connected = False
    try:
        connection.ensure_connection()
        database_connected = True
    except Exception:
        logger.error("Database connection failed")
    
    # Check AI service
    gemini_enabled = ai_service.is_available()
    
    response_data = {
        'status': 'operational' if database_connected else 'degraded',
        'message': 'AI Legal Risk Advisor is running',
        'gemini_enabled': gemini_enabled,
        'database_connected': database_connected,
    }
    
    return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET'])
def analysis_history(request):
    """
    Get contract analysis history.
    
    GET /api/contracts/history
    """
    try:
        analyses = ContractAnalysis.objects.all()[:10]
        serializer = ContractAnalysisSerializer(analyses, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Exception as e:
        logger.error(f"Failed to fetch history: {e}")
        return Response(
            {'error': 'Failed to fetch history'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def analysis_detail(request, analysis_id):
    """
    Get detailed analysis by ID.
    
    GET /api/contracts/<id>
    """
    try:
        analysis = ContractAnalysis.objects.get(id=analysis_id)
        serializer = ContractAnalysisSerializer(analysis)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except ContractAnalysis.DoesNotExist:
        return Response(
            {'error': 'Analysis not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Failed to fetch analysis: {e}")
        return Response(
            {'error': 'Failed to fetch analysis'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
