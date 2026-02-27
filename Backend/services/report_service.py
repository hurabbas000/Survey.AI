import io
import csv
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from bson import ObjectId
from reportlab.lib.pages import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from pptx import Presentation
from pptx.util import Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import base64

class ReportService:
    """Service for generating various types of reports from survey data"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=colors.darkblue
        )
    
    async def generate_pdf_report(self, survey_data: Dict[str, Any], responses_data: List[Dict[str, Any]], insights_data: Optional[Dict[str, Any]] = None) -> bytes:
        """Generate comprehensive PDF report"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        # Title Page
        story.append(Paragraph("Survey Report", self.title_style))
        story.append(Spacer(1, 12))
        story.append(Paragraph(f"Survey: {survey_data.get('title', 'N/A')}", self.styles['Heading2']))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", self.styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.heading_style))
        story.append(Spacer(1, 12))
        
        summary_text = f"""
        This report presents the findings from the survey "{survey_data.get('title', 'N/A')}" 
        conducted between {survey_data.get('created_at', 'N/A')} and {datetime.now().strftime('%Y-%m-%d')}.
        
        Total Responses: {len(responses_data)}
        Completion Rate: {self._calculate_completion_rate(responses_data):.1f}%
        """
        
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Survey Overview
        story.append(Paragraph("Survey Overview", self.heading_style))
        story.append(Spacer(1, 12))
        
        overview_data = [
            ['Metric', 'Value'],
            ['Survey Title', survey_data.get('title', 'N/A')],
            ['Survey Goal', survey_data.get('goal', 'N/A')],
            ['Total Questions', self._count_questions(survey_data)],
            ['Total Responses', len(responses_data)],
            ['Completion Rate', f"{self._calculate_completion_rate(responses_data):.1f}%"],
            ['Average Response Time', f"{self._calculate_avg_response_time(responses_data):.1f} seconds"]
        ]
        
        overview_table = Table(overview_data, colWidths=[3*inch, 3*inch])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(overview_table)
        story.append(Spacer(1, 20))
        
        # Response Analysis
        story.append(Paragraph("Response Analysis", self.heading_style))
        story.append(Spacer(1, 12))
        
        # Question-by-question analysis
        questions = self._extract_questions(survey_data)
        for i, question in enumerate(questions[:5]):  # Limit to first 5 questions for demo
            story.append(Paragraph(f"Question {i+1}: {question.get('text', 'N/A')}", self.styles['Heading3']))
            
            # Generate question statistics
            question_stats = self._analyze_question_responses(question, responses_data)
            
            if question.get('type') in ['mcq', 'multiple_choice']:
                # Create distribution table for MCQ
                dist_data = [['Option', 'Count', 'Percentage']]
                for option, count in question_stats.get('distribution', {}).items():
                    percentage = (count / len(responses_data) * 100) if responses_data else 0
                    dist_data.append([option, str(count), f"{percentage:.1f}%"])
                
                if dist_data:
                    dist_table = Table(dist_data, colWidths=[2*inch, 1*inch, 1*inch])
                    dist_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    story.append(dist_table)
            
            elif question.get('type') in ['rating', 'rating_star']:
                avg_rating = question_stats.get('average', 0)
                story.append(Paragraph(f"Average Rating: {avg_rating:.2f}/5.0", self.styles['Normal']))
            
            story.append(Spacer(1, 15))
        
        # AI Insights (if available)
        if insights_data:
            story.append(PageBreak())
            story.append(Paragraph("AI Insights", self.heading_style))
            story.append(Spacer(1, 12))
            
            # Themes
            themes = insights_data.get('themes', [])
            if themes:
                story.append(Paragraph("Key Themes Identified", self.styles['Heading3']))
                for theme in themes[:3]:  # Top 3 themes
                    story.append(Paragraph(f"• {theme.get('name', 'N/A')} ({theme.get('count', 0)} mentions)", self.styles['Normal']))
                    for example in theme.get('examples', [])[:2]:
                        story.append(Paragraph(f"  - \"{example}\"", self.styles['Italic']))
                story.append(Spacer(1, 12))
            
            # Recommendations
            recommendations = insights_data.get('recommendations', [])
            if recommendations:
                story.append(Paragraph("Recommendations", self.styles['Heading3']))
                for rec in recommendations[:3]:  # Top 3 recommendations
                    priority = rec.get('priority', 'Medium')
                    story.append(Paragraph(f"• {rec.get('action', 'N/A')} ({priority} Priority)", self.styles['Normal']))
                story.append(Spacer(1, 12))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    async def generate_csv_report(self, survey_data: Dict[str, Any], responses_data: List[Dict[str, Any]]) -> bytes:
        """Generate CSV export of all responses"""
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        questions = self._extract_questions(survey_data)
        header = ['Response ID', 'Respondent ID', 'Submitted At', 'Time Spent (seconds)']
        
        for question in questions:
            header.append(f"Q{question.get('question_id', '')}: {question.get('text', '')[:50]}")
        
        writer.writerow(header)
        
        # Write response data
        for response in responses_data:
            row = [
                str(response.get('_id', '')),
                str(response.get('respondent_id', '')),
                response.get('submitted_at', ''),
                response.get('time_spent_seconds', '')
            ]
            
            # Add answers for each question
            response_answers = {r.get('question_id'): r.get('answer') for r in response.get('responses', [])}
            
            for question in questions:
                answer = response_answers.get(question.get('question_id'), '')
                if isinstance(answer, list):
                    answer = ', '.join(str(a) for a in answer)
                row.append(str(answer))
            
            writer.writerow(row)
        
        return output.getvalue().encode('utf-8')
    
    async def generate_powerpoint_report(self, survey_data: Dict[str, Any], responses_data: List[Dict[str, Any]], insights_data: Optional[Dict[str, Any]] = None) -> bytes:
        """Generate PowerPoint presentation with key findings"""
        
        prs = Presentation()
        
        # Title Slide
        slide_layout = prs.slide_layouts[0]  # Title slide
        slide = prs.slides.add_slide(slide_layout)
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        
        title.text = f"Survey Report: {survey_data.get('title', 'N/A')}"
        subtitle.text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"
        
        # Executive Summary Slide
        slide_layout = prs.slide_layouts[1]  # Title and content
        slide = prs.slides.add_slide(slide_layout)
        title = slide.shapes.title
        content = slide.placeholders[1]
        
        title.text = "Executive Summary"
        
        summary_text = f"""
        • Total Responses: {len(responses_data)}
        • Completion Rate: {self._calculate_completion_rate(responses_data):.1f}%
        • Average Response Time: {self._calculate_avg_response_time(responses_data):.1f} seconds
        • Survey Period: {survey_data.get('created_at', 'N/A')} to {datetime.now().strftime('%Y-%m-%d')}
        """
        
        content.text = summary_text
        
        # Key Questions Analysis Slides
        questions = self._extract_questions(survey_data)
        for i, question in enumerate(questions[:3]):  # Top 3 questions
            slide_layout = prs.slide_layouts[1]
            slide = prs.slides.add_slide(slide_layout)
            title = slide.shapes.title
            content = slide.placeholders[1]
            
            title.text = f"Question {i+1}: {question.get('text', 'N/A')[:50]}"
            
            # Add chart for MCQ questions
            if question.get('type') in ['mcq', 'multiple_choice']:
                question_stats = self._analyze_question_responses(question, responses_data)
                distribution = question_stats.get('distribution', {})
                
                if distribution:
                    # Create bar chart
                    fig, ax = plt.subplots(figsize=(8, 6))
                    options = list(distribution.keys())
                    counts = list(distribution.values())
                    
                    ax.bar(options, counts, color='skyblue')
                    ax.set_title('Response Distribution')
                    ax.set_xlabel('Options')
                    ax.set_ylabel('Count')
                    plt.xticks(rotation=45)
                    plt.tight_layout()
                    
                    # Save chart to temporary file
                    chart_buffer = io.BytesIO()
                    plt.savefig(chart_buffer, format='png', dpi=300, bbox_inches='tight')
                    chart_buffer.seek(0)
                    
                    # Add to slide
                    slide.shapes.add_picture(chart_buffer, Inches(1), Inches(2), width=Inches(8), height=Inches(4.5))
                    plt.close()
            
            else:
                # Add text summary for other question types
                question_stats = self._analyze_question_responses(question, responses_data)
                summary = f"Response Summary:\n"
                
                if question.get('type') in ['rating', 'rating_star']:
                    avg = question_stats.get('average', 0)
                    summary += f"• Average Rating: {avg:.2f}/5.0\n"
                
                summary += f"• Total Responses: {question_stats.get('total_responses', 0)}\n"
                summary += f"• Skip Rate: {question_stats.get('skip_rate', 0):.1f}%"
                
                content.text = summary
        
        # AI Insights Slide
        if insights_data:
            slide_layout = prs.slide_layouts[1]
            slide = prs.slides.add_slide(slide_layout)
            title = slide.shapes.title
            content = slide.placeholders[1]
            
            title.text = "AI Insights"
            
            insights_text = ""
            
            # Add themes
            themes = insights_data.get('themes', [])
            if themes:
                insights_text += "Key Themes:\n"
                for theme in themes[:3]:
                    insights_text += f"• {theme.get('name', 'N/A')}: {theme.get('count', 0)} mentions\n"
                insights_text += "\n"
            
            # Add recommendations
            recommendations = insights_data.get('recommendations', [])
            if recommendations:
                insights_text += "Top Recommendations:\n"
                for rec in recommendations[:3]:
                    priority = rec.get('priority', 'Medium')
                    insights_text += f"• {rec.get('action', 'N/A')} ({priority} Priority)\n"
            
            content.text = insights_text
        
        # Save presentation to buffer
        buffer = io.BytesIO()
        prs.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _calculate_completion_rate(self, responses_data: List[Dict[str, Any]]) -> float:
        """Calculate survey completion rate"""
        if not responses_data:
            return 0.0
        
        completed = len([r for r in responses_data if r.get('is_completed', True)])
        return (completed / len(responses_data)) * 100
    
    def _calculate_avg_response_time(self, responses_data: List[Dict[str, Any]]) -> float:
        """Calculate average response time"""
        times = [r.get('time_spent_seconds', 0) for r in responses_data if r.get('time_spent_seconds')]
        return sum(times) / len(times) if times else 0.0
    
    def _count_questions(self, survey_data: Dict[str, Any]) -> int:
        """Count total questions in survey"""
        count = 0
        sections = survey_data.get('sections', [])
        for section in sections:
            count += len(section.get('questions', []))
        return count
    
    def _extract_questions(self, survey_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract all questions from survey"""
        questions = []
        sections = survey_data.get('sections', [])
        for section in sections:
            questions.extend(section.get('questions', []))
        return questions
    
    def _analyze_question_responses(self, question: Dict[str, Any], responses_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze responses for a specific question"""
        question_id = question.get('question_id')
        question_type = question.get('type')
        
        # Extract answers for this question
        answers = []
        for response in responses_data:
            response_answers = response.get('responses', [])
            for ra in response_answers:
                if ra.get('question_id') == question_id:
                    answers.append(ra.get('answer'))
        
        total_responses = len([a for a in answers if a is not None])
        skip_rate = ((len(responses_data) - total_responses) / len(responses_data) * 100) if responses_data else 0
        
        analysis = {
            'total_responses': total_responses,
            'skip_rate': skip_rate
        }
        
        # Type-specific analysis
        if question_type in ['mcq', 'multiple_choice']:
            distribution = {}
            for answer in answers:
                if answer:
                    distribution[answer] = distribution.get(answer, 0) + 1
            analysis['distribution'] = distribution
        
        elif question_type in ['rating', 'rating_star']:
            numeric_answers = [a for a in answers if isinstance(a, (int, float))]
            if numeric_answers:
                analysis['average'] = sum(numeric_answers) / len(numeric_answers)
                analysis['min'] = min(numeric_answers)
                analysis['max'] = max(numeric_answers)
        
        return analysis

# Global report service instance
report_service = ReportService()
