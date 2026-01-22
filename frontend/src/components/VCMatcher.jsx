import { useState, useEffect } from 'react'                                                      
                                                                                                   
function VCMatcher({ onVCSelect, onSkip, extractedData, onBack }) {                              
const [businessIdea, setBusinessIdea] = useState('')                                           
const [industry, setIndustry] = useState('')                                                   
const [stage, setStage] = useState('')                                                         
const [matches, setMatches] = useState([])                                                     
const [isLoading, setIsLoading] = useState(false)                                              
const [error, setError] = useState('')                                                         
                                                                                                
// Pre-fill from extracted data                                                                
useEffect(() => {                                                                              
    if (extractedData) {                                                                         
    const summary = `${extractedData.summary || ''} ${extractedData.problem || ''}             
${extractedData.solution || ''}`.trim()                                                          
    setBusinessIdea(summary || '')                                                             
    setIndustry(extractedData.industry || '')                                                  
    }                                                                                            
}, [extractedData])                                                                            
                                                                                                
const findVCs = async () => {                                                                  
    if (!businessIdea.trim()) {                                                                  
    setError('Please enter your business idea')                                                
    return                                                                                     
    }                                                                                            
                                                                                                
    setIsLoading(true)                                                                           
    setError('')                                                                                 
                                                                                                
    try {                                                                                        
    const response = await fetch('http://localhost:8000/match-vcs', {                          
        method: 'POST',                                                                          
        headers: { 'Content-Type': 'application/json' },                                         
        body: JSON.stringify({                                                                   
        business_idea: businessIdea,                                                           
        industry: industry || null,                                                            
        stage: stage || null                                                                   
        })                                                                                       
    })                                                                                         
                                                                                                
    if (!response.ok) throw new Error('Failed to find VCs')                                    
                                                                                                
    const data = await response.json()                                                         
    setMatches(data.matches)                                                                   
    } catch (err) {                                                                              
    setError('Error finding VCs. Please try again.')                                           
    } finally {                                                                                  
    setIsLoading(false)                                                                        
    }                                                                                            
}                                                                                              
                                                                                                
return (                                                                                       
    <div className="vc-matcher">                                                                 
    <div className="section-header">                                                           
        <h2>Find Your Perfect VC Match</h2>                                                      
        {extractedData && (                                                                      
        <button onClick={onBack} className="back-btn">← Back to Upload</button>                
        )}                                                                                       
    </div>                                                                                     
                                                                                                
    {extractedData && (                                                                        
        <div className="extracted-banner">                                                       
        <span className="banner-icon">✓</span>                                                 
        <span>Information extracted from your document</span>                                  
        </div>                                                                                   
    )}                                                                                         
                                                                                                
    <p className="subtitle">Describe your startup and we'll find the best VCs for you</p>      
                                                                                                
    <div className="matcher-form">                                                             
        <div className="form-group">                                                             
        <label>Business Idea *</label>                                                         
        <textarea                                                                              
            value={businessIdea}                                                                 
            onChange={(e) => setBusinessIdea(e.target.value)}                                    
            placeholder="Describe your startup idea, what problem you're solving, and your target
market..."                                                                                      
            rows={4}                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-row">                                                               
        <div className="form-group">                                                           
            <label>Industry</label>                                                              
            <select value={industry} onChange={(e) => setIndustry(e.target.value)}>              
            <option value="">Select Industry</option>                                          
            <option value="SaaS">SaaS</option>                                                 
            <option value="FinTech">FinTech</option>                                           
            <option value="HealthTech">HealthTech</option>                                     
            <option value="AI/ML">AI/ML</option>                                               
            <option value="E-commerce">E-commerce</option>                                     
            <option value="EdTech">EdTech</option>                                             
            <option value="CleanTech">CleanTech</option>                                       
            <option value="Consumer">Consumer Tech</option>                                    
            <option value="Enterprise">Enterprise</option>                                     
            <option value="DeepTech">DeepTech</option>                                         
            </select>                                                                            
        </div>                                                                                 
                                                                                                
        <div className="form-group">                                                           
            <label>Stage</label>                                                                 
            <select value={stage} onChange={(e) => setStage(e.target.value)}>                    
            <option value="">Select Stage</option>                                             
            <option value="Pre-Seed">Pre-Seed</option>                                         
            <option value="Seed">Seed</option>                                                 
            <option value="Series A">Series A</option>                                         
            <option value="Series B">Series B</option>                                         
            <option value="Growth">Growth</option>                                             
            </select>                                                                            
        </div>                                                                                 
        </div>                                                                                   
                                                                                                
        <div className="button-row">                                                             
        <button onClick={findVCs} disabled={isLoading} className="primary-btn">                
            {isLoading ? 'Finding VCs...' : 'Find Matching VCs'}                                 
        </button>                                                                              
        <button onClick={onSkip} className="secondary-btn">                                    
            Skip - Generate Generic Pitch                                                        
        </button>                                                                              
        </div>                                                                                   
    </div>                                                                                     
                                                                                                
    {error && <p className="error">{error}</p>}                                                
                                                                                                
    {matches.length > 0 && (                                                                   
        <div className="vc-results">                                                             
        <h3>Recommended VCs</h3>                                                               
        <p className="results-subtitle">Select a VC to tailor your pitch specifically for      
them</p>                                                                                         
                                                                                                
        <div className="vc-list">                                                              
            {matches.map((vc) => (                                                               
            <div key={vc.id} className="vc-card">                                              
                <div className="vc-header">                                                      
                <h4>{vc.name}</h4>                                                             
                <span className="match-score">                                                 
                    {Math.round(vc.relevance_score * 100)}% match                                
                </span>                                                                        
                </div>                                                                           
                <div className="vc-details">                                                     
                <p><strong>Sectors:</strong> {vc.sectors}</p>                                  
                <p><strong>Stages:</strong> {vc.stages}</p>                                    
                <p><strong>Check Size:</strong> {vc.check_size}</p>                            
                <p><strong>Regions:</strong> {vc.regions}</p>                                  
                </div>                                                                           
                <button                                                                          
                onClick={() => onVCSelect(vc)}                                                 
                className="select-btn"                                                         
                >                                                                                
                Select & Tailor Pitch                                                          
                </button>                                                                        
            </div>                                                                             
            ))}                                                                                  
        </div>                                                                                 
        </div>                                                                                   
    )}                                                                                         
    </div>                                                                                       
)                                                                                              
}                                                                                                
                                                                                                
export default VCMatcher