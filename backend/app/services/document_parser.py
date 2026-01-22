import os
from io import BytesIO
from PyPDF2 import PdfReader
from docx import Document
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def extract_text_from_pdf(file_bytes: bytes) -> str:                                  
      """Extract text content from PDF file."""                                         
      pdf_file = BytesIO(file_bytes)                                                    
      reader = PdfReader(pdf_file)                                                      
                                                                                        
      text = ""                                                                         
      for page in reader.pages:                                                         
          text += page.extract_text() + "\n"                                            
                                                                                        
      return text.strip()                                                               
                                                                                        
                                                                                        
def extract_text_from_docx(file_bytes: bytes) -> str:                                 
    """Extract text content from DOCX file."""                                        
    docx_file = BytesIO(file_bytes)                                                   
    doc = Document(docx_file)                                                         
                                                                                    
    text = ""                                                                         
    for paragraph in doc.paragraphs:                                                  
        text += paragraph.text + "\n"                                                 
                                                                                    
    for table in doc.tables:                                                          
        for row in table.rows:                                                        
            for cell in row.cells:                                                    
                text += cell.text + " "                                               
            text += "\n"                                                              
                                                                                    
    return text.strip()                                                               
                                                                                    
                                                                                    
def extract_text_from_file(file_bytes: bytes, filename: str) -> str:                  
    """Extract text from uploaded file based on extension."""                         
    filename_lower = filename.lower()                                                 
                                                                                    
    if filename_lower.endswith('.pdf'):                                               
        return extract_text_from_pdf(file_bytes)                                      
    elif filename_lower.endswith('.docx'):                                            
        return extract_text_from_docx(file_bytes)                                     
    elif filename_lower.endswith('.txt'):                                             
        return file_bytes.decode('utf-8')                                             
    else:                                                                             
        raise ValueError(f"Unsupported file type: {filename}")                        
                                                                                    
                                                                                    
def analyze_document_with_ai(document_text: str) -> dict:                             
    """Use AI to extract structured startup information from document."""             
                                                                                    
    prompt = f"""Analyze the following business document and extract structured       
information.                                                                          
Return a JSON object with these exact fields (use empty string if not found):         
                                                                                    
{{                                                                                    
    "startup_name": "Name of the startup/company",                                    
    "industry": "Primary industry (e.g., FinTech, HealthTech, SaaS, AI/ML)",          
    "problem": "The problem being solved (2-3 sentences)",                            
    "solution": "The proposed solution (2-3 sentences)",                              
    "target_market": "Target market description",                                     
    "business_model": "How the business makes money",                                 
    "funding_ask": "Funding amount being requested",                                  
    "traction": "Any metrics, users, revenue mentioned",                              
    "team": "Team information if mentioned",                                          
    "summary": "Brief 2-sentence summary of the business"                             
}}                                                                                    
                                                                                    
DOCUMENT:                                                                             
{document_text[:8000]}                                                                
                                                                                    
Return ONLY the JSON object, no additional text."""                                   
                                                                                    
    response = client.chat.completions.create(                                        
        model="gpt-4o-mini",                                                          
        messages=[                                                                    
            {"role": "system", "content": "You are an expert at analyzing business documents and extracting structured information. Always return valid JSON."},         
            {"role": "user", "content": prompt}                                       
        ],                                                                            
        temperature=0.3,                                                              
        max_tokens=1500                                                               
    )                                                                                 
                                                                                    
    import json                                                                       
    try:                                                                              
        result = response.choices[0].message.content                                  
        if result.startswith("```"):                                                  
            result = result.split("```")[1]                                           
            if result.startswith("json"):                                             
                result = result[4:]                                                   
        result = result.strip()                                                       
        return json.loads(result)                                                     
    except json.JSONDecodeError:                                                      
        return {                                                                      
            "startup_name": "",                                                       
            "industry": "",                                                           
            "problem": "",                                                            
            "solution": "",                                                           
            "target_market": "",                                                      
            "business_model": "",                                                     
            "funding_ask": "",                                                        
            "traction": "",                                                           
            "team": "",                                                               
            "summary": ""                                                             
        }