from django.db import models
from django.utils import timezone


class ContractAnalysis(models.Model):
    """Model for storing contract analysis results."""
    
    RISK_LEVEL_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    contract_title = models.CharField(max_length=255, blank=True)
    contract_text = models.TextField()
    risk_level = models.CharField(max_length=20, choices=RISK_LEVEL_CHOICES, default='low')
    financial_impact = models.TextField(blank=True)
    negotiation_suggestions = models.JSONField(default=list)
    redline_recommendations = models.JSONField(default=list)
    compliance_checklist = models.JSONField(default=list)
    raw_analysis = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Contract Analysis'
        verbose_name_plural = 'Contract Analyses'
    
    def __str__(self):
        return f"Analysis {self.id} - {self.contract_title or 'Untitled'} ({self.risk_level})"


class RiskClause(models.Model):
    """Model for storing individual risk clauses detected in contracts."""
    
    CLAUSE_TYPE_CHOICES = [
        ('risky', 'Risky Clause'),
        ('ambiguity', 'Ambiguity'),
        ('financial', 'Financial Exposure'),
        ('termination', 'Termination Risk'),
        ('compliance', 'Compliance Gap'),
    ]
    
    analysis = models.ForeignKey(ContractAnalysis, on_delete=models.CASCADE, related_name='risk_clauses')
    clause_type = models.CharField(max_length=20, choices=CLAUSE_TYPE_CHOICES)
    clause_text = models.TextField()
    description = models.TextField(blank=True)
    severity = models.CharField(max_length=20, default='medium')
    recommendation = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-severity', 'clause_type']
    
    def __str__(self):
        return f"{self.get_clause_type_display()} - {self.severity}"
