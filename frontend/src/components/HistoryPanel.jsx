import { useState, useEffect } from 'react'                                                         
                                                                                                      
function HistoryPanel({ onLoadPitch, onLoadDocument, onClose }) {                                   
const [activeTab, setActiveTab] = useState('pitches')                                             
const [pitches, setPitches] = useState([])                                                        
const [documents, setDocuments] = useState([])                                                    
const [isLoading, setIsLoading] = useState(true)                                                  
                                                                                                    
useEffect(() => {                                                                                 
    fetchHistory()                                                                                  
}, [])                                                                                            
                                                                                                    
const fetchHistory = async () => {                                                                
    setIsLoading(true)                                                                              
    try {                                                                                           
    const [pitchRes, docRes] = await Promise.all([                                                
        fetch('http://localhost:8000/memory/pitches?limit=10'),                                     
        fetch('http://localhost:8000/memory/documents?limit=5')                                     
    ])                                                                                            
                                                                                                    
    const pitchData = await pitchRes.json()                                                       
    const docData = await docRes.json()                                                           
                                                                                                    
    setPitches(pitchData.pitches || [])                                                           
    setDocuments(docData.documents || [])                                                         
    } catch (err) {                                                                                 
    console.error('Failed to fetch history:', err)                                                
    } finally {                                                                                     
    setIsLoading(false)                                                                           
    }                                                                                               
}                                                                                                 
                                                                                                    
const formatDate = (dateStr) => {                                                                 
    const date = new Date(dateStr)                                                                  
    return date.toLocaleDateString('en-US', {                                                       
    month: 'short',                                                                               
    day: 'numeric',                                                                               
    hour: '2-digit',                                                                              
    minute: '2-digit'                                                                             
    })                                                                                              
}                                                                                                 
                                                                                                    
return (                                                                                          
    <div className="history-panel">                                                                 
    <div className="panel-header">                                                                
        <h3>History</h3>                                                                            
        <button onClick={onClose} className="close-btn">✕</button>                                  
    </div>                                                                                        
                                                                                                    
    <div className="panel-tabs">                                                                  
        <button                                                                                     
        className={`tab ${activeTab === 'pitches' ? 'active' : ''}`}                              
        onClick={() => setActiveTab('pitches')}                                                   
        >                                                                                           
        Past Pitches ({pitches.length})                                                           
        </button>                                                                                   
        <button                                                                                     
        className={`tab ${activeTab === 'documents' ? 'active' : ''}`}                            
        onClick={() => setActiveTab('documents')}                                                 
        >                                                                                           
        Documents ({documents.length})                                                            
        </button>                                                                                   
    </div>                                                                                        
                                                                                                    
    <div className="panel-content">                                                               
        {isLoading ? (                                                                              
        <p className="loading">Loading...</p>                                                     
        ) : activeTab === 'pitches' ? (                                                             
        pitches.length > 0 ? (                                                                    
            <div className="history-list">                                                          
            {pitches.map((pitch) => (                                                             
                <div key={pitch.id} className="history-item">                                       
                <div className="item-info">                                                       
                    <h4>{pitch.startup_name}</h4>                                                   
                    <p>{pitch.industry} {pitch.selected_vc_name && `•${pitch.selected_vc_name}`}</p>                                                                     
                    <span className="date">{formatDate(pitch.created_at)}</span>                    
                </div>                                                                            
                <button onClick={() => onLoadPitch(pitch)} className="load-btn">                  
                    Load                                                                            
                </button>                                                                         
                </div>                                                                              
            ))}                                                                                   
            </div>                                                                                  
        ) : (                                                                                     
            <p className="empty">No pitches generated yet</p>                                       
        )                                                                                         
        ) : (                                                                                       
        documents.length > 0 ? (                                                                  
            <div className="history-list">                                                          
            {documents.map((doc) => (                                                             
                <div key={doc.id} className="history-item">                                         
                <div className="item-info">                                                       
                    <h4>{doc.document_name}</h4>                                                    
                    <p>{doc.extracted_data?.startup_name || 'Untitled'}</p>                         
                    <span className="date">{formatDate(doc.created_at)}</span>                      
                </div>                                                                            
                <button onClick={() => onLoadDocument(doc.extracted_data)} className="load-btn">  
                    Use                                                                             
                </button>                                                                         
                </div>                                                                              
            ))}                                                                                   
            </div>                                                                                  
        ) : (                                                                                     
            <p className="empty">No documents uploaded yet</p>                                      
        )                                                                                         
        )}                                                                                          
    </div>                                                                                        
    </div>                                                                                          
)                                                                                                 
}                                                                                                   
                                                                                                    
export default HistoryPanel