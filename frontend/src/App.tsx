import { useState, useEffect } from 'react'
import { Shield, AlertTriangle, CheckCircle, FileText, Scale, Activity } from 'lucide-react'
import type { ContractAnalysisResult, ServiceStatus } from './types'

function App() {
  const [contractTitle, setContractTitle] = useState('')
  const [contractText, setContractText] = useState('')
  const [analysisResult, setAnalysisResult] = useState<ContractAnalysisResult | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')
  const [serviceStatus, setServiceStatus] = useState<ServiceStatus | null>(null)

  useEffect(() => {
    checkServiceStatus()
  }, [])

  const checkServiceStatus = async () => {
    try {
      const response = await fetch('/api/contracts/status')
      const data = await response.json()
      setServiceStatus(data)
    } catch (err) {
      setServiceStatus({
        status: 'error',
        message: 'Unable to connect to service',
        gemini_enabled: false,
        database_connected: false,
      })
    }
  }

  const getWordCount = () => {
    const text = contractText.trim()
    if (!text) return 0
    return text.split(/\s+/).length
  }

  const analyzeContract = async () => {
    if (!contractText.trim()) {
      setError('Please enter contract text to analyze')
      return
    }

    const wordCount = getWordCount()
    if (wordCount < 10) {
      setError(`Contract text must contain at least 10 words. Current: ${wordCount} words.`)
      return
    }

    setIsLoading(true)
    setError('')
    setAnalysisResult(null)

    try {
      const response = await fetch('/api/contracts/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          contract_title: contractTitle || 'Untitled Contract',
          contract_text: contractText,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        if (errorData.details && errorData.details.contract_text) {
          setError(errorData.details.contract_text.join(' '))
        } else if (errorData.error) {
          setError(errorData.error)
        } else {
          setError('Failed to analyze contract. Please try again.')
        }
        return
      }

      const data = await response.json()
      setAnalysisResult(data)
    } catch (err) {
      setError('Failed to analyze contract. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const getRiskColor = (level: string) => {
    switch (level.toLowerCase()) {
      case 'high':
        return 'text-red-600 bg-red-50 border-red-200'
      case 'medium':
        return 'text-amber-600 bg-amber-50 border-amber-200'
      case 'low':
        return 'text-green-600 bg-green-50 border-green-200'
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200'
    }
  }

  const getSeverityIcon = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'high':
        return <AlertTriangle className="w-4 h-4 text-red-500" />
      case 'medium':
        return <AlertTriangle className="w-4 h-4 text-amber-500" />
      default:
        return <CheckCircle className="w-4 h-4 text-green-500" />
    }
  }

  const getComplianceIcon = (status: string) => {
    switch (status) {
      case 'pass':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'fail':
        return <AlertTriangle className="w-5 h-5 text-red-500" />
      default:
        return <AlertTriangle className="w-5 h-5 text-amber-500" />
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <header className="bg-slate-900/80 backdrop-blur-sm border-b border-slate-700 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-primary-600 p-2 rounded-lg">
              <Scale className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-white">AI Legal Risk Advisor</h1>
              <p className="text-xs text-slate-400">Contract Analysis & Risk Assessment</p>
            </div>
          </div>
          
          {/* Service Status */}
          {serviceStatus && (
            <div className="flex items-center space-x-4 text-sm">
              <div className="flex items-center space-x-2">
                <Activity className="w-4 h-4 text-slate-400" />
                <span className="text-slate-400">AI:</span>
                <span className={serviceStatus.gemini_enabled ? 'text-green-400' : 'text-amber-400'}>
                  {serviceStatus.gemini_enabled ? 'Enabled' : 'Fallback Mode'}
                </span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-slate-400">DB:</span>
                <span className={serviceStatus.database_connected ? 'text-green-400' : 'text-red-400'}>
                  {serviceStatus.database_connected ? 'Connected' : 'Disconnected'}
                </span>
              </div>
            </div>
          )}
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Input Section */}
        <section className="mb-8 animate-fadeIn">
          <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700 p-6">
            <h2 className="text-lg font-semibold text-white mb-4 flex items-center">
              <FileText className="w-5 h-5 mr-2 text-primary-400" />
              Contract Input
            </h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  Contract Title (Optional)
                </label>
                <input
                  type="text"
                  value={contractTitle}
                  onChange={(e) => setContractTitle(e.target.value)}
                  placeholder="e.g., Service Agreement, NDA, Employment Contract"
                  className="w-full px-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                />
              </div>
              
              <div>
                <div className="flex justify-between items-center mb-2">
                  <label className="block text-sm font-medium text-slate-300">
                    Contract Text *
                  </label>
                  <span className={`text-xs ${getWordCount() >= 10 ? 'text-green-400' : 'text-amber-400'}`}>
                    {getWordCount()} / 10 words minimum
                  </span>
                </div>
                <textarea
                  value={contractText}
                  onChange={(e) => setContractText(e.target.value)}
                  placeholder="Paste your contract text here..."
                  rows={10}
                  className="w-full px-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-y font-mono text-sm"
                />
              </div>
              
              {error && (
                <div className="flex items-center space-x-2 text-red-400 bg-red-900/20 px-4 py-3 rounded-lg">
                  <AlertTriangle className="w-5 h-5" />
                  <span>{error}</span>
                </div>
              )}
              
              <button
                onClick={analyzeContract}
                disabled={isLoading || !contractText.trim()}
                className="w-full py-4 bg-gradient-to-r from-primary-600 to-primary-700 hover:from-primary-500 hover:to-primary-600 disabled:from-slate-600 disabled:to-slate-700 text-white font-semibold rounded-lg transition-all duration-200 flex items-center justify-center space-x-2 shadow-lg shadow-primary-900/20"
              >
                {isLoading ? (
                  <>
                    <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    <span>Analyzing Contract...</span>
                  </>
                ) : (
                  <>
                    <Shield className="w-5 h-5" />
                    <span>Analyze Contract</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </section>

        {/* Results Section */}
        {analysisResult && (
          <section className="space-y-6 animate-fadeIn animate-delay-100">
            {/* Risk Level Banner */}
            <div className={`rounded-xl border-2 p-6 ${getRiskColor(analysisResult.risk_level)}`}>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <Shield className="w-8 h-8" />
                  <div>
                    <h3 className="text-2xl font-bold">Risk Level: {analysisResult.risk_level.toUpperCase()}</h3>
                    <p className="text-sm opacity-80">{analysisResult.financial_impact}</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Risk Clauses */}
            {analysisResult.risk_clauses.length > 0 && (
              <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                  <AlertTriangle className="w-5 h-5 mr-2 text-amber-400" />
                  Identified Risk Clauses ({analysisResult.risk_clauses.length})
                </h3>
                <div className="space-y-4">
                  {analysisResult.risk_clauses.map((clause, index) => (
                    <div
                      key={index}
                      className={`p-4 rounded-lg border ${
                        clause.severity === 'high'
                          ? 'bg-red-900/20 border-red-700/50'
                          : clause.severity === 'medium'
                          ? 'bg-amber-900/20 border-amber-700/50'
                          : 'bg-green-900/20 border-green-700/50'
                      }`}
                    >
                      <div className="flex items-start space-x-3">
                        {getSeverityIcon(clause.severity)}
                        <div className="flex-1">
                          <div className="flex items-center justify-between mb-2">
                            <span className="font-medium text-white capitalize">
                              {clause.clause_type.replace('_', ' ')}
                            </span>
                            <span className={`text-xs px-2 py-1 rounded-full capitalize ${
                              clause.severity === 'high'
                                ? 'bg-red-500/20 text-red-400'
                                : clause.severity === 'medium'
                                ? 'bg-amber-500/20 text-amber-400'
                                : 'bg-green-500/20 text-green-400'
                            }`}>
                              {clause.severity}
                            </span>
                          </div>
                          <p className="text-slate-300 text-sm mb-2">{clause.description}</p>
                          <p className="text-slate-400 text-xs italic">{clause.recommendation}</p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Negotiation Suggestions */}
            {analysisResult.negotiation_suggestions.length > 0 && (
              <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                  <Scale className="w-5 h-5 mr-2 text-primary-400" />
                  Negotiation Suggestions
                </h3>
                <ul className="space-y-3">
                  {analysisResult.negotiation_suggestions.map((suggestion, index) => (
                    <li key={index} className="flex items-start space-x-3 text-slate-300">
                      <CheckCircle className="w-5 h-5 text-primary-400 flex-shrink-0 mt-0.5" />
                      <span>{suggestion}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Redline Recommendations */}
            {analysisResult.redline_recommendations.length > 0 && (
              <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                  <FileText className="w-5 h-5 mr-2 text-red-400" />
                  Redline Recommendations
                </h3>
                <ul className="space-y-3">
                  {analysisResult.redline_recommendations.map((rec, index) => (
                    <li key={index} className="flex items-start space-x-3 text-slate-300">
                      <span className="w-6 h-6 rounded-full bg-red-500/20 text-red-400 flex items-center justify-center text-sm flex-shrink-0">
                        {index + 1}
                      </span>
                      <span className="font-mono text-sm">{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Compliance Checklist */}
            {analysisResult.compliance_checklist.length > 0 && (
              <div className="bg-slate-800/50 backdrop-blur rounded-xl border border-slate-700 p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                  <CheckCircle className="w-5 h-5 mr-2 text-green-400" />
                  Compliance Checklist
                </h3>
                <div className="grid gap-3 md:grid-cols-2">
                  {analysisResult.compliance_checklist.map((item, index) => (
                    <div
                      key={index}
                      className={`flex items-center space-x-3 p-3 rounded-lg ${
                        item.status === 'pass'
                          ? 'bg-green-900/20'
                          : item.status === 'fail'
                          ? 'bg-red-900/20'
                          : 'bg-amber-900/20'
                      }`}
                    >
                      {getComplianceIcon(item.status)}
                      <div className="flex-1">
                        <span className="text-white font-medium">{item.item}</span>
                        <p className="text-xs text-slate-400">{item.notes}</p>
                      </div>
                      <span className={`text-xs capitalize ${
                        item.status === 'pass'
                          ? 'text-green-400'
                          : item.status === 'fail'
                          ? 'text-red-400'
                          : 'text-amber-400'
                      }`}>
                        {item.status}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </section>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-slate-900 border-t border-slate-800 mt-auto">
        <div className="max-w-7xl mx-auto px-4 py-6 text-center text-slate-400 text-sm">
          <p>AI Legal Risk Advisor • Think defensively and protect long-term interests</p>
        </div>
      </footer>
    </div>
  )
}

export default App
