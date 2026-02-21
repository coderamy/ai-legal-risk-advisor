from django.contrib import admin
from .models import ContractAnalysis, RiskClause


@admin.register(ContractAnalysis)
class ContractAnalysisAdmin(admin.ModelAdmin):
    """Admin configuration for ContractAnalysis."""
    
    list_display = ['id', 'contract_title', 'risk_level', 'created_at']
    list_filter = ['risk_level', 'created_at']
    search_fields = ['contract_title', 'contract_text']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Contract Information', {
            'fields': ('contract_title', 'contract_text')
        }),
        ('Analysis Results', {
            'fields': ('risk_level', 'financial_impact')
        }),
        ('Recommendations', {
            'fields': ('negotiation_suggestions', 'redline_recommendations', 'compliance_checklist')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(RiskClause)
class RiskClauseAdmin(admin.ModelAdmin):
    """Admin configuration for RiskClause."""
    
    list_display = ['id', 'analysis', 'clause_type', 'severity', 'created_at']
    list_filter = ['clause_type', 'severity', 'created_at']
    search_fields = ['clause_text', 'description']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Clause Information', {
            'fields': ('analysis', 'clause_type', 'clause_text')
        }),
        ('Analysis', {
            'fields': ('description', 'severity', 'recommendation')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
