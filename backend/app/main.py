import os                                                                                           
import uuid                                                                                         
from fastapi import FastAPI, HTTPException, UploadFile, File                                        
from fastapi.middleware.cors import CORSMiddleware                                                  
from pydantic import BaseModel                                                                      
from typing import List, Optional                                                                   
from contextlib import asynccontextmanager                                                          
from dotenv import load_dotenv
from fastapi.responses import StreamingResponse                                                     
from app.services.pdf_generator import generate_pitch_pdf                                                                      
                                                                                                    
load_dotenv()                                                                                       
                                                                                                    
from app.services.openai_service import generate_pitch                                              
from app.services.vector_db import initialize_vc_database, search_vcs, get_vc_by_id                 
from app.services.document_parser import extract_text_from_file, analyze_document_with_ai           
from app.services.memory_service import (                                                           
    initialize_memory_db,                                                                           
    save_pitch_session,                                                                             
    get_recent_pitches,                                                                             
    get_pitch_by_id,                                                                                
    save_document,                                                                                  
    get_recent_documents,                                                                           
    get_latest_document,                                                                            
    record_vc_selection,                                                                            
    get_frequently_selected_vcs,                                                                    
    get_previously_selected_vc_ids                                                                  
)                                                                                                   
                                                                                                    
                                                                                                    
@asynccontextmanager                                                                                
async def lifespan(app: FastAPI):                                                                   
    initialize_vc_database()                                                                        
    initialize_memory_db()                                                                          
    yield                                                                                           
                                                                                                    
                                                                                                    
app = FastAPI(                                                                                      
    title="CapitalCraft API",                                                                       
    description="AI-powered VC Pitch Generator",                                                    
    version="2.0.0",                                                                                
    lifespan=lifespan                                                                               
)                                                                                                   
                                                                                                    
app.add_middleware(                                                                                 
    CORSMiddleware,                                                                                 
    allow_origins=["http://localhost:5173"],                                                        
    allow_credentials=True,                                                                         
    allow_methods=["*"],                                                                            
    allow_headers=["*"],                                                                            
)                                                                                                   
                                                                                                    
                                                                                                    
# =================== MODELS =======================                                                
                                                                                                    
class BusinessIdeaRequest(BaseModel):                                                               
    business_idea: str                                                                              
    industry: Optional[str] = None                                                                  
    stage: Optional[str] = None                                                                     
    funding_amount: Optional[str] = None                                                            
                                                                                                    
                                                                                                    
class VCMatch(BaseModel):                                                                           
    id: str                                                                                         
    name: str                                                                                       
    sectors: str                                                                                    
    stages: str                                                                                     
    check_size: str                                                                                 
    regions: str                                                                                    
    contact: str                                                                                    
    relevance_score: float                                                                          
                                                                                                    
                                                                                                    
class VCMatchResponse(BaseModel):                                                                   
    matches: List[VCMatch]                                                                          
                                                                                                    
                                                                                                    
class PitchRequest(BaseModel):                                                                      
    startup_name: str                                                                               
    industry: str                                                                                   
    problem: str                                                                                    
    solution: str                                                                                   
    target_market: str                                                                              
    business_model: str                                                                             
    funding_ask: str                                                                                
    vc_id: Optional[str] = None                                                                     
                                                                                                    
                                                                                                    
class PitchResponse(BaseModel):                                                                     
    pitch: str                                                                                      
    tailored_for: Optional[str] = None                                                              
                                                                                                    
                                                                                                    
class DocumentAnalysisResponse(BaseModel):                                                          
    startup_name: str                                                                               
    industry: str                                                                                   
    problem: str                                                                                    
    solution: str                                                                                   
    target_market: str                                                                              
    business_model: str                                                                             
    funding_ask: str                                                                                
    traction: str                                                                                   
    team: str                                                                                       
    summary: str                                                                                    
                                                                                                    
                                                                                                    
class FrequentVC(BaseModel):                                                                        
    vc_id: str                                                                                      
    vc_name: str                                                                                    
    times_selected: int                                                                             
                                                                                                    
                                                                                                    
class MemoryStatusResponse(BaseModel):                                                              
    recent_pitches: int                                                                             
    recent_documents: int                                                                           
    frequently_selected_vcs: List[FrequentVC]                                                       
    previously_selected_vc_ids: List[str]

