"""
Export utilities for conversation data
Handles PDF, JSON, and TXT export functionality
"""

import logging
from datetime import datetime
from typing import List, Dict
from io import BytesIO

logger = logging.getLogger(__name__)

# PDF export dependencies
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors                          # FIX (Bug 8): import colors module
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.units import inch
    PDF_EXPORT_AVAILABLE = True
except ImportError:
    PDF_EXPORT_AVAILABLE = False


# PDF EXPORT

def export_to_pdf(messages: List[Dict]) -> BytesIO:
    """
    Export conversation to PDF format.

    Args:
        messages: List of message dictionaries

    Returns:
        BytesIO buffer containing PDF

    Raises:
        ImportError: If reportlab is not installed
        ValueError: If messages list is empty or invalid
        IOError: If PDF generation fails
    """
    if not PDF_EXPORT_AVAILABLE:
        raise ImportError("reportlab not installed. Install with: pip install reportlab")

    if not messages:
        raise ValueError("Cannot export empty conversation to PDF")

    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()

        # reportlab requires Color objects, NOT raw hex strings.
        # Use colors.HexColor('#xxxxxx') everywhere a color is needed.
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#4f46e5'),
            spaceAfter=30
        )

        user_style = ParagraphStyle(
            'UserMessage',
            parent=styles['Normal'],
            fontSize=11,
            leftIndent=20,
            rightIndent=20,
            spaceAfter=12,
            textColor=colors.HexColor('#0f172a') 
        )

        assistant_style = ParagraphStyle(
            'AssistantMessage',
            parent=styles['Normal'],
            fontSize=11,
            leftIndent=20,
            rightIndent=20,
            spaceAfter=12,
            textColor=colors.HexColor('#4f46e5')  
        )

        # Build PDF content
        story = []

        # Title
        story.append(Paragraph("AI Career Consultant - Conversation Export", title_style))
        story.append(Paragraph(
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles['Normal']
        ))
        story.append(Spacer(1, 0.5 * inch))

        # Messages
        for msg in messages:
            content = msg['content'].replace('<', '&lt;').replace('>', '&gt;')

            if msg['role'] == 'user':
                story.append(Paragraph("<b>USER:</b>", user_style))
                story.append(Paragraph(content, user_style))
            else:
                story.append(Paragraph("<b>ASSISTANT:</b>", assistant_style))
                story.append(Paragraph(content, assistant_style))

            story.append(Spacer(1, 0.2 * inch))

        doc.build(story)
        buffer.seek(0)
        return buffer

    except (KeyError, AttributeError) as e:
        logger.error(f"[pdf_export] invalid message format: {e}")
        raise ValueError(f"Invalid message format in conversation: {e}")
    except IOError as e:
        logger.error(f"[pdf_export] IO error during PDF generation: {e}")
        raise IOError(f"Failed to generate PDF: {e}")
    except Exception as e:
        logger.error(f"[pdf_export] unexpected error: {e}")
        raise