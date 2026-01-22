import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict

# Database path
DB_PATH = Path(__file__).parent.parent.parent / "memory.db"

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def initialize_memory_db():                                                                         
      """Initialize the memory database with tables."""                                               
      conn = get_connection()                                                                         
      cursor = conn.cursor()                                                                          
                                                                                                      
      # Episodic Memory - Past pitches and sessions                                                   
      cursor.execute("""                                                                              
          CREATE TABLE IF NOT EXISTS episodic_memory (                                                
              id INTEGER PRIMARY KEY AUTOINCREMENT,                                                   
              session_id TEXT,                                                                        
              startup_name TEXT,                                                                      
              industry TEXT,                                                                          
              problem TEXT,                                                                           
              solution TEXT,                                                                          
              target_market TEXT,                                                                     
              business_model TEXT,                                                                    
              funding_ask TEXT,                                                                       
              selected_vc_id TEXT,                                                                    
              selected_vc_name TEXT,                                                                  
              generated_pitch TEXT,                                                                   
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP                                          
          )                                                                                           
      """)                                                                                            
                                                                                                      
      # Semantic Memory - Uploaded documents                                                          
      cursor.execute("""                                                                              
          CREATE TABLE IF NOT EXISTS semantic_memory (                                                
              id INTEGER PRIMARY KEY AUTOINCREMENT,                                                   
              document_name TEXT,                                                                     
              document_type TEXT,                                                                     
              extracted_data TEXT,                                                                    
              raw_text TEXT,                                                                          
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP                                          
          )                                                                                           
      """)                                                                                            
                                                                                                      
      # VC Selection History                                                                          
      cursor.execute("""                                                                              
          CREATE TABLE IF NOT EXISTS vc_selection_history (                                           
              id INTEGER PRIMARY KEY AUTOINCREMENT,                                                   
              vc_id TEXT,                                                                             
              vc_name TEXT,                                                                           
              times_selected INTEGER DEFAULT 1,                                                       
              last_selected TIMESTAMP DEFAULT CURRENT_TIMESTAMP                                       
          )                                                                                           
      """)                                                                                            
                                                                                                      
      conn.commit()                                                                                   
      conn.close()                                                                                    
      print("Memory database initialized")


def save_pitch_session(                                                                             
      session_id: str,                                                                                
      startup_name: str,                                                                              
      industry: str,                                                                                  
      problem: str,                                                                                   
      solution: str,                                                                                  
      target_market: str,                                                                             
      business_model: str,                                                                            
      funding_ask: str,                                                                               
      selected_vc_id: Optional[str],                                                                  
      selected_vc_name: Optional[str],                                                                
      generated_pitch: str                                                                            
  ) -> int:                                                                                           
      """Save a pitch generation session."""                                                          
      conn = get_connection()                                                                         
      cursor = conn.cursor()                                                                          
                                                                                                      
      cursor.execute("""                                                                              
          INSERT INTO episodic_memory                                                                 
          (session_id, startup_name, industry, problem, solution, target_market,                      
           business_model, funding_ask, selected_vc_id, selected_vc_name, generated_pitch)            
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)                                                    
      """, (session_id, startup_name, industry, problem, solution, target_market,                     
            business_model, funding_ask, selected_vc_id, selected_vc_name, generated_pitch))          
                                                                                                      
      pitch_id = cursor.lastrowid                                                                     
      conn.commit()                                                                                   
      conn.close()                                                                                    
      return pitch_id                                                                                 
                                                                                                      
                                                                                                      
def get_recent_pitches(limit: int = 10) -> List[Dict]:                                              
    """Get recent pitch sessions."""                                                                
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("""                                                                              
        SELECT * FROM episodic_memory                                                               
        ORDER BY created_at DESC                                                                    
        LIMIT ?                                                                                     
    """, (limit,))                                                                                  
                                                                                                    
    rows = cursor.fetchall()                                                                        
    conn.close()                                                                                    
                                                                                                    
    return [dict(row) for row in rows]                                                              
                                                                                                    
                                                                                                    
