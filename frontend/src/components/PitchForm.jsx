import { useState, useEffect } from 'react'                                                      
                                                                                                   
function PitchForm({ onSubmit, isLoading, selectedVC, extractedData, onBackToMatch }) {          
const [formData, setFormData] = useState({                                                     
    startup_name: '',                                                                            
    industry: '',                                                                                
    problem: '',                                                                                 
    solution: '',                                                                                
    target_market: '',                                                                           
    business_model: '',                                                                          
    funding_ask: ''                                                                              
})                                                                                             
                                                                                                
// Pre-fill from extracted data                                                                
useEffect(() => {                                                                              
    if (extractedData) {                                                                         
    setFormData({                                                                              
        startup_name: extractedData.startup_name || '',                                          
        industry: extractedData.industry || '',                                                  
        problem: extractedData.problem || '',                                                    
        solution: extractedData.solution || '',                                                  
        target_market: extractedData.target_market || '',                                        
        business_model: extractedData.business_model || '',                                      
        funding_ask: extractedData.funding_ask || ''                                             
    })                                                                                         
    }                                                                                            
}, [extractedData])                                                                            
                                                                                                
const handleChange = (e) => {                                                                  
    setFormData({                                                                                
    ...formData,                                                                               
    [e.target.name]: e.target.value                                                            
    })                                                                                           
}                                                                                              
                                                                                                
const handleSubmit = (e) => {                                                                  
    e.preventDefault()                                                                           
    onSubmit({                                                                                   
    ...formData,                                                                               
    vc_id: selectedVC?.id || null                                                              
    })                                                                                           
}                                                                                              
                                                                                                
return (                                                                                       
    <div className="pitch-form-container">                                                       
    {selectedVC && (                                                                           
        <div className="selected-vc-banner">                                                     
        <div className="vc-info">                                                              
            <span className="label">Tailoring pitch for:</span>                                  
            <span className="vc-name">{selectedVC.name}</span>                                   
        </div>                                                                                 
        <button onClick={onBackToMatch} className="change-btn">                                
            Change VC                                                                            
        </button>                                                                              
        </div>                                                                                   
    )}                                                                                         
                                                                                                
    {extractedData && (                                                                        
        <div className="extracted-notice">                                                       
        <span>✓ Form pre-filled from your document. Review and edit as needed.</span>          
        </div>                                                                                   
    )}                                                                                         
                                                                                                
    <form onSubmit={handleSubmit} className="pitch-form">                                      
        <h2>{selectedVC ? `Pitch for ${selectedVC.name}` : 'Create Your Pitch'}</h2>             
                                                                                                
        <div className="form-group">                                                             
        <label>Startup Name *</label>                                                          
        <input                                                                                 
            type="text"                                                                          
            name="startup_name"                                                                  
            value={formData.startup_name}                                                        
            onChange={handleChange}                                                              
            placeholder="e.g., TechFlow"                                                         
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-group">                                                             
        <label>Industry *</label>                                                              
        <input                                                                                 
            type="text"                                                                          
            name="industry"                                                                      
            value={formData.industry}                                                            
            onChange={handleChange}                                                              
            placeholder="e.g., FinTech, HealthTech, SaaS"                                        
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-group">                                                             
        <label>Problem *</label>                                                               
        <textarea                                                                              
            name="problem"                                                                       
            value={formData.problem}                                                             
            onChange={handleChange}                                                              
            placeholder="What problem are you solving?"                                          
            rows={3}                                                                             
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-group">                                                             
        <label>Solution *</label>                                                              
        <textarea                                                                              
            name="solution"                                                                      
            value={formData.solution}                                                            
            onChange={handleChange}                                                              
            placeholder="How does your product solve this problem?"                              
            rows={3}                                                                             
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-group">                                                             
        <label>Target Market *</label>                                                         
        <input                                                                                 
            type="text"                                                                          
            name="target_market"                                                                 
            value={formData.target_market}                                                       
            onChange={handleChange}                                                              
            placeholder="e.g., Small businesses, Enterprise, Consumers"                          
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-group">                                                             
        <label>Business Model *</label>                                                        
        <input                                                                                 
            type="text"                                                                          
            name="business_model"                                                                
            value={formData.business_model}                                                      
            onChange={handleChange}                                                              
            placeholder="e.g., SaaS subscription, Marketplace, Freemium"                         
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <div className="form-group">                                                             
        <label>Funding Ask *</label>                                                           
        <input                                                                                 
            type="text"                                                                          
            name="funding_ask"                                                                   
            value={formData.funding_ask}                                                         
            onChange={handleChange}                                                              
            placeholder="e.g., $500K seed round"                                                 
            required                                                                             
        />                                                                                     
        </div>                                                                                   
                                                                                                
        <button type="submit" disabled={isLoading} className="submit-btn">                       
        {isLoading ? 'Generating Pitch...' : 'Generate Pitch'}                                 
        </button>                                                                                
    </form>                                                                                    
    </div>                                                                                       
)                                                                                              
}                                                                                                
                                                                                                
export default PitchForm