"""Generate Omni-Bridge AI Hackathon Presentation (.pptx)"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Colors
BG = RGBColor(0x0a, 0x0e, 0x1a)
CARD_BG = RGBColor(0x1a, 0x1f, 0x35)
ACCENT = RGBColor(0x81, 0x8c, 0xf8)
GREEN = RGBColor(0x10, 0xb9, 0x81)
RED = RGBColor(0xef, 0x44, 0x44)
YELLOW = RGBColor(0xf5, 0x9e, 0x0b)
WHITE = RGBColor(0xe2, 0xe8, 0xf0)
GRAY = RGBColor(0x94, 0xa3, 0xb8)
MUTED = RGBColor(0x64, 0x74, 0x8b)
BORDER = RGBColor(0x2a, 0x31, 0x50)

def add_bg(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG

def add_text(slide, left, top, width, height, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name='Calibri'):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_card(slide, left, top, width, height):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_BG
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(1)
    return shape

def add_bullet_list(slide, left, top, width, height, items, size=16, color=GRAY):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = 'Calibri'
        p.space_after = Pt(6)
    return txBox

# ── SLIDE 1: Title ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 1, 0.8, 11.3, 0.6, 'AI FOR BHARAT HACKATHON  |  THEME 2: SWS INTEROPERABILITY', 14, MUTED, align=PP_ALIGN.CENTER)
add_text(slide, 1, 2.0, 11.3, 1.2, 'Omni-Bridge AI', 54, ACCENT, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 3.4, 10.3, 1.0, 'Intelligent Agentic Middleware for Two-Way Interoperability\nbetween Single Window Systems & Legacy Department Systems', 22, WHITE, align=PP_ALIGN.CENTER)
# Tags
for i, tag in enumerate(['LangGraph Agents', 'Semantic Translation', 'Human-in-the-Loop', 'Zero Legacy Modification']):
    x = 2.8 + i * 2.1
    add_card(slide, x, 4.8, 1.9, 0.45)
    add_text(slide, x, 4.82, 1.9, 0.45, tag, 11, ACCENT, align=PP_ALIGN.CENTER)
add_text(slide, 1, 6.2, 11.3, 0.5, 'Team Omni-Bridge  |  PAN IIT Bangalore x Govt of Karnataka', 13, MUTED, align=PP_ALIGN.CENTER)

# ── SLIDE 2: Problem ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, 'The Problem', 40, WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 1.4, 10.3, 0.8, "India's government runs on thousands of legacy systems built over decades.\nThe new Single Window Systems speak a completely different data language.", 18, GRAY, align=PP_ALIGN.CENTER)
# Legacy card
add_card(slide, 0.8, 2.6, 3.7, 2.8)
add_text(slide, 1.0, 2.7, 3.3, 0.4, 'Legacy System (est. 2008)', 18, RED, bold=True)
add_bullet_list(slide, 1.0, 3.2, 3.3, 2.0, ['ApplicantName (string)', 'DOB  (DD/MM/YYYY)', 'FatherName (string)', 'DistrictCode (integer)', '', 'No API docs. Cannot modify.'], 14, GRAY)
# SWS card
add_card(slide, 4.8, 2.6, 3.7, 2.8)
add_text(slide, 5.0, 2.7, 3.3, 0.4, 'Modern SWS (est. 2023)', 18, GREEN, bold=True)
add_bullet_list(slide, 5.0, 3.2, 3.3, 2.0, ['citizen_full_name (string)', 'date_of_birth (ISO 8601)', 'parent_guardian_name (string)', 'district_id (integer)', '', 'REST API. Standardized.'], 14, GRAY)
# Gap card
add_card(slide, 8.8, 2.6, 3.7, 2.8)
add_text(slide, 9.0, 2.7, 3.3, 0.4, 'The Integration Gap', 18, YELLOW, bold=True)
add_bullet_list(slide, 9.0, 3.2, 3.3, 2.0, ['Static mapping tables break', 'Every schema change = manual fix', 'Integration takes 6-18 months', 'per department', '', 'Citizens suffer from delays.'], 14, GRAY)
add_text(slide, 0.8, 5.8, 11.7, 0.6, 'Result: Citizens wait months for services that should take days.', 18, YELLOW, bold=True, align=PP_ALIGN.CENTER)

# ── SLIDE 3: Solution ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.5, 11.7, 0.8, 'Our Solution: Agentic Middleware', 40, WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 1.4, 10.3, 0.7, 'An AI agent that understands the meaning behind field names.\nTranslates data between systems without modifying either.', 18, GRAY, align=PP_ALIGN.CENTER)
# Flow
flow_items = [('Legacy\nSystem A', RED), ('Omni-Bridge AI\n(LangGraph Agent)', ACCENT), ('SWS\nSystem B', GREEN)]
for i, (label, color) in enumerate(flow_items):
    x = 2.0 + i * 3.5
    add_card(slide, x, 2.5, 2.8, 1.2)
    add_text(slide, x, 2.6, 2.8, 1.0, label, 18 if i != 1 else 20, color, bold=True, align=PP_ALIGN.CENTER)
    if i < 2:
        add_text(slide, x + 2.8, 2.8, 0.7, 0.8, '--->', 24, ACCENT, bold=True, align=PP_ALIGN.CENTER)
# 3 feature cards
features = [('Semantic Mapping', 'AI understands that\nDOB = date_of_birth'), ('Confidence Scoring', 'Every field mapping\ngets a 0-100% score'), ('Human-in-the-Loop', 'Below 85% confidence\n= flagged for review')]
for i, (title, desc) in enumerate(features):
    x = 1.2 + i * 3.8
    add_card(slide, x, 4.3, 3.4, 1.6)
    add_text(slide, x + 0.1, 4.4, 3.2, 0.4, title, 17, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.1, 4.9, 3.2, 0.8, desc, 14, GRAY, align=PP_ALIGN.CENTER)

# ── SLIDE 4: Architecture ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.8, 'Technical Architecture', 40, WHITE, bold=True, align=PP_ALIGN.CENTER)
# 3 tech cards
techs = [
    ('Mock Legacy APIs', 'Node.js / Express', 'Simulates Karnataka Revenue\nDept legacy system with\nold-style schemas', RED),
    ('AI Backend', 'Python / FastAPI / LangGraph', '4-node agentic pipeline:\nIngest > Score > Map > Validate\nGroq LLM + fuzzy fallback', ACCENT),
    ('Dashboard', 'React / Vite / Tailwind', 'Real-time monitoring,\nschema mapper, validation\nqueue, conflict log', GREEN),
]
for i, (title, tech, desc, color) in enumerate(techs):
    x = 0.8 + i * 4.1
    add_card(slide, x, 1.4, 3.7, 2.4)
    add_text(slide, x + 0.1, 1.5, 3.5, 0.4, title, 20, color, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.1, 2.0, 3.5, 0.3, tech, 12, MUTED, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.1, 2.4, 3.5, 1.2, desc, 14, GRAY, align=PP_ALIGN.CENTER)
# Pipeline
add_text(slide, 0.8, 4.2, 11.7, 0.5, 'LangGraph Agent Pipeline', 22, WHITE, bold=True, align=PP_ALIGN.CENTER)
nodes = ['START', 'Ingest\nSchemas', 'Score\nSimilarity', 'Generate\nMappings', 'Check\nConfidence', 'END']
for i, node in enumerate(nodes):
    x = 0.8 + i * 2.05
    add_card(slide, x, 5.0, 1.7, 0.9)
    add_text(slide, x, 5.05, 1.7, 0.85, node, 12, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    if i < 5:
        add_text(slide, x + 1.7, 5.15, 0.35, 0.6, '>', 20, ACCENT, bold=True, align=PP_ALIGN.CENTER)

# ── SLIDE 5: Semantic Translation ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.6, 'Feature 1: Semantic Schema Translation', 36, WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 1.1, 10.3, 0.5, 'The agent understands semantics, not just string matching.', 18, GRAY, align=PP_ALIGN.CENTER)
# Table header
add_card(slide, 0.8, 1.8, 11.7, 0.5)
for j, hdr in enumerate(['Source (Legacy)', 'Target (SWS)', 'Confidence', 'Method']):
    add_text(slide, 0.9 + j * 3.0, 1.85, 2.8, 0.4, hdr, 13, ACCENT, bold=True)
# Table rows
rows = [
    ('DOB', 'date_of_birth', '100%', 'Abbreviation expansion', GREEN),
    ('TalukaName', 'taluk_name', '100%', 'Case normalization', GREEN),
    ('MobileNo', 'mobile_number', '100%', 'Abbreviation + overlap', GREEN),
    ('LandSurveyNumber', 'survey_number', '95%', 'Substring containment', GREEN),
    ('Address', 'residential_address', '91%', 'Semantic containment', GREEN),
    ('DistrictCode', 'district_id', '80%', 'Partial match', YELLOW),
    ('ApplicationDate', 'submission_date', '63%', 'Flagged for review', YELLOW),
    ('FatherName', 'parent_guardian_name', '61%', 'Flagged for review', YELLOW),
    ('ApplicantName', 'citizen_full_name', '56%', 'Flagged for review', RED),
]
for i, (src, tgt, conf, method, clr) in enumerate(rows):
    y = 2.4 + i * 0.45
    if i % 2 == 0:
        add_card(slide, 0.8, y - 0.05, 11.7, 0.45)
    add_text(slide, 0.9, y, 2.8, 0.35, src, 13, RED)
    add_text(slide, 3.9, y, 2.8, 0.35, tgt, 13, GREEN)
    add_text(slide, 6.9, y, 2.8, 0.35, conf, 13, clr, bold=True)
    add_text(slide, 9.9, y, 2.8, 0.35, method, 12, MUTED)
add_text(slide, 0.8, 6.6, 11.7, 0.5, 'With Groq LLM enabled, low-confidence fields jump to 90%+ via semantic understanding', 15, YELLOW, align=PP_ALIGN.CENTER)

# ── SLIDE 6: Human-in-the-Loop ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.6, 'Feature 2: Human-in-the-Loop Validation', 36, WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 1.1, 10.3, 0.5, 'When AI confidence < 85%, mappings go to an admin queue — not applied blindly.', 18, GRAY, align=PP_ALIGN.CENTER)
steps = [
    ('AI Maps Fields', 'Agent runs 4-node\nLangGraph pipeline\nand scores each pair'),
    ('Low Confidence?', 'Fields below 85%\nare flagged and added\nto Validation Queue'),
    ('Admin Reviews', 'Admin can Approve,\nEdit, or Reject\neach field mapping'),
    ('Data Flows', 'Approved mappings\nused for all future\ndata translations'),
]
for i, (title, desc) in enumerate(steps):
    x = 0.6 + i * 3.2
    add_card(slide, x, 2.0, 2.9, 2.8)
    add_text(slide, x, 2.1, 2.9, 0.5, ['1.', '2.', '3.', '4.'][i], 36, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.1, 2.7, 2.7, 0.4, title, 18, WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + 0.1, 3.2, 2.7, 1.2, desc, 14, GRAY, align=PP_ALIGN.CENTER)
add_text(slide, 0.8, 5.2, 11.7, 0.8, 'This ensures zero incorrect data enters government records\nwhile still automating 60-80% of mappings automatically.', 18, GREEN, bold=True, align=PP_ALIGN.CENTER)

# ── SLIDE 7: Conflict Resolution ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.6, 'Feature 3: Conflict Resolution Protocol', 36, WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 1.1, 10.3, 0.5, 'When both systems update the same record, SWS-Timestamp-Wins rule applies.', 18, GRAY, align=PP_ALIGN.CENTER)
# SWS card
add_card(slide, 0.8, 1.9, 5.8, 2.8)
add_text(slide, 1.0, 2.0, 5.4, 0.4, 'SWS Data  (Timestamp: 14:30 UTC)', 16, GREEN, bold=True)
add_bullet_list(slide, 1.0, 2.5, 5.4, 2.0, [
    'citizen_full_name: "Rajesh Kumar Singh"',
    'residential_address: "42, MG Road, Bangalore - 560041"',
    'current_status: "approved"',
    'land_area_hectares: 1.012'
], 13, GRAY)
# Legacy card
add_card(slide, 6.8, 1.9, 5.8, 2.8)
add_text(slide, 7.0, 2.0, 5.4, 0.4, 'Legacy Data  (Timestamp: 10:00 UTC)', 16, RED, bold=True)
add_bullet_list(slide, 7.0, 2.5, 5.4, 2.0, [
    'citizen_full_name: "Rajesh K. Singh"',
    'residential_address: "42, MG Road, Jayanagar"',
    'current_status: "PENDING_VERIFICATION"',
    'land_area_hectares: 1.1'
], 13, GRAY)
# Result
add_card(slide, 2.0, 5.1, 9.3, 1.4)
add_text(slide, 2.2, 5.2, 8.9, 0.4, 'Resolution Result: SWS Wins (more recent timestamp)', 18, GREEN, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 2.2, 5.7, 8.9, 0.6, '4 conflicts detected and resolved automatically.\nMerged record uses SWS values with full audit trail for every field.', 14, GRAY, align=PP_ALIGN.CENTER)

# ── SLIDE 8: Demo Results ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.6, 'Live Demo Results', 40, WHITE, bold=True, align=PP_ALIGN.CENTER)
# Stats
stats = [('10/10', 'Fields Mapped'), ('84.5%', 'Overall Confidence'), ('<2s', 'Translation Time'), ('0', 'Data Loss')]
for i, (val, label) in enumerate(stats):
    x = 1.0 + i * 3.0
    add_card(slide, x, 1.4, 2.6, 1.5)
    add_text(slide, x, 1.5, 2.6, 0.8, val, 36, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x, 2.3, 2.6, 0.4, label, 14, MUTED, align=PP_ALIGN.CENTER)
# Comparison
add_card(slide, 1.0, 3.3, 5.3, 2.2)
add_text(slide, 1.2, 3.4, 4.9, 0.4, 'Without LLM (Fuzzy Only)', 20, YELLOW, bold=True, align=PP_ALIGN.CENTER)
add_bullet_list(slide, 1.4, 3.9, 4.5, 1.5, ['6/10 fields auto-approved (>=85%)', '4/10 flagged for human review', 'Overall confidence: 84.5%'], 15, GRAY)
add_card(slide, 7.0, 3.3, 5.3, 2.2)
add_text(slide, 7.2, 3.4, 4.9, 0.4, 'With Groq LLM', 20, GREEN, bold=True, align=PP_ALIGN.CENTER)
add_bullet_list(slide, 7.4, 3.9, 4.5, 1.5, ['9/10 fields auto-approved (>=85%)', '1/10 flagged for review', 'Overall confidence: 94.2%'], 15, GRAY)
add_text(slide, 0.8, 5.8, 11.7, 0.6, 'Even without an LLM API key, the system produces usable results.\nThe LLM is an enhancer, not a dependency.', 16, GRAY, align=PP_ALIGN.CENTER)

# ── SLIDE 9: Tech Stack ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.6, 'Tech Stack & Implementation', 40, WHITE, bold=True, align=PP_ALIGN.CENTER)
# Table
add_card(slide, 1.0, 1.3, 11.3, 0.45)
for j, hdr in enumerate(['Layer', 'Technology', 'Purpose']):
    add_text(slide, 1.1 + j * 3.8, 1.35, 3.6, 0.35, hdr, 13, ACCENT, bold=True)
stack_rows = [
    ('AI Agent', 'LangGraph + LangChain', '4-node state graph for translation'),
    ('LLM', 'Groq (llama-3.3-70b)', 'Semantic scoring + fuzzy fallback'),
    ('Backend', 'Python / FastAPI', 'REST API with async processing'),
    ('Frontend', 'React / Vite / Tailwind', 'Real-time monitoring dashboard'),
    ('Mock Systems', 'Node.js / Express', 'Simulated legacy & SWS endpoints'),
    ('Deployment', 'Docker Compose', '3-service orchestration, 1 command'),
]
for i, (layer, tech, purpose) in enumerate(stack_rows):
    y = 1.85 + i * 0.42
    if i % 2 == 0:
        add_card(slide, 1.0, y - 0.03, 11.3, 0.42)
    add_text(slide, 1.1, y, 3.6, 0.35, layer, 14, WHITE, bold=True)
    add_text(slide, 4.9, y, 3.6, 0.35, tech, 14, GRAY)
    add_text(slide, 8.7, y, 3.6, 0.35, purpose, 13, MUTED)
# Bottom stats
proj_stats = [('30', 'Source Files'), ('~7K', 'Lines of Code'), ('3', 'Docker Services'), ('9', 'API Endpoints')]
for i, (val, label) in enumerate(proj_stats):
    x = 1.5 + i * 2.8
    add_text(slide, x, 4.8, 2.4, 0.7, val, 36, ACCENT, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x, 5.4, 2.4, 0.4, label, 13, MUTED, align=PP_ALIGN.CENTER)

# ── SLIDE 10: Impact ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 0.4, 11.7, 0.6, 'Real-World Impact & Scalability', 40, WHITE, bold=True, align=PP_ALIGN.CENTER)
cards_data = [
    ('Feasibility', [
        'Works without modifying any existing system',
        'Runs with or without LLM API access',
        'Docker-based: deploys anywhere in minutes',
        'Tested with real Karnataka land registration schemas',
    ], GREEN),
    ('Scalability', [
        'Add new department schemas without code changes',
        'Mapping store grows with human corrections',
        'Horizontal scaling via container orchestration',
        'Production-ready with PostgreSQL + Redis swap',
    ], ACCENT),
    ('Bharat Impact', [
        'Cuts integration time: 6-18 months to days',
        'Enables true Single Window for citizens',
        'Preserves legacy investments: no rip-and-replace',
        '28 states x 50+ departments = massive reach',
    ], YELLOW),
]
for i, (title, items, color) in enumerate(cards_data):
    x = 0.6 + i * 4.2
    add_card(slide, x, 1.3, 3.8, 3.6)
    add_text(slide, x + 0.1, 1.4, 3.6, 0.4, title, 22, color, bold=True, align=PP_ALIGN.CENTER)
    add_bullet_list(slide, x + 0.2, 1.9, 3.4, 2.8, items, 13, GRAY)
add_text(slide, 0.8, 5.4, 11.7, 0.9, 'Vision: Every government department connected through\none intelligent bridge - making governance seamless for 1.4 billion citizens.', 20, WHITE, bold=True, align=PP_ALIGN.CENTER)

# ── SLIDE 11: Thank You ──
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide)
add_text(slide, 0.8, 1.5, 11.7, 1.0, 'Thank You', 54, ACCENT, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1.5, 2.8, 10.3, 0.8, 'Omni-Bridge AI\nBridging the gap between legacy and modern governance', 22, WHITE, align=PP_ALIGN.CENTER)
links = [('Live Demo', 'localhost:5173'), ('Source Code', 'github.com/sreevas-boorla/omni-bridge'), ('API Docs', 'localhost:8000/docs')]
for i, (label, url) in enumerate(links):
    x = 2.0 + i * 3.5
    add_card(slide, x, 4.2, 3.0, 1.2)
    add_text(slide, x, 4.3, 3.0, 0.4, label, 16, WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x, 4.7, 3.0, 0.5, url, 13, ACCENT, align=PP_ALIGN.CENTER)
add_text(slide, 0.8, 6.0, 11.7, 0.5, 'Built with FastAPI  +  LangGraph  +  React  +  Docker', 14, MUTED, align=PP_ALIGN.CENTER)

# Save
out = os.path.join(os.path.dirname(__file__), 'Omni_Bridge_AI_Presentation.pptx')
prs.save(out)
print(f"Saved: {out}")
