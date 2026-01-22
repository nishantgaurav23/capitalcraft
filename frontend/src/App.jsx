import { useState } from 'react'                                                                    
import DocumentUpload from './components/DocumentUpload'                                            
import VCMatcher from './components/VCMatcher'                                                      
import PitchForm from './components/PitchForm'                                                      
import PitchResult from './components/PitchResult'                                                  
import HistoryPanel from './components/HistoryPanel'                                                
import './App.css'                                                                                  
                                                                                                    
function App() {                                                                                    
  const [step, setStep] = useState('upload')                                                        
  const [extractedData, setExtractedData] = useState(null)                                          
  const [selectedVC, setSelectedVC] = useState(null)                                                
  const [pitch, setPitch] = useState('')                                                            
  const [tailoredFor, setTailoredFor] = useState('')                                                
  const [isLoading, setIsLoading] = useState(false)                                                 
  const [error, setError] = useState('')                                                            
  const [showHistory, setShowHistory] = useState(false)                                             
  const [startupInfo, setStartupInfo] = useState({ name: '', industry: '' })                        
                                                                                                    
  const handleDocumentExtracted = (data) => {                                                       
    setExtractedData(data)                                                                          
    setStep('match')                                                                                
  }                                                                                                 
                                                                                                    
  const handleSkipUpload = () => {                                                                  
    setExtractedData(null)                                                                          
    setStep('match')                                                                                
  }                                                                                                 
                                                                                                    
  const handleVCSelect = (vc) => {                                                                  
    setSelectedVC(vc)                                                                               
    setStep('form')                                                                                 
  }                                                                                                 
                                                                                                    
  const handleSkipVC = () => {                                                                      
    setSelectedVC(null)                                                                             
    setStep('form')                                                                                 
  }                                                                                                 
                                                                                                    
  const handleBackToMatch = () => {                                                                 
    setStep('match')                                                                                
  }                                                                                                 
                                                                                                    
  const handleBackToUpload = () => {                                                                
    setStep('upload')                                                                               
    setExtractedData(null)                                                                          
  }                                                                                                 
                                                                                                    
  const handleSubmit = async (formData) => {                                                        
    setIsLoading(true)                                                                              
    setError('')                                                                                    
                                                                                                    
    // Save startup info for PDF                                                                    
    setStartupInfo({                                                                                
      name: formData.startup_name,                                                                  
      industry: formData.industry                                                                   
    })                                                                                              
                                                                                                    
    try {                                                                                           
      const response = await fetch('http://localhost:8000/generate-pitch', {                        
        method: 'POST',                                                                             
        headers: { 'Content-Type': 'application/json' },                                            
        body: JSON.stringify(formData)                                                              
      })                                                                                            
                                                                                                    
      if (!response.ok) throw new Error('Failed to generate pitch')                                 
                                                                                                    
      const data = await response.json()                                                            
      setPitch(data.pitch)                                                                          
      setTailoredFor(data.tailored_for || '')                                                       
      setStep('result')                                                                             
    } catch (err) {                                                                                 
      setError('Error generating pitch. Please try again.')                                         
    } finally {                                                                                     
      setIsLoading(false)                                                                           
    }                                                                                               
  }                                                                                                 
                                                                                                    
  const handleStartOver = () => {                                                                   
    setStep('upload')                                                                               
    setExtractedData(null)                                                                          
    setSelectedVC(null)                                                                             
    setPitch('')                                                                                    
    setTailoredFor('')                                                                              
    setStartupInfo({ name: '', industry: '' })                                                      
  }                                                                                                 
                                                                                                    
  const handleLoadPitch = (pitchData) => {                                                          
    setPitch(pitchData.generated_pitch)                                                             
    setTailoredFor(pitchData.selected_vc_name || '')                                                
    setStartupInfo({                                                                                
      name: pitchData.startup_name || 'Startup',                                                    
      industry: pitchData.industry || 'Technology'                                                  
    })                                                                                              
    setStep('result')                                                                               
    setShowHistory(false)                                                                           
  }                                                                                                 
                                                                                                    
  const handleLoadDocument = (docData) => {                                                         
    setExtractedData(docData)                                                                       
    setStep('match')                                                                                
    setShowHistory(false)                                                                           
  }                                                                                                 
                                                                                                    
  const getStepNumber = () => {                                                                     
    switch (step) {                                                                                 
      case 'upload': return 1                                                                       
      case 'match': return 2                                                                        
      case 'form': return 3                                                                         
      case 'result': return 4                                                                       
      default: return 1                                                                             
    }                                                                                               
  }                                                                                                 
                                                                                                    
  return (                                                                                          
    <div className="app">                                                                           
      <header>                                                                                      
        <div className="header-top">                                                                
          <h1>CapitalCraft</h1>                                                                     
          <button                                                                                   
            onClick={() => setShowHistory(!showHistory)}                                            
            className="history-toggle"                                                              
          >                                                                                         
            {showHistory ? 'Hide History' : 'History'}                                              
          </button>                                                                                 
        </div>                                                                                      
        <p>AI-Powered VC Pitch Generator</p>                                                        
                                                                                                    
        <div className="progress-bar">                                                              
          <div className={`progress-step ${getStepNumber() >= 1 ? (getStepNumber() > 1 ? 'completed'
  : 'active') : ''}`}>                                                                               
            1. Upload                                                                               
          </div>                                                                                    
          <div className={`progress-step ${getStepNumber() >= 2 ? (getStepNumber() > 2 ? 'completed'
  : 'active') : ''}`}>                                                                               
            2. Match VCs                                                                            
          </div>                                                                                    
          <div className={`progress-step ${getStepNumber() >= 3 ? (getStepNumber() > 3 ? 'completed'
  : 'active') : ''}`}>                                                                               
            3. Details                                                                              
          </div>                                                                                    
          <div className={`progress-step ${getStepNumber() >= 4 ? 'active' : ''}`}>                 
            4. Pitch                                                                                
          </div>                                                                                    
        </div>                                                                                      
      </header>                                                                                     
                                                                                                    
      <div className="main-content">                                                                
        {showHistory && (                                                                           
          <HistoryPanel                                                                             
            onLoadPitch={handleLoadPitch}                                                           
            onLoadDocument={handleLoadDocument}                                                     
            onClose={() => setShowHistory(false)}                                                   
          />                                                                                        
        )}                                                                                          
                                                                                                    
        <main className={showHistory ? 'with-sidebar' : ''}>                                        
          {error && <p className="error">{error}</p>}                                               
                                                                                                    
          {step === 'upload' && (                                                                   
            <DocumentUpload                                                                         
              onExtracted={handleDocumentExtracted}                                                 
              onSkip={handleSkipUpload}                                                             
            />                                                                                      
          )}                                                                                        
                                                                                                    
          {step === 'match' && (                                                                    
            <VCMatcher                                                                              
              onVCSelect={handleVCSelect}                                                           
              onSkip={handleSkipVC}                                                                 
              extractedData={extractedData}                                                         
              onBack={handleBackToUpload}                                                           
            />                                                                                      
          )}                                                                                        
                                                                                                    
          {step === 'form' && (                                                                     
            <PitchForm                                                                              
              onSubmit={handleSubmit}                                                               
              isLoading={isLoading}                                                                 
              selectedVC={selectedVC}                                                               
              extractedData={extractedData}                                                         
              onBackToMatch={handleBackToMatch}                                                     
            />                                                                                      
          )}                                                                                        
                                                                                                    
          {step === 'result' && (                                                                   
            <PitchResult                                                                            
              pitch={pitch}                                                                         
              tailoredFor={tailoredFor}                                                             
              onStartOver={handleStartOver}                                                         
              startupName={startupInfo.name}                                                        
              industry={startupInfo.industry}                                                       
            />                                                                                      
          )}                                                                                        
        </main>                                                                                     
      </div>                                                                                        
    </div>                                                                                          
  )                                                                                                 
}                                                                                                   
                                                                                                    
export default App