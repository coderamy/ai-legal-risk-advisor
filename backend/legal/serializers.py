from rest_framework import serializers
from .models import ContractAnalysis, RiskClause


class RiskClauseSerializer(serializers.ModelSerializer):
    """Serializer for risk clauses."""
    
    clause_type_display = serializers.CharField(source='get_clause_type_display', read_only=True)
    
    class Meta:
        model = RiskClause
        fields = [
            'id',
            'clause_type',
            'clause_type_display',
            'clause_text',
            'description',
            'severity',
            'recommendation',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class ContractAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for contract analysis results."""
    
    risk_clauses = RiskClauseSerializer(many=True, read_only=True)
    
    class Meta:
        model = ContractAnalysis
        fields = [
            'id',
            'contract_title',
            'contract_text',
            'risk_level',
            'financial_impact',
            'negotiation_suggestions',
            'redline_recommendations',
            'compliance_checklist',
            'risk_clauses',
            'created_at',
        ]
        read_only_fields = ['id', 'risk_level', 'financial_impact', 
                           'negotiation_suggestions', 'redline_recommendations', 
                           'compliance_checklist', 'created_at']


class ContractAnalyzeRequestSerializer(serializers.Serializer):
    """Serializer for contract analysis request."""
    
    contract_title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    contract_text = serializers.CharField(required=True, min_length=1)
    
    def validate_contract_text(self, value):
        """Validate that contract text has at least 10 words."""
        if not value or len(value.strip()) < 1:
            raise serializers.ValidationError("Contract text is required.")
        
        word_count = len(value.strip().split())
        if word_count < 10:
            raise serializers.ValidationError(f"Contract text must contain at least 10 words. Current: {word_count} words.")
        
        return value


class ContractAnalyzeResponseSerializer(serializers.Serializer):
    """Serializer for contract analysis response."""
    
    risk_level = serializers.CharField()
    risk_level_display = serializers.SerializerMethodField()
    financial_impact = serializers.CharField()
    negotiation_suggestions = serializers.ListField(child=serializers.CharField())
    redline_recommendations = serializers.ListField(child=serializers.CharField())
    compliance_checklist = serializers.ListField(child=serializers.DictField())
    risk_clauses = RiskClauseSerializer(many=True)
    analysis_id = serializers.IntegerField()
    
    def get_risk_level_display(self, obj):
        """Return human-readable risk level."""
        return obj.get('risk_level', '').upper() if isinstance(obj, dict) else obj.risk_level.upper()


class StatusResponseSerializer(serializers.Serializer):
    """Serializer for service status response."""
    
    status = serializers.CharField()
    message = serializers.CharField()
    gemini_enabled = serializers.BooleanField()
    database_connected = serializers.BooleanField()