class PDFRequest(BaseModel):                                                                        
      pitch_content: str                                                                              
      startup_name: str                                                                               
      industry: str                                                                                   
      tailored_for: Optional[str] = None                                                           
                                                                                                    
                                                                                                    
# =================== ENDPOINTS =======================                                             
                                                                                                    
@app.get("/")                                                                                       
def root():                                                                                         
    return {"message": "Welcome to CapitalCraft API v2.0"}                                          
                                                                                                    
                                                                                                    
@app.get("/health")                                                                                 
def health_check():                                                                                 
    return {"status": "healthy"}                                                                    
                                                                                                    
                                                                                                    
@app.post("/upload-document", response_model=DocumentAnalysisResponse)                              
async def upload_document(file: UploadFile = File(...)):                                            
    """Upload a business document and extract startup information."""                               
                                                                                                    
    allowed_types = ['.pdf', '.docx', '.txt']                                                       
    file_ext = os.path.splitext(file.filename)[1].lower()                                           
                                                                                                    
    if file_ext not in allowed_types:                                                               
        raise HTTPException(                                                                        
            status_code=400,                                                                        
            detail=f"File type not supported. Allowed: {', '.join(allowed_types)}"                  
        )                                                                                           
                                                                                                    
    contents = await file.read()                                                                    
    if len(contents) > 10 * 1024 * 1024:                                                            
        raise HTTPException(status_code=400, detail="File too large. Max 10MB.")                    
                                                                                                    
    try:                                                                                            
        document_text = extract_text_from_file(contents, file.filename)                             
                                                                                                    
        if not document_text.strip():                                                               
            raise HTTPException(status_code=400, detail="Could not extract text from document")     
                                                                                                    
        analysis = analyze_document_with_ai(document_text)                                          
                                                                                                    
        # Save to semantic memory                                                                   
        save_document(                                                                              
            document_name=file.filename,                                                            
            document_type=file_ext,                                                                 
            extracted_data=analysis,                                                                
            raw_text=document_text                                                                  
        )                                                                                           
                                                                                                    
        return DocumentAnalysisResponse(**analysis)                                                 
                                                                                                    
    except ValueError as e:                                                                         
        raise HTTPException(status_code=400, detail=str(e))                                         
    except Exception as e:                                                                          
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")         
                                                                                                    
                                                                                                    
@app.post("/match-vcs", response_model=VCMatchResponse)                                             
def match_vcs(request: BusinessIdeaRequest):                                                        
    """Find relevant VCs based on business idea."""                                                 
    query = f"{request.business_idea}"                                                              
    if request.industry:                                                                            
        query += f" Industry: {request.industry}"                                                   
    if request.stage:                                                                               
        query += f" Stage: {request.stage}"                                                         
                                                                                                    
    matches = search_vcs(                                                                           
        query,                                                                                      
        n_results=5,                                                                                
        industry=request.industry,                                                                  
        stage=request.stage                                                                         
    )                                                                                               
    return VCMatchResponse(matches=[VCMatch(**vc) for vc in matches])                               
                                                                                                    
                                                                                                    
@app.get("/vc/{vc_id}")                                                                             
def get_vc_details(vc_id: str):                                                                     
    """Get full details of a specific VC."""                                                        
    vc = get_vc_by_id(vc_id)                                                                        
    if not vc:                                                                                      
        raise HTTPException(status_code=404, detail="VC not found")                                 
    return vc                                                                                       
                                                                                                    
                                                                                                    
