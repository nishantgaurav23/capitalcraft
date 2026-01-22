import os                                                                                        
from openai import OpenAI                                                                        
from dotenv import load_dotenv                                                                   
from typing import Optional, Dict                                                                
                                                                                                
load_dotenv()                                                                                    
                                                                                                
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))                                             
                                                                                                
                                                                                                
def generate_pitch(                                                                              
    startup_name: str,                                                                           
    industry: str,                                                                               
    problem: str,                                                                                
    solution: str,                                                                               
    target_market: str,                                                                          
    business_model: str,                                                                         
    funding_ask: str,                                                                            
    vc_info: Optional[Dict] = None                                                               
) -> str:                                                                                        
    """Generate a VC pitch, optionally tailored for a specific VC."""                            
                                                                                                
    vc_context = ""                                                                              
    if vc_info:                                                                                  
        vc_context = f"""                                                                        
IMPORTANT: This pitch should be specifically tailored for {vc_info['name']}.                     
                                                                                                
VC Profile:                                                                                      
- Name: {vc_info['name']}                                                                        
- Focus Sectors: {', '.join(vc_info['focus_sectors'])}                                           
- Investment Stages: {', '.join(vc_info['stage'])}                                               
- Check Size: {vc_info['check_size']}                                                            
- Regions: {', '.join(vc_info['regions'])}                                                       
- Investment Thesis: {vc_info['investment_thesis']}                                              
- Notable Portfolio: {', '.join(vc_info['portfolio'])}                                           
                                                                                                
Tailor the pitch to:                                                                             
1. Align with their investment thesis                                                            
2. Reference relevant portfolio companies where appropriate                                      
3. Match their preferred check size and stage                                                    
4. Emphasize aspects that match their focus sectors                                              
"""                                                                                              
                                                                                                
    prompt = f"""You are an expert startup pitch consultant. Create a compelling,                
professional VC pitch for the following startup:                                                 
                                                                                                
**Startup Name:** {startup_name}                                                                 
**Industry:** {industry}                                                                         
**Problem:** {problem}                                                                           
**Solution:** {solution}                                                                         
**Target Market:** {target_market}                                                               
**Business Model:** {business_model}                                                             
**Funding Ask:** {funding_ask}                                                                   
                                                                                                
{vc_context}                                                                                     
                                                                                                
Generate a structured pitch that includes:                                                       
1. **Hook** - A compelling opening statement                                                     
2. **Problem** - The pain point you're solving                                                   
3. **Solution** - Your unique approach                                                           
4. **Market Opportunity** - Size and potential                                                   
5. **Business Model** - How you make money                                                       
6. **Traction** - Suggested metrics to highlight                                                 
7. **Team** - What to emphasize about the team                                                   
8. **The Ask** - Clear funding request and use of funds                                          
9. **Closing** - Memorable ending                                                                
                                                                                                
Make it persuasive, concise, and investor-ready."""                                              
                                                                                                
    response = client.chat.completions.create(                                                   
        model="gpt-4o-mini",                                                                     
        messages=[                                                                               
            {"role": "system", "content": "You are an expert startup pitch consultant who has helped hundreds of startups raise funding."},                                                    
            {"role": "user", "content": prompt}                                                  
        ],                                                                                       
        temperature=0.7,                                                                         
        max_tokens=2000                                                                          
    )                                                                                            
                                                                                                
    return response.choices[0].message.content