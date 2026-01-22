import { useState } from 'react'                                                                 
                                                                                                   
function DocumentUpload({ onExtracted, onSkip }) {                                               
const [file, setFile] = useState(null)                                                         
const [isUploading, setIsUploading] = useState(false)                                          
const [error, setError] = useState('')                                                         
const [dragActive, setDragActive] = useState(false)                                            
                                                                                                
const handleDrag = (e) => {                                                                    
    e.preventDefault()                                                                           
    e.stopPropagation()                                                                          
    if (e.type === 'dragenter' || e.type === 'dragover') {                                       
    setDragActive(true)                                                                        
    } else if (e.type === 'dragleave') {                                                         
    setDragActive(false)                                                                       
    }                                                                                            
}                                                                                              
                                                                                                
const handleDrop = (e) => {                                                                    
    e.preventDefault()                                                                           
    e.stopPropagation()                                                                          
    setDragActive(false)                                                                         
                                                                                                
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {                                       
    handleFile(e.dataTransfer.files[0])                                                        
    }                                                                                            
}                                                                                              
                                                                                                
const handleChange = (e) => {                                                                  
    if (e.target.files && e.target.files[0]) {                                                   
    handleFile(e.target.files[0])                                                              
    }                                                                                            
}                                                                                              
                                                                                                
const handleFile = (selectedFile) => {                                                         
    const allowedTypes = ['.pdf', '.docx', '.txt']                                               
    const fileExt = selectedFile.name.toLowerCase().slice(selectedFile.name.lastIndexOf('.'))    
                                                                                                
    if (!allowedTypes.includes(fileExt)) {                                                       
    setError('Please upload a PDF, DOCX, or TXT file')                                         
    return                                                                                     
    }                                                                                            
                                                                                                
    if (selectedFile.size > 10 * 1024 * 1024) {                                                  
    setError('File too large. Maximum size is 10MB')                                           
    return                                                                                     
    }                                                                                            
                                                                                                
    setFile(selectedFile)                                                                        
    setError('')                                                                                 
}                                                                                              
                                                                                                
const uploadFile = async () => {                                                               
    if (!file) return                                                                            
                                                                                                
    setIsUploading(true)                                                                         
    setError('')                                                                                 
                                                                                                
    const formData = new FormData()                                                              
    formData.append('file', file)                                                                
                                                                                                
    try {                                                                                        
    const response = await fetch('http://localhost:8000/upload-document', {                    
        method: 'POST',                                                                          
        body: formData                                                                           
    })                                                                                         
                                                                                                
    if (!response.ok) {                                                                        
        const errorData = await response.json()                                                  
        throw new Error(errorData.detail || 'Upload failed')                                     
    }                                                                                          
                                                                                                
    const data = await response.json()                                                         
    onExtracted(data)                                                                          
    } catch (err) {                                                                              
    setError(err.message || 'Error uploading document')                                        
    } finally {                                                                                  
    setIsUploading(false)                                                                      
    }                                                                                            
}                                                                                              
                                                                                                
const removeFile = () => {                                                                     
    setFile(null)                                                                                
    setError('')                                                                                 
}                                                                                              
                                                                                                
return (                                                                                       
    <div className="document-upload">                                                            
    <h2>Upload Your Business Document</h2>                                                     
    <p className="subtitle">                                                                   
        Upload your pitch deck, business plan, or executive summary and we'll extract the key    
information automatically.                                                                       
    </p>                                                                                       
                                                                                                
    <div                                                                                       
        className={`drop-zone ${dragActive ? 'active' : ''} ${file ? 'has-file' : ''}`}          
        onDragEnter={handleDrag}                                                                 
        onDragLeave={handleDrag}                                                                 
        onDragOver={handleDrag}                                                                  
        onDrop={handleDrop}                                                                      
    >                                                                                          
        {!file ? (                                                                               
        <>                                                                                     
            <div className="drop-icon">📄</div>                                                  
            <p>Drag & drop your file here, or</p>                                                
            <label className="file-input-label">                                                 
            Browse Files                                                                       
            <input                                                                             
                type="file"                                                                      
                accept=".pdf,.docx,.txt"                                                         
                onChange={handleChange}                                                          
                hidden                                                                           
            />                                                                                 
            </label>                                                                             
            <p className="file-types">Supported: PDF, DOCX, TXT (Max 10MB)</p>                   
        </>                                                                                    
        ) : (                                                                                    
        <div className="file-preview">                                                         
            <div className="file-icon">                                                          
            {file.name.endsWith('.pdf') ? '📕' : file.name.endsWith('.docx') ? '📘' : '📄'}    
            </div>                                                                               
            <div className="file-info">                                                          
            <p className="file-name">{file.name}</p>                                           
            <p className="file-size">{(file.size / 1024).toFixed(1)} KB</p>                    
            </div>                                                                               
            <button onClick={removeFile} className="remove-btn">✕</button>                       
        </div>                                                                                 
        )}                                                                                       
    </div>                                                                                     
                                                                                                
    {error && <p className="error">{error}</p>}                                                
                                                                                                
    <div className="button-row">                                                               
        <button                                                                                  
        onClick={uploadFile}                                                                   
        disabled={!file || isUploading}                                                        
        className="primary-btn"                                                                
        >                                                                                        
        {isUploading ? 'Analyzing Document...' : 'Extract Information'}                        
        </button>                                                                                
        <button onClick={onSkip} className="secondary-btn">                                      
        Skip - Enter Manually                                                                  
        </button>                                                                                
    </div>                                                                                     
    </div>                                                                                       
)                                                                                              
}                                                                                                
                                                                                                
export default DocumentUpload