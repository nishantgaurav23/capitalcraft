import { useState } from 'react'                                                                    
                                                                                                      
  function PitchResult({ pitch, tailoredFor, onStartOver, startupName, industry }) {                  
    const [isDownloading, setIsDownloading] = useState(false)                                         
                                                                                                      
    const copyToClipboard = () => {                                                                   
      navigator.clipboard.writeText(pitch)                                                            
      alert('Pitch copied to clipboard!')                                                             
    }                                                                                                 
                                                                                                      
    const downloadPDF = async () => {                                                                 
      setIsDownloading(true)                                                                          
                                                                                                      
      try {                                                                                           
        const response = await fetch('http://localhost:8000/generate-pdf', {                          
          method: 'POST',                                                                             
          headers: { 'Content-Type': 'application/json' },                                            
          body: JSON.stringify({                                                                      
            pitch_content: pitch,                                                                     
            startup_name: startupName || 'Startup',                                                   
            industry: industry || 'Technology',                                                       
            tailored_for: tailoredFor || null                                                         
          })                                                                                          
        })                                                                                            
                                                                                                      
        if (!response.ok) throw new Error('Failed to generate PDF')                                   
                                                                                                      
        const blob = await response.blob()                                                            
        const url = window.URL.createObjectURL(blob)                                                  
        const a = document.createElement('a')                                                         
        a.href = url                                                                                  
        a.download = `${(startupName || 'Startup').replace(/\s+/g, '_')}_pitch.pdf`                   
        document.body.appendChild(a)                                                                  
        a.click()                                                                                     
        document.body.removeChild(a)                                                                  
        window.URL.revokeObjectURL(url)                                                               
      } catch (err) {                                                                                 
        alert('Error downloading PDF. Please try again.')                                             
        console.error(err)                                                                            
      } finally {                                                                                     
        setIsDownloading(false)                                                                       
      }                                                                                               
    }                                                                                                 
                                                                                                      
    return (                                                                                          
      <div className="pitch-result">                                                                  
        <div className="result-header">                                                               
          <div>                                                                                       
            <h2>Your Generated Pitch</h2>                                                             
            {tailoredFor && (                                                                         
              <p className="tailored-badge">Tailored for {tailoredFor}</p>                            
            )}                                                                                        
          </div>                                                                                      
          <div className="header-buttons">                                                            
            <button onClick={downloadPDF} disabled={isDownloading} className="pdf-btn">               
              {isDownloading ? 'Generating...' : 'Download PDF'}                                      
            </button>                                                                                 
            <button onClick={copyToClipboard} className="copy-btn">                                   
              Copy                                                                                    
            </button>                                                                                 
            <button onClick={onStartOver} className="new-btn">                                        
              New Pitch                                                                               
            </button>                                                                                 
          </div>                                                                                      
        </div>                                                                                        
        <div className="pitch-content">                                                               
          {pitch.split('\n').map((line, index) => (                                                   
            <p key={index}>{line}</p>                                                                 
          ))}                                                                                         
        </div>                                                                                        
      </div>                                                                                          
    )                                                                                                 
  }                                                                                                   
                                                                                                      
  export default PitchResult