@app.post("/generate-pitch", response_model=PitchResponse)                                          
def create_pitch(request: PitchRequest):                                                            
    """Generate a pitch, optionally tailored for a specific VC."""                                  
    try:                                                                                            
        vc_info = None                                                                              
        vc_name = None                                                                              
                                                                                                    
        if request.vc_id:                                                                           
            vc_info = get_vc_by_id(request.vc_id)                                                   
            if vc_info:                                                                             
                vc_name = vc_info["name"]                                                           
                record_vc_selection(request.vc_id, vc_name)                                         
                                                                                                    
        pitch = generate_pitch(                                                                     
            startup_name=request.startup_name,                                                      
            industry=request.industry,                                                              
            problem=request.problem,                                                                
            solution=request.solution,                                                              
            target_market=request.target_market,                                                    
            business_model=request.business_model,                                                  
            funding_ask=request.funding_ask,                                                        
            vc_info=vc_info                                                                         
        )                                                                                           
                                                                                                    
        # Save to episodic memory                                                                   
        session_id = str(uuid.uuid4())                                                              
        save_pitch_session(                                                                         
            session_id=session_id,                                                                  
            startup_name=request.startup_name,                                                      
            industry=request.industry,                                                              
            problem=request.problem,                                                                
            solution=request.solution,                                                              
            target_market=request.target_market,                                                    
            business_model=request.business_model,                                                  
            funding_ask=request.funding_ask,                                                        
            selected_vc_id=request.vc_id,                                                           
            selected_vc_name=vc_name,                                                               
            generated_pitch=pitch                                                                   
        )                                                                                           
                                                                                                    
        return PitchResponse(                                                                       
            pitch=pitch,                                                                            
            tailored_for=vc_name                                                                    
        )                                                                                           
    except Exception as e:                                                                          
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-pdf")                                                                          
def create_pitch_pdf(request: PDFRequest):                                                          
    """Generate a PDF from the pitch content."""                                                    
    try:                                                                                            
        pdf_buffer = generate_pitch_pdf(                                                            
            pitch_content=request.pitch_content,                                                    
            startup_name=request.startup_name,                                                      
            industry=request.industry,                                                              
            tailored_for=request.tailored_for                                                       
        )                                                                                           
                                                                                                    
        filename = f"{request.startup_name.replace(' ', '_')}_pitch.pdf"                            
                                                                                                    
        return StreamingResponse(                                                                   
            pdf_buffer,                                                                             
            media_type="application/pdf",                                                           
            headers={"Content-Disposition": f"attachment; filename={filename}"}                     
        )                                                                                           
    except Exception as e:                                                                          
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")                                         
                                                                                                    
                                                                                                    
# =================== MEMORY ENDPOINTS =======================                                      
                                                                                                    
@app.get("/memory/status", response_model=MemoryStatusResponse)                                     
def get_memory_status():                                                                            
    """Get overview of stored memory."""                                                            
    pitches = get_recent_pitches(limit=100)                                                         
    documents = get_recent_documents(limit=100)                                                     
    frequent_vcs = get_frequently_selected_vcs(limit=5)                                             
    prev_vc_ids = get_previously_selected_vc_ids()                                                  
                                                                                                    
    return MemoryStatusResponse(                                                                    
        recent_pitches=len(pitches),                                                                
        recent_documents=len(documents),                                                            
        frequently_selected_vcs=[FrequentVC(**vc) for vc in frequent_vcs],                          
        previously_selected_vc_ids=prev_vc_ids                                                      
    )                                                                                               
                                                                                                    
                                                                                                    
@app.get("/memory/pitches")                                                                         
def get_pitch_history(limit: int = 10):                                                             
    """Get recent pitch history."""                                                                 
    pitches = get_recent_pitches(limit=limit)                                                       
    return {"pitches": pitches}                                                                     
                                                                                                    
                                                                                                    
@app.get("/memory/pitches/{pitch_id}")                                                              
def get_saved_pitch(pitch_id: int):                                                                 
    """Get a specific saved pitch."""                                                               
    pitch = get_pitch_by_id(pitch_id)                                                               
    if not pitch:                                                                                   
        raise HTTPException(status_code=404, detail="Pitch not found")                              
    return pitch                                                                                    
                                                                                                    
                                                                                                    
@app.get("/memory/documents")                                                                       
def get_document_history(limit: int = 5):                                                           
    """Get recent document history."""                                                              
    documents = get_recent_documents(limit=limit)                                                   
    return {"documents": documents}                                                                 
                                                                                                    
                                                                                                    
@app.get("/memory/latest-document")                                                                 
def get_last_document():                                                                            
    """Get the most recently uploaded document data."""                                             
    doc = get_latest_document()                                                                     
    if not doc:                                                                                     
        raise HTTPException(status_code=404, detail="No documents found")                           
    return doc