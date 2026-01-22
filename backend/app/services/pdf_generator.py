from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from typing import Optional

def generate_pitch_pdf(                                                                             
      pitch_content: str,                                                                             
      startup_name: str,                                                                              
      industry: str,                                                                                  
      tailored_for: Optional[str] = None                                                              
  ) -> BytesIO:                                                                                       
      """Generate a PDF document from the pitch content."""                                           
                                                                                                      
      buffer = BytesIO()                                                                              
      doc = SimpleDocTemplate(                                                                        
          buffer,                                                                                     
          pagesize=letter,                                                                            
          rightMargin=72,                                                                             
          leftMargin=72,                                                                              
          topMargin=72,                                                                               
          bottomMargin=72                                                                             
      )                                                                                               
                                                                                                      
      # Custom styles                                                                                 
      styles = getSampleStyleSheet()                                                                  
                                                                                                      
      # Title style                                                                                   
      title_style = ParagraphStyle(                                                                   
          'CustomTitle',                                                                              
          parent=styles['Heading1'],                                                                  
          fontSize=28,                                                                                
          textColor=HexColor('#1a1a2e'),                                                              
          spaceAfter=20,                                                                              
          alignment=TA_CENTER,                                                                        
          fontName='Helvetica-Bold'                                                                   
      )                                                                                               
                                                                                                      
      # Subtitle style                                                                                
      subtitle_style = ParagraphStyle(                                                                
          'CustomSubtitle',                                                                           
          parent=styles['Normal'],                                                                    
          fontSize=14,                                                                                
          textColor=HexColor('#666666'),                                                              
          spaceAfter=30,                                                                              
          alignment=TA_CENTER                                                                         
      )                                                                                               
                                                                                                      
      # Section header style                                                                          
      section_style = ParagraphStyle(                                                                 
          'SectionHeader',                                                                            
          parent=styles['Heading2'],                                                                  
          fontSize=14,                                                                                
          textColor=HexColor('#00a8cc'),                                                              
          spaceBefore=20,                                                                             
          spaceAfter=10,                                                                              
          fontName='Helvetica-Bold'                                                                   
      )                                                                                               
                                                                                                      
      # Body style                                                                                    
      body_style = ParagraphStyle(                                                                    
          'CustomBody',                                                                               
          parent=styles['Normal'],                                                                    
          fontSize=11,                                                                                
          textColor=HexColor('#333333'),                                                              
          spaceAfter=12,                                                                              
          leading=16                                                                                  
      )                                                                                               
                                                                                                      
      # Footer style                                                                                  
      footer_style = ParagraphStyle(                                                                  
          'Footer',                                                                                   
          parent=styles['Normal'],                                                                    
          fontSize=9,                                                                                 
          textColor=HexColor('#999999'),                                                              
          alignment=TA_CENTER,                                                                        
          spaceBefore=40                                                                              
      )                                                                                               
                                                                                                      
      # Build document content                                                                        
      story = []                                                                                      
                                                                                                      
      # Title                                                                                         
      story.append(Paragraph(startup_name, title_style))                                              
                                                                                                      
      # Subtitle                                                                                      
      subtitle_text = f"{industry} | Investor Pitch"                                                  
      if tailored_for:                                                                                
          subtitle_text += f" | Prepared for {tailored_for}"                                          
      story.append(Paragraph(subtitle_text, subtitle_style))                                          
                                                                                                      
      # Divider line                                                                                  
      story.append(Spacer(1, 10))                                                                     
                                                                                                      
      # Process pitch content                                                                         
      lines = pitch_content.split('\n')                                                               
                                                                                                      
      for line in lines:                                                                              
          line = line.strip()                                                                         
          if not line:                                                                                
              story.append(Spacer(1, 6))                                                              
              continue                                                                                
                                                                                                      
          # Check if it's a section header (starts with ** or number followed by .)                   
          if line.startswith('**') and line.endswith('**'):                                           
              # Remove ** markers                                                                     
              header_text = line.replace('**', '').strip()                                            
              story.append(Paragraph(header_text, section_style))                                     
          elif line.startswith('#'):                                                                  
              # Markdown header                                                                       
              header_text = line.lstrip('#').strip()                                                  
              story.append(Paragraph(header_text, section_style))                                     
          elif any(line.startswith(f"{i}.") for i in range(1, 10)) and '**' in line:                  
              # Numbered section like "1. **Hook**"                                                   
              parts = line.split('**')                                                                
              if len(parts) >= 2:                                                                     
                  header_text = parts[1].strip()                                                      
                  story.append(Paragraph(header_text, section_style))                                 
                  if len(parts) > 2:                                                                  
                      body_text = parts[2].strip().lstrip('-').lstrip(':').strip()                    
                      if body_text:                                                                   
                          story.append(Paragraph(body_text, body_style))                              
          else:                                                                                       
              # Regular paragraph                                                                     
              # Clean up markdown bold                                                                
              clean_line = line.replace('**', '')                                                     
              story.append(Paragraph(clean_line, body_style))                                         
                                                                                                      
      # Footer                                                                                        
      story.append(Spacer(1, 30))                                                                     
      story.append(Paragraph("Generated by CapitalCraft - AI-Powered VC Pitch Generator",             
  footer_style))                                                                                      
                                                                                                      
      # Build PDF                                                                                     
      doc.build(story)                                                                                
      buffer.seek(0)                                                                                  
                                                                                                      
      return buffer