def get_pitch_by_id(pitch_id: int) -> Optional[Dict]:                                               
    """Get a specific pitch by ID."""                                                               
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("SELECT * FROM episodic_memory WHERE id = ?", (pitch_id,))                       
    row = cursor.fetchone()                                                                         
    conn.close()                                                                                    
                                                                                                    
    return dict(row) if row else None

# =================== SEMANTIC MEMORY ===================                                           
                                                                                                      
def save_document(                                                                                  
    document_name: str,                                                                             
    document_type: str,                                                                             
    extracted_data: Dict,                                                                           
    raw_text: str                                                                                   
) -> int:                                                                                           
    """Save uploaded document to semantic memory."""                                                
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("""                                                                              
        INSERT INTO semantic_memory (document_name, document_type, extracted_data, raw_text)        
        VALUES (?, ?, ?, ?)                                                                         
    """, (document_name, document_type, json.dumps(extracted_data), raw_text[:10000]))              
                                                                                                    
    doc_id = cursor.lastrowid                                                                       
    conn.commit()                                                                                   
    conn.close()                                                                                    
    return doc_id                                                                                   
                                                                                                    
                                                                                                    
def get_recent_documents(limit: int = 5) -> List[Dict]:                                             
    """Get recent uploaded documents."""                                                            
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("""                                                                              
        SELECT id, document_name, document_type, extracted_data, created_at                         
        FROM semantic_memory                                                                        
        ORDER BY created_at DESC                                                                    
        LIMIT ?                                                                                     
    """, (limit,))                                                                                  
                                                                                                    
    rows = cursor.fetchall()                                                                        
    conn.close()                                                                                    
                                                                                                    
    results = []                                                                                    
    for row in rows:                                                                                
        data = dict(row)                                                                            
        data['extracted_data'] = json.loads(data['extracted_data'])                                 
        results.append(data)                                                                        
                                                                                                    
    return results                                                                                  
                                                                                                    
                                                                                                    
def get_latest_document() -> Optional[Dict]:                                                        
    """Get the most recently uploaded document."""                                                  
    docs = get_recent_documents(limit=1)                                                            
    return docs[0] if docs else None                                                                
                                                                                                    
                                                                                                    
# =================== VC SELECTION HISTORY ===================                                      
                                                                                                    
def record_vc_selection(vc_id: str, vc_name: str):                                                  
    """Record when a VC is selected."""                                                             
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("SELECT times_selected FROM vc_selection_history WHERE vc_id = ?", (vc_id,))     
    row = cursor.fetchone()                                                                         
                                                                                                    
    if row:                                                                                         
        cursor.execute("""                                                                          
            UPDATE vc_selection_history                                                             
            SET times_selected = times_selected + 1, last_selected = CURRENT_TIMESTAMP              
            WHERE vc_id = ?                                                                         
        """, (vc_id,))                                                                              
    else:                                                                                           
        cursor.execute("""                                                                          
            INSERT INTO vc_selection_history (vc_id, vc_name)                                       
            VALUES (?, ?)                                                                           
        """, (vc_id, vc_name))                                                                      
                                                                                                    
    conn.commit()                                                                                   
    conn.close()                                                                                    
                                                                                                    
                                                                                                    
def get_frequently_selected_vcs(limit: int = 5) -> List[Dict]:                                      
    """Get most frequently selected VCs."""                                                         
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("""                                                                              
        SELECT vc_id, vc_name, times_selected, last_selected                                        
        FROM vc_selection_history                                                                   
        ORDER BY times_selected DESC, last_selected DESC                                            
        LIMIT ?                                                                                     
    """, (limit,))                                                                                  
                                                                                                    
    rows = cursor.fetchall()                                                                        
    conn.close()                                                                                    
                                                                                                    
    return [dict(row) for row in rows]                                                              
                                                                                                    
                                                                                                    
def get_previously_selected_vc_ids() -> List[str]:                                                  
    """Get list of previously selected VC IDs."""                                                   
    conn = get_connection()                                                                         
    cursor = conn.cursor()                                                                          
                                                                                                    
    cursor.execute("SELECT vc_id FROM vc_selection_history")                                        
    rows = cursor.fetchall()                                                                        
    conn.close()                                                                                    
                                                                                                    
    return [row['vc_id'] for row in rows]