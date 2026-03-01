"""
Générateur de documentation PDF pour l'API Campus Afrique.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import re


def extract_full_description(operation: dict) -> str:
    """
    Extraire la description complète incluant la docstring formatée.
    
    Args:
        operation (dict): Opération OpenAPI
        
    Returns:
        str: Description complète formatée
    """
    # Récupérer la description complète
    description = operation.get('description', '')
    summary = operation.get('summary', '')
    
    # Si la description contient déjà tout le contenu, l'utiliser
    if description and len(description) > len(summary):
        return description
    
    # Sinon, combiner summary et description
    if summary and description:
        return f"{summary}\n\n{description}"
    
    return summary or description or "Aucune description disponible"


def format_docstring_sections(description: str) -> list:
    """
    Formater les sections de la docstring (Args, Returns, Raises, etc.).
    
    Args:
        description (str): Description complète
        
    Returns:
        list: Liste de paragraphes formatés
    """
    paragraphs = []
    
    # Diviser par sections
    sections = re.split(r'\n\s*(Args:|Returns:|Raises:|Parameters:|Example:|Note:)', description)
    
    for i, section in enumerate(sections):
        if section.strip() in ['Args:', 'Returns:', 'Raises:', 'Parameters:', 'Example:', 'Note:']:
            # C'est un titre de section
            paragraphs.append(('section_title', section.strip()))
        elif section.strip():
            # C'est du contenu
            paragraphs.append(('content', section.strip()))
    
    return paragraphs


def generate_api_pdf(openapi_schema: dict, output_path: str) -> str:
    """
    Générer un PDF de documentation API à partir du schéma OpenAPI.
    
    Args:
        openapi_schema (dict): Schéma OpenAPI complet
        output_path (str): Chemin du fichier PDF de sortie
        
    Returns:
        str: Chemin du fichier PDF généré
    """
    # Créer le document
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=30
    )
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Style personnalisé pour le titre
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Style pour les sections
    section_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#3498db'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    # Style pour les endpoints
    endpoint_style = ParagraphStyle(
        'EndpointStyle',
        parent=styles['Normal'],
        fontSize=11,
        textColor=colors.HexColor('#27ae60'),
        spaceAfter=5,
        fontName='Helvetica-Bold'
    )
    
    # Construire le contenu
    story = []
    
    # === PAGE DE GARDE ===
    info = openapi_schema.get('info', {})
    
    story.append(Spacer(1, 2*inch))
    story.append(Paragraph(info.get('title', 'API Documentation'), title_style))
    story.append(Spacer(1, 0.3*inch))
    
    version = info.get('version', '1.0.0')
    story.append(Paragraph(f"Version {version}", section_style))
    story.append(Spacer(1, 0.2*inch))
    
    description = info.get('description', '')
    if description:
        story.append(Paragraph(description, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
    
    date_str = datetime.now().strftime('%d/%m/%Y à %H:%M')
    story.append(Paragraph(f"Généré le {date_str}", styles['Normal']))
    
    story.append(PageBreak())
    
    # === INFORMATIONS GÉNÉRALES ===
    story.append(Paragraph("Informations générales", section_style))
    story.append(Spacer(1, 0.1*inch))
    
    info_data = [
        ["Titre", info.get('title', 'N/A')],
        ["Version", info.get('version', 'N/A')],
    ]
    
    if 'contact' in info:
        contact = info['contact']
        if 'name' in contact:
            info_data.append(["Contact", contact['name']])
        if 'email' in contact:
            info_data.append(["Email", contact['email']])
    
    info_table = Table(info_data, colWidths=[2*inch, 4*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    story.append(info_table)
    story.append(Spacer(1, 0.3*inch))
    
    # === SERVEURS ===
    story.append(Paragraph("Serveurs", section_style))
    story.append(Spacer(1, 0.1*inch))
    
    servers = openapi_schema.get('servers', [])
    if servers:
        server_data = [["URL", "Description"]]
        for server in servers:
            server_data.append([
                server.get('url', 'N/A'),
                server.get('description', '')
            ])
        
        server_table = Table(server_data, colWidths=[3*inch, 3*inch])
        server_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(server_table)
    else:
        story.append(Paragraph("Aucun serveur défini", styles['Normal']))
    
    story.append(PageBreak())
    
    # === ENDPOINTS ===
    story.append(Paragraph("Endpoints disponibles", section_style))
    story.append(Spacer(1, 0.2*inch))
    
    paths = openapi_schema.get('paths', {})
    
    # Organiser par tags
    endpoints_by_tag = {}
    for path, path_item in paths.items():
        for method in ['get', 'post', 'put', 'delete', 'patch']:
            if method in path_item:
                operation = path_item[method]
                tags = operation.get('tags', ['Sans catégorie'])
                for tag in tags:
                    if tag not in endpoints_by_tag:
                        endpoints_by_tag[tag] = []
                    endpoints_by_tag[tag].append({
                        'path': path,
                        'method': method.upper(),
                        'operation': operation
                    })
    
    # Générer la documentation par tag
    for tag in sorted(endpoints_by_tag.keys()):
        story.append(Paragraph(f"Catégorie: {tag}", section_style))
        story.append(Spacer(1, 0.1*inch))
        
        for endpoint in endpoints_by_tag[tag]:
            # Méthode et chemin
            method_text = f"<font color='#27ae60'><b>{endpoint['method']}</b></font> {endpoint['path']}"
            story.append(Paragraph(method_text, endpoint_style))
            
            # Description complète (docstring)
            operation = endpoint['operation']
            full_description = extract_full_description(operation)
            
            if full_description:
                # Afficher la description complète
                story.append(Spacer(1, 0.05*inch))
                
                # Diviser la description en lignes et formater
                lines = full_description.split('\n')
                for line in lines:
                    line = line.strip()
                    if line:
                        # Détecter les sections spéciales (Args:, Returns:, etc.)
                        if line.endswith(':') and line.split(':')[0] in ['Args', 'Returns', 'Raises', 'Parameters', 'Example', 'Note', 'Description']:
                            # Titre de section en gras
                            story.append(Paragraph(f"<b>{line}</b>", styles['Normal']))
                        elif line.startswith('-') or line.startswith('*'):
                            # Liste à puces
                            story.append(Paragraph(f"&nbsp;&nbsp;&nbsp;&nbsp;{line}", styles['Normal']))
                        else:
                            # Texte normal
                            story.append(Paragraph(line, styles['Normal']))
                
                story.append(Spacer(1, 0.05*inch))
            
            # Paramètres
            parameters = operation.get('parameters', [])
            if parameters:
                story.append(Spacer(1, 0.05*inch))
                story.append(Paragraph("<b>Paramètres:</b>", styles['Normal']))
                
                param_data = [["Nom", "Type", "Requis", "Description"]]
                for param in parameters:
                    desc = param.get('description', '')
                    if len(desc) > 40:
                        desc = desc[:40] + '...'
                    param_data.append([
                        param.get('name', 'N/A'),
                        param.get('in', 'N/A'),
                        'Oui' if param.get('required', False) else 'Non',
                        desc
                    ])
                
                param_table = Table(param_data, colWidths=[1.2*inch, 0.8*inch, 0.8*inch, 3*inch])
                param_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ecf0f1')),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('LEFTPADDING', (0, 0), (-1, -1), 5),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ]))
                
                story.append(param_table)
            
            # Réponses
            responses = operation.get('responses', {})
            if responses:
                story.append(Spacer(1, 0.05*inch))
                story.append(Paragraph("<b>Réponses:</b>", styles['Normal']))
                
                response_data = [["Code", "Description"]]
                for code, response in responses.items():
                    desc = response.get('description', '')
                    if len(desc) > 60:
                        desc = desc[:60] + '...'
                    response_data.append([code, desc])
                
                response_table = Table(response_data, colWidths=[1*inch, 5*inch])
                response_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ecf0f1')),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('LEFTPADDING', (0, 0), (-1, -1), 5),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ]))
                
                story.append(response_table)
            
            story.append(Spacer(1, 0.15*inch))
        
        story.append(Spacer(1, 0.2*inch))
    
    # Générer le PDF
    doc.build(story)
    
    return output_path
