import json                                                                                      
import os                                                                                        
import chromadb                                                                                  
from chromadb.utils import embedding_functions                                                   
from pathlib import Path                                                                         
from dotenv import load_dotenv                                                                   
                                                                                                
load_dotenv()                                                                                    
                                                                                                
# Initialize ChromaDB                                                                            
CHROMA_PATH = Path(__file__).parent.parent.parent / "chroma_db"                                  
client = chromadb.PersistentClient(path=str(CHROMA_PATH))                                        
                                                                                                
# Use OpenAI embeddings                                                                          
openai_ef = embedding_functions.OpenAIEmbeddingFunction(                                         
    api_key=os.getenv("OPENAI_API_KEY"),                                                         
    model_name="text-embedding-3-small"                                                          
)                                                                                                
                                                                                                
# Get or create collection with COSINE distance                                                  
vc_collection = client.get_or_create_collection(                                                 
    name="vc_database",                                                                          
    embedding_function=openai_ef,                                                                
    metadata={"hnsw:space": "cosine"}                                                            
)                                                                                                
                                                                                                
                                                                                                
def load_vc_data():                                                                              
    """Load VC data from JSON file."""                                                           
    data_path = Path(__file__).parent.parent / "data" / "vc_database.json"                       
    with open(data_path, "r") as f:                                                              
        return json.load(f)                                                                      
                                                                                                
                                                                                                
def initialize_vc_database():                                                                    
    """Initialize the vector database with VC data."""                                           
    if vc_collection.count() > 0:                                                                
        print(f"VC database already has {vc_collection.count()} entries")                        
        return                                                                                   
                                                                                                
    vc_data = load_vc_data()                                                                     
                                                                                                
    documents = []                                                                               
    metadatas = []                                                                               
    ids = []                                                                                     
                                                                                                
    for vc in vc_data["vcs"]:                                                                    
        doc_text = f"""                                                                          
        {vc['name']} is a venture capital firm.                                                  
        Focus sectors: {', '.join(vc['focus_sectors'])}.                                         
        Investment stages: {', '.join(vc['stage'])}.                                             
        Check size: {vc['check_size']}.                                                          
        Regions: {', '.join(vc['regions'])}.                                                     
        Investment thesis: {vc['investment_thesis']}                                             
        Portfolio companies: {', '.join(vc['portfolio'])}.                                       
        """                                                                                      
                                                                                                
        documents.append(doc_text)                                                               
        metadatas.append({                                                                       
            "id": vc["id"],                                                                      
            "name": vc["name"],                                                                  
            "sectors": ", ".join(vc["focus_sectors"]),                                           
            "stages": ", ".join(vc["stage"]),                                                    
            "check_size": vc["check_size"],                                                      
            "regions": ", ".join(vc["regions"]),                                                 
            "contact": vc["contact"]                                                             
        })                                                                                       
        ids.append(vc["id"])                                                                     
                                                                                                
    vc_collection.add(                                                                           
        documents=documents,                                                                     
        metadatas=metadatas,                                                                     
        ids=ids                                                                                  
    )                                                                                            
    print(f"Initialized VC database with {len(documents)} entries")                              
                                                                                                
                                                                                                
def calculate_feature_match(query: str, vc_metadata: dict, query_industry: str = None,           
query_stage: str = None) -> float:                                                               
    """Calculate explicit feature matching score."""                                             
    score = 0.0                                                                                  
    query_lower = query.lower()                                                                  
                                                                                                
    # Sector matching (40% of feature score)                                                     
    vc_sectors = vc_metadata["sectors"].lower()                                                  
    sector_keywords = ["saas", "fintech", "healthtech", "ai", "ml", "enterprise", "consumer",    
                        "deeptech", "cleantech", "edtech", "crypto", "web3", "biotech",           
"e-commerce"]                                                                                    
                                                                                                
    matched_sectors = 0                                                                          
    total_relevant = 0                                                                           
    for keyword in sector_keywords:                                                              
        if keyword in query_lower:                                                               
            total_relevant += 1                                                                  
            if keyword in vc_sectors:                                                            
                matched_sectors += 1                                                             
                                                                                                
    if total_relevant > 0:                                                                       
        score += 0.4 * (matched_sectors / total_relevant)                                        
    else:                                                                                        
        score += 0.2  # Base score if no specific sectors mentioned                              
                                                                                                
    # Direct industry match from filter                                                          
    if query_industry:                                                                           
        if query_industry.lower() in vc_sectors:                                                 
            score += 0.2                                                                         
                                                                                                
    # Stage matching (25% of feature score)                                                      
    vc_stages = vc_metadata["stages"].lower()                                                    
    stage_keywords = ["pre-seed", "seed", "series a", "series b", "growth"]                      
                                                                                                
    for keyword in stage_keywords:                                                               
        if keyword in query_lower or (query_stage and keyword in query_stage.lower()):           
            if keyword in vc_stages:                                                             
                score += 0.25                                                                    
                break                                                                            
                                                                                                
    # Region matching (15% of feature score)                                                     
    vc_regions = vc_metadata["regions"].lower()                                                  
    region_keywords = ["us", "usa", "india", "europe", "global", "asia", "israel"]               
                                                                                                
    for keyword in region_keywords:                                                              
        if keyword in query_lower:                                                               
            if keyword in vc_regions or "global" in vc_regions:                                  
                score += 0.15                                                                    
                break                                                                            
                                                                                                
    return min(score, 1.0)  # Cap at 1.0                                                         
                                                                                                
                                                                                                
def search_vcs(query: str, n_results: int = 5, industry: str = None, stage: str = None):         
    """Search for relevant VCs using hybrid scoring."""                                          
    results = vc_collection.query(                                                               
        query_texts=[query],                                                                     
        n_results=n_results,                                                                     
        include=["documents", "metadatas", "distances"]                                          
    )                                                                                            
                                                                                                
    vcs = []                                                                                     
                                                                                                
    for i in range(len(results["ids"][0])):                                                      
        # Semantic similarity (cosine): convert distance to similarity                           
        distance = results["distances"][0][i]                                                    
        semantic_score = max(0, 1 - distance)                                                    
                                                                                                
        # Feature matching score                                                                 
        feature_score = calculate_feature_match(                                                 
            query,                                                                               
            results["metadatas"][0][i],                                                          
            industry,                                                                            
            stage                                                                                
        )                                                                                        
                                                                                                
        # Hybrid score: 40% semantic + 60% feature matching                                      
        hybrid_score = (0.4 * semantic_score) + (0.6 * feature_score)                            
                                                                                                
        # Scale to 50-98% range for display (avoids 100% which seems unrealistic)                
        display_score = 0.50 + (hybrid_score * 0.48)                                             
                                                                                                
        vc = {                                                                                   
            "id": results["ids"][0][i],                                                          
            "name": results["metadatas"][0][i]["name"],                                          
            "sectors": results["metadatas"][0][i]["sectors"],                                    
            "stages": results["metadatas"][0][i]["stages"],                                      
            "check_size": results["metadatas"][0][i]["check_size"],                              
            "regions": results["metadatas"][0][i]["regions"],                                    
            "contact": results["metadatas"][0][i]["contact"],                                    
            "relevance_score": round(display_score, 2)                                           
        }                                                                                        
        vcs.append(vc)                                                                           
                                                                                                
    # Sort by relevance score descending                                                         
    vcs.sort(key=lambda x: x["relevance_score"], reverse=True)                                   
                                                                                                
    return vcs                                                                                   
                                                                                                
                                                                                                
def get_vc_by_id(vc_id: str):                                                                    
    """Get full VC details by ID."""                                                             
    vc_data = load_vc_data()                                                                     
    for vc in vc_data["vcs"]:                                                                    
        if vc["id"] == vc_id:                                                                    
            return vc                                                                            
    return None 