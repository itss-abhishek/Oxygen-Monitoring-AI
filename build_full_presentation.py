"""
build_full_presentation.py — Generates a professional 14-slide Widescreen (16:9) PowerPoint presentation
for OxySense B.Tech Major Project Midterm / Phase 3 Evaluation.
"""

import os
import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# -----------------------------------------------------------------------------
# Color Palette Constants (Modern Dark Navy Theme with Cyan/Teal Accents)
# -----------------------------------------------------------------------------
BG_COLOR = RGBColor(11, 17, 32)         # Deep Navy (#0B1120)
CARD_BG = RGBColor(19, 30, 52)          # Card Navy (#131E34)
CARD_BG_LIGHT = RGBColor(24, 38, 64)    # Lighter Card Navy (#182640)
BORDER_COLOR = RGBColor(30, 41, 59)     # Border Slate (#1E293B)

CYAN_PRIMARY = RGBColor(56, 189, 248)   # Bright Cyan (#38BDF8)
TEAL_PRIMARY = RGBColor(20, 184, 166)   # Medical Teal (#14B8A6)
GREEN_ACCENT = RGBColor(34, 197, 94)    # Success Green (#22C55E)
AMBER_ACCENT = RGBColor(245, 158, 11)   # Warning Amber (#F59E0B)
RED_ACCENT = RGBColor(239, 68, 68)      # Critical Red (#EF4444)
PURPLE_ACCENT = RGBColor(168, 85, 247)  # Purple (#A855F7)

TEXT_WHITE = RGBColor(248, 250, 252)    # Crisp White (#F8FAFC)
TEXT_MUTED = RGBColor(148, 163, 184)    # Muted Slate (#94A3B8)
TEXT_SUBTLE = RGBColor(100, 116, 139)   # Subtle (#64748B)

FONT_HEADING = "Calibri"
FONT_BODY = "Calibri"

def set_slide_background(slide):
    """Sets a solid deep navy background on a slide."""
    bg_shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5)
    )
    bg_shape.fill.solid()
    bg_shape.fill.fore_color.rgb = BG_COLOR
    bg_shape.line.fill.background()
    return bg_shape

def add_header(slide, tag_text, title_text, category="MAJOR PROJECT PHASE 3 EVALUATION"):
    """Adds a standardized professional slide header with badge pill."""
    # Top bar badge
    tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(8), Inches(0.35))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = f"{category.upper()}  |  {tag_text.upper()}"
    p_tag.font.name = FONT_HEADING
    p_tag.font.size = Pt(10)
    p_tag.font.bold = True
    p_tag.font.color.rgb = TEAL_PRIMARY

    # Main title
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(11.5), Inches(0.65))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title_text
    p_title.font.name = FONT_HEADING
    p_title.font.size = Pt(22)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE

    # Underline accent bar
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.38), Inches(11.733), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_COLOR
    line.line.fill.background()

def add_card(slide, left, top, width, height, bg_color=CARD_BG, border_color=BORDER_COLOR):
    """Draws a rounded rectangular card container for structured layout."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
    else:
        card.line.fill.background()
    return card

def add_speaker_note(slide, note_text):
    """Adds presenter speaker notes to the slide."""
    notes_slide = slide.notes_slide
    text_frame = notes_slide.notes_text_frame
    text_frame.text = note_text

# -----------------------------------------------------------------------------
# Main Presentation Builder
# -----------------------------------------------------------------------------
def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    # Decorative background glows / subtle containers
    add_card(s1, 0.8, 0.8, 11.733, 5.9, bg_color=CARD_BG, border_color=BORDER_COLOR)

    # IILM Logo Graphic
    if os.path.exists("iilm_logo.png"):
        s1.shapes.add_picture("iilm_logo.png", Inches(1.2), Inches(1.1), width=Inches(3.8))

    # Project Tag Badge
    badge = add_card(s1, 1.2, 2.3, 3.4, 0.38, bg_color=RGBColor(19, 34, 64), border_color=CYAN_PRIMARY)
    b_tf = badge.text_frame
    b_tf.margin_top = Inches(0.04)
    b_p = b_tf.paragraphs[0]
    b_p.text = "● B.TECH MAJOR PROJECT EVALUATION"
    b_p.font.name = FONT_HEADING
    b_p.font.size = Pt(9.5)
    b_p.font.bold = True
    b_p.font.color.rgb = CYAN_PRIMARY
    b_p.alignment = PP_ALIGN.CENTER

    # Project Title & Subtitle
    t_box = s1.shapes.add_textbox(Inches(1.2), Inches(2.8), Inches(10.8), Inches(2.2))
    tf = t_box.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "IoT-Enabled Smart Oxygen Cylinder Monitoring System with AI-Driven Personalized Healthcare Recommendations"
    p1.font.name = FONT_HEADING
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = TEXT_WHITE
    p1.space_after = Pt(10)

    p2 = tf.add_paragraph()
    p2.text = "Project Code Name: OxySense  |  Real-Time Telemetry & Clinical Logistics"
    p2.font.name = FONT_HEADING
    p2.font.size = Pt(15)
    p2.font.bold = True
    p2.font.color.rgb = TEAL_PRIMARY

    # Metadata Grid (Student, Guide, Department)
    meta_card = add_card(s1, 1.2, 4.9, 10.8, 1.4, bg_color=CARD_BG_LIGHT, border_color=BORDER_COLOR)
    m_box = s1.shapes.add_textbox(Inches(1.4), Inches(5.0), Inches(10.4), Inches(1.2))
    mtf = m_box.text_frame
    mtf.word_wrap = True

    mp1 = mtf.paragraphs[0]
    mp1.text = "Presented By: Abhishek Kumar  |  Enrollment No: [BT300 Series / Major Project Cohort]"
    mp1.font.size = Pt(11)
    mp1.font.bold = True
    mp1.font.color.rgb = TEXT_WHITE
    mp1.space_after = Pt(4)

    mp2 = mtf.add_paragraph()
    mp2.text = "Program: B.Tech Computer Science & Engineering (Artificial Intelligence & Machine Learning)"
    mp2.font.size = Pt(10.5)
    mp2.font.color.rgb = CYAN_PRIMARY
    mp2.space_after = Pt(4)

    mp3 = mtf.add_paragraph()
    mp3.text = "Project Supervisor / Faculty Guide: Allocated Faculty Supervisor  |  IILM University, Greater Noida"
    mp3.font.size = Pt(10)
    mp3.font.color.rgb = TEXT_MUTED

    add_speaker_note(s1,
        "Good morning respected evaluators and faculty guide. Today, I am presenting OxySense, "
        "an IoT-enabled smart oxygen cylinder monitoring system integrated with AI-driven operational recommendations. "
        "This project addresses the critical life-safety challenge of hospital oxygen visibility during transit, "
        "ward care, and emergency surges. I am Abhishek Kumar from B.Tech CSE AI/ML."
    )

    # =========================================================================
    # SLIDE 2: Introduction
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "Background & Medical Relevance", "Introduction: Hospital Oxygen Infrastructure")

    # 3 Column Cards
    col_w = 3.65
    gap = 0.39
    
    # Card 1: Oxygen as a Critical Drug
    add_card(s2, 0.8, 1.6, col_w, 5.2)
    b1 = s2.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(col_w - 0.4), Inches(4.8))
    t1 = b1.text_frame
    t1.word_wrap = True
    p = t1.paragraphs[0]
    p.text = "Oxygen as a Life-Critical Drug"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(12)
    p = t1.add_paragraph()
    p.text = "• Medical oxygen is classified as an essential scheduled drug in clinical protocols.\n\n" \
             "• Acute hypoxemia leads to irreversible brain damage within 4 to 6 minutes of supply disruption.\n\n" \
             "• High dependency during patient transport (ICU to CT scan, ambulance transit, surgical recovery).\n\n" \
             "• Cylinders serve as the primary mobile oxygen lifeline when central pipelines are unavailable."
    p.font.size = Pt(10.5); p.font.color.rgb = TEXT_MUTED

    # Card 2: The Digital Blind Spot
    add_card(s2, 0.8 + col_w + gap, 1.6, col_w, 5.2)
    b2 = s2.shapes.add_textbox(Inches(1.0 + col_w + gap), Inches(1.8), Inches(col_w - 0.4), Inches(4.8))
    t2 = b2.text_frame
    t2.word_wrap = True
    p = t2.paragraphs[0]
    p.text = "The Hospital Blind Spot"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = AMBER_ACCENT; p.space_after = Pt(12)
    p = t2.add_paragraph()
    p.text = "• While modern ICUs monitor patient vitals (SpO2, ECG, BP) with smart digital telemetry, the oxygen source infrastructure remains analog.\n\n" \
             "• Mechanical dial gauges lack wireless output or remote connectivity.\n\n" \
             "• Hospital staff cannot detect depletion until the regulator runs completely empty.\n\n" \
             "• Supply chain visibility is completely disconnected from clinical demand."
    p.font.size = Pt(10.5); p.font.color.rgb = TEXT_MUTED

    # Card 3: The OxySense Paradigm
    add_card(s2, 0.8 + 2*(col_w + gap), 1.6, col_w, 5.2)
    b3 = s2.shapes.add_textbox(Inches(1.0 + 2*(col_w + gap)), Inches(1.8), Inches(col_w - 0.4), Inches(4.8))
    t3 = b3.text_frame
    t3.word_wrap = True
    p = t3.paragraphs[0]
    p.text = "The Smart IoT + AI Solution"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = GREEN_ACCENT; p.space_after = Pt(12)
    p = t3.add_paragraph()
    p.text = "• Retrofitting portable cylinders with an IoT telemetry collar without altering mechanical certification.\n\n" \
             "• Real-time dual monitoring of cylinder pressure (bar/PSI) and mass gas flow (L/min).\n\n" \
             "• Algorithmic prediction of Estimated Time to Empty (ETE).\n\n" \
             "• Groq AI LLM assistance for proactive replacement logistics and multi-ward inventory routing."
    p.font.size = Pt(10.5); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s2,
        "Slide 2 introduces the clinical context. In hospitals, medical oxygen is an essential drug where a 4-minute "
        "interruption causes catastrophic patient outcomes. While patients have sophisticated bedside digital monitors, "
        "the cylinders feeding them still rely on 19th-century mechanical dial gauges. OxySense bridges this gap "
        "by introducing IoT telemetry and AI operational logistics."
    )

    # =========================================================================
    # SLIDE 3: Problem Statement
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "Clinical & Operational Bottlenecks", "Problem Statement: Challenges in Conventional Monitoring")

    # 4 Cards in 2x2 Grid
    gw = 5.65
    gh = 2.45
    x1, x2 = 0.8, 6.85
    y1, y2 = 1.6, 4.35

    problems = [
        (x1, y1, "1. Manual Gauge Inspection & Human Error", RED_ACCENT,
         "• Staff must physically walk up to every cylinder to squint at analog Bourdon needles.\n"
         "• Dial parallax error, poor lighting in transit corridors, and hasty inspections cause incorrect readings.\n"
         "• High nurse-to-patient ratios prevent continuous manual tracking."),
        
        (x2, y1, "2. Silent & Sudden Oxygen Exhaustion", AMBER_ACCENT,
         "• Cylinders deplete invisibly during intra-hospital transit (elevators, CT/MRI suites, triage).\n"
         "• Pressure drop is non-linear relative to patient breath variations.\n"
         "• Patients experience sudden hypoxia when an unmonitored cylinder reaches 0 bar unexpectedly."),
        
        (x3_x := x1, y2, "3. Delayed & Reactive Cylinder Exchange", RED_ACCENT,
         "• Replacement requests are initiated only after the alarm sounds or the cylinder is dry.\n"
         "• Ordering, porter dispatch, and bedside swap takes 15–30 minutes in large hospitals.\n"
         "• Lack of advance replacement windows puts patients in critical respiratory jeopardy."),
        
        (x4_x := x2, y2, "4. Multi-Ward Inventory Blindness", PURPLE_ACCENT,
         "• Central biomedical engineering cannot track how many cylinders are in ICU vs. ER vs. Wards.\n"
         "• Half-full cylinders are prematurely discarded, causing significant oxygen wastage.\n"
         "• No centralized historical audit log or digital trail for medical compliance.")
    ]

    for px, py, p_title, p_col, p_desc in problems:
        add_card(s3, px, py, gw, gh)
        tb = s3.shapes.add_textbox(Inches(px + 0.2), Inches(py + 0.2), Inches(gw - 0.4), Inches(gh - 0.4))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = p_title
        p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = p_col; p.space_after = Pt(8)
        p = tf.add_paragraph()
        p.text = p_desc
        p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s3,
        "Here we formalize the problem into four specific clinical pain points: First, manual needle readings are "
        "prone to human error. Second, cylinders deplete silently during transit. Third, replacements are reactive "
        "instead of proactive. And fourth, hospital administration lacks centralized inventory visibility across wards."
    )

    # =========================================================================
    # SLIDE 4: Project Objectives
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "Engineering Scope & Deliverables", "Project Objectives: Targeted Technical Outcomes")

    obj_w = 3.65
    obj_h = 2.45
    ox1, ox2, ox3 = 0.8, 4.84, 8.88
    oy1, oy2 = 1.6, 4.35

    objs = [
        (ox1, oy1, "Continuous Pressure Monitoring", CYAN_PRIMARY,
         "Acquire real-time cylinder pressure (0–200 bar / 0–2900 PSI) with high temporal resolution to detect leakage and exhaustion early."),
        (ox2, oy1, "Oxygen Flow Tracking", TEAL_PRIMARY,
         "Measure actual mass flow rate (0–15 L/min) to determine exact patient consumption and detect valve miscalibration."),
        (ox3, oy1, "Dynamic ETE Prediction", GREEN_ACCENT,
         "Compute algorithmic Estimated Time to Empty based on live pressure and discharge rate, accounting for zero-flow and boundary conditions."),
        (ox1, oy2, "Deterministic Safety Alerts", AMBER_ACCENT,
         "Classify immediate critical states (Normal, Low Supply <=50 bar, Critical <=20 bar, Disconnected) with zero-latency deterministic rules."),
        (ox2, oy2, "AI-Driven Logistics Advisory", PURPLE_ACCENT,
         "Integrate Groq Cloud LLM (Qwen model) to generate actionable non-clinical operational summaries for hospital porters and nurse supervisors."),
        (ox3, oy2, "Centralized Hospital Inventory", CYAN_PRIMARY,
         "Maintain a relational fleet registry of ward cylinders in SQLite, providing ward-level filtering, real-time waveforms, and CSV audits.")
    ]

    for ox, oy, o_title, o_col, o_desc in objs:
        add_card(s4, ox, oy, obj_w, obj_h)
        tb = s4.shapes.add_textbox(Inches(ox + 0.2), Inches(oy + 0.2), Inches(obj_w - 0.4), Inches(obj_h - 0.4))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = o_title
        p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = o_col; p.space_after = Pt(8)
        p = tf.add_paragraph()
        p.text = o_desc
        p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s4,
        "Our project objectives are bounded into six engineering goals: dual telemetry monitoring (pressure and flow), "
        "mathematical ETE computation, sub-millisecond deterministic safety alerts, Groq AI operational logistics advice, "
        "and centralized multi-ward inventory tracking."
    )

    # =========================================================================
    # SLIDE 5: Proposed System (OxySense Solution)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "High-Level Solution Design", "Proposed System: The OxySense Monitoring Pipeline")

    # 3 Horizontal Process Blocks
    p_w = 3.65
    p_h = 5.2
    
    # Stage 1
    add_card(s5, 0.8, 1.6, p_w, p_h)
    tb = s5.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(p_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Stage 1: Telemetry Collection"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "• Telemetry Collar Concept: Designed to fit standard Type E & Type M medical cylinders.\n\n" \
             "• Dual Parameter Sampling: Measures pressure drop and gas discharge velocity.\n\n" \
             "• Edge ESP32 Firmware: Samples 12-bit ADC data, formats structured JSON telemetry packets.\n\n" \
             "• Transmission Protocol: Sends telemetry over Wi-Fi (HTTP REST) or Bluetooth/USB serial bridge at 1 Hz."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    # Stage 2
    add_card(s5, 0.8 + p_w + gap, 1.6, p_w, p_h)
    tb = s5.shapes.add_textbox(Inches(1.0 + p_w + gap), Inches(1.8), Inches(p_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Stage 2: Backend Processing"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = TEAL_PRIMARY; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "• Ingestion REST API: Python Flask endpoint (POST /api/telemetry) validates sensor packets.\n\n" \
             "• ETE Math Engine: Applies Boyle's Law approximation to compute exact minutes remaining.\n\n" \
             "• Persistence & Relational DB: SQLite stores historical telemetry with a 24-hour pruning policy.\n\n" \
             "• Dual-Track Intelligence: Deterministic rules handle alarms; Groq LLM synthesizes logistics."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    # Stage 3
    add_card(s5, 0.8 + 2*(p_w + gap), 1.6, p_w, p_h)
    tb = s5.shapes.add_textbox(Inches(1.0 + 2*(p_w + gap)), Inches(1.8), Inches(p_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Stage 3: Clinical Presentation"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = GREEN_ACCENT; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "• Real-Time Web Console: Accessible by nurses, ICU in-charges, and biomedical engineers.\n\n" \
             "• Dynamic Chart.js Waveforms: Dual-axis pressure decay and flow stability curves.\n\n" \
             "• Multi-Ward Fleet View: Color-coded cards for bed-level tracking (ICU, ER, GW, Post-Op).\n\n" \
             "• Safety Boundary: Strictly operational assistance; never alters patient clinical prescriptions."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s5,
        "Slide 5 outlines the three stages of the proposed OxySense solution: First, telemetry collection at the cylinder "
        "regulator collar. Second, robust backend processing using Python Flask, SQLite, and our physics engine. "
        "And third, an intuitive web dashboard delivering real-time waveforms and replacement alerts."
    )

    # =========================================================================
    # SLIDE 6: Hardware Components (Implemented vs Planned)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Hardware Specification & Roadmap", "Hardware Components: Implemented vs. Planned Integration")

    hw_w = 5.65
    hw_h = 5.2

    # Left: Implemented Hardware Firmware & Communication
    add_card(s6, 0.8, 1.6, hw_w, hw_h)
    tb = s6.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(hw_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "✅ Implemented Hardware & Firmware"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = GREEN_ACCENT; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "1. ESP32 Microcontroller Node:\n" \
             "   • Dual-core 32-bit Xtensa LX6 MCU running at 240 MHz.\n" \
             "   • Built-in 802.11 b/g/n Wi-Fi and Bluetooth 4.2 BR/EDR.\n" \
             "   • Arduino IDE C++ firmware developed for JSON serialization.\n\n" \
             "2. Automatic Serial Bridge Worker:\n" \
             "   • Multi-threaded daemon scanning USB ports (CP210x, CH340, FTDI) and Bluetooth SPP (COM9/COM10).\n" \
             "   • Auto-connects at 115200 baud without server restarts.\n\n" \
             "3. Power Architecture Designed:\n" \
             "   • 3.7V 18650 Li-ion rechargeable battery.\n" \
             "   • TP4056 charging module with over-discharge protection."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    # Right: Planned Sensor Integration
    add_card(s6, 6.85, 1.6, hw_w, hw_h)
    tb = s6.shapes.add_textbox(Inches(7.05), Inches(1.8), Inches(hw_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "🔲 Planned Physical Sensor Integration"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = AMBER_ACCENT; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "1. Pressure Transducer (Planned Integration):\n" \
             "   • Target: MPX5700DP or 0.5–4.5V industrial piezoresistive transducer.\n" \
             "   • Rating: 0 to 200 bar (0–2900 PSI) with G1/4\" medical thread.\n" \
             "   • Requires analog voltage divider and 12-bit ADC mapping.\n\n" \
             "2. Gas Flow Sensor (Planned Integration):\n" \
             "   • Target: AWM720P1 microbridge mass airflow sensor.\n" \
             "   • Range: 0 to 15 L/min with linear analog output.\n\n" \
             "3. Project Accuracy Declaration:\n" \
             "   • Physical pressure and flow transducers are not currently installed.\n" \
             "   • Current evaluation relies on high-fidelity simulation and automated serial ingestion."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s6,
        "It is very important for academic integrity to clearly distinguish implemented from planned hardware: "
        "We have implemented the complete ESP32 firmware, JSON serialization, and auto-connecting USB/Bluetooth serial bridge. "
        "However, physical pressure and flow transducers are planned for Phase 4; our current demonstration uses "
        "the high-fidelity software physics simulation engine."
    )

    # =========================================================================
    # SLIDE 7: Software Technologies
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Full-Stack Technology Stack", "Software Technologies: Frameworks, Databases & Models")

    st_w = 3.65
    st_h = 2.45
    sx1, sx2, sx3 = 0.8, 4.84, 8.88
    sy1, sy2 = 1.6, 4.35

    techs = [
        (sx1, sy1, "Backend: Python 3 + Flask", CYAN_PRIMARY,
         "• Modular Flask REST API application structure.\n"
         "• Physics depletion and ETE computation engine.\n"
         "• Background threading for serial port monitoring.\n"
         "• Session-based multi-user authentication."),
        
        (sx2, sy1, "Database: SQLite & SQLAlchemy", TEAL_PRIMARY,
         "• SQLite local database (oxygen_monitoring.db).\n"
         "• Relational ORM models for Cylinders, Telemetry, Alerts.\n"
         "• 24-hour telemetry retention pruning.\n"
         "• Historical CSV audit streaming (/api/export-csv)."),
        
        (sx3, sy1, "Frontend: Semantic HTML5 & CSS3", GREEN_ACCENT,
         "• Responsive clinical layout engineered for tablets & desktops.\n"
         "• Dual theme engine (Light & High-contrast Dark theme).\n"
         "• Lucide modern SVG vector medical iconography.\n"
         "• Modal dialogs for individual cylinder deep-dives."),
        
        (sx1, sy2, "Visualization: Chart.js 4.4", PURPLE_ACCENT,
         "• Real-time dual-axis time-series canvas graphs.\n"
         "• 1 Hz tick streaming without memory leaks.\n"
         "• Threshold annotation markers (50 bar & 20 bar lines).\n"
         "• Color-coded depletion fill envelopes."),
        
        (sx2, sy2, "Embedded: Arduino IDE / C++", AMBER_ACCENT,
         "• ESP32 microcontroller firmware development.\n"
         "• Fast ArduinoJson serialization library.\n"
         "• Serial bridge protocol operating at 115200 baud.\n"
         "• Hardware abstraction layer ready for transducer pins."),
        
        (sx3, sy2, "AI Engine: Groq Cloud API (Qwen)", CYAN_PRIMARY,
         "• Ultra-fast cloud inference via Groq hardware acceleration.\n"
         "• Qwen high-efficiency open model.\n"
         "• Synthesizes multi-cylinder telemetry into logistics summaries.\n"
         "• Strict prompt safety guardrails prohibiting dosage advice.")
    ]

    for sx, sy, s_title, s_col, s_desc in techs:
        add_card(s7, sx, sy, st_w, st_h)
        tb = s7.shapes.add_textbox(Inches(sx + 0.2), Inches(sy + 0.2), Inches(st_w - 0.4), Inches(st_h - 0.4))
        tf = tb.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = s_title
        p.font.size = Pt(12.5); p.font.bold = True; p.font.color.rgb = s_col; p.space_after = Pt(8)
        p = tf.add_paragraph()
        p.text = s_desc
        p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s7,
        "Slide 7 showcases our technology stack across backend, database, frontend, data visualization, embedded firmware, "
        "and cloud AI. Notice that we use Python Flask with SQLite and SQLAlchemy for persistence, Chart.js for 1Hz "
        "telemetry waveforms, and Groq Cloud running Qwen for natural language logistics."
    )

    # =========================================================================
    # SLIDE 8: System Architecture
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "End-to-End System Integration", "System Architecture: Telemetry, Processing & Decision Pipeline")

    # Architecture Diagram Image
    if os.path.exists("system_architecture.png"):
        s8.shapes.add_picture("system_architecture.png", Inches(0.8), Inches(1.6), width=Inches(11.733))

    # Architecture Explanation Footer Card
    add_card(s8, 0.8, 5.5, 11.733, 1.3)
    tb = s8.shapes.add_textbox(Inches(1.0), Inches(5.6), Inches(11.3), Inches(1.1))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Key Architectural Principles:"
    p.font.size = Pt(11); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(3)
    p = tf.add_paragraph()
    p.text = "1. Decoupled Ingestion: REST endpoint (POST /api/telemetry) accepts both physical ESP32 packets and simulator ticks.\n" \
             "2. Dual-Track Intelligence: Deterministic rules execute in <0.1 ms for safety alarms; Groq LLM runs asynchronously for logistics.\n" \
             "3. Threaded Auto-Serial Bridge: Background worker continuously reconnects USB/Bluetooth serial without restarting Flask."
    p.font.size = Pt(9); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s8,
        "Slide 8 displays our system architecture block diagram. Telemetry flows from the ESP32 or simulation layer into "
        "the Flask backend. Flask validates payloads, computes ETE, and routes data into SQLite for persistence. "
        "Simultaneously, deterministic rules classify alarms while Groq Cloud generates logistics advice for the web dashboard."
    )

    # =========================================================================
    # SLIDE 9: Dashboard Implementation
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "Clinical User Interface", "Dashboard Implementation: Real-Time Operational Console")

    # Left: Dashboard UI Preview Image
    if os.path.exists("dashboard_ui_preview.png"):
        s9.shapes.add_picture("dashboard_ui_preview.png", Inches(0.8), Inches(1.6), width=Inches(7.2))

    # Right: Dashboard Feature Breakdown
    add_card(s9, 8.2, 1.6, 4.333, 5.2)
    tb = s9.shapes.add_textbox(Inches(8.4), Inches(1.8), Inches(3.933), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Console Features Implemented"
    p.font.size = Pt(14); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "1. Primary Telemetry Cards:\n" \
             "   • Live Pressure: 155.0 bar (~2248 PSI).\n" \
             "   • Flow Rate: 2.0 L/min prescribed baseline.\n" \
             "   • ETE: 4h 15m remaining supply window.\n" \
             "   • Status Pill: Normal (Green), Low Supply (Amber), Critical (Red).\n\n" \
             "2. Multi-Cylinder Fleet Inventory:\n" \
             "   • Ward-level filtering (ICU, ER, General Ward, Post-Op Recovery).\n" \
             "   • Bed-level patient references.\n\n" \
             "3. Interactive Waveform Panel:\n" \
             "   • 30-minute historical decay chart.\n" \
             "   • Color-coded threshold boundaries.\n\n" \
             "4. AI Logistics Feed:\n" \
             "   • Natural language replacement dispatch guidance."
    p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s9,
        "Slide 9 showcases the implemented web dashboard. On the left is the live UI showing the four primary telemetry cards, "
        "the real-time decay waveform, the multi-ward fleet inventory table, and the Groq AI recommendation box. "
        "Nurses can instantly identify which cylinder in which ward needs replacement."
    )

    # =========================================================================
    # SLIDE 10: Graphical Monitoring & Constant Flow Explanation
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "Telemetry Waveforms & Physics", "Graphical Monitoring: 4-Panel Telemetry & Flow Physics")

    # Left: Telemetry Graphs Image
    if os.path.exists("telemetry_graphs.png"):
        s10.shapes.add_picture("telemetry_graphs.png", Inches(0.8), Inches(1.6), width=Inches(7.2))

    # Right: Technical Explanation of the 4 Graphs + Horizontal Line Physics
    add_card(s10, 8.2, 1.6, 4.333, 5.2)
    tb = s10.shapes.add_textbox(Inches(8.4), Inches(1.8), Inches(3.933), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Waveform Analysis & Physics"
    p.font.size = Pt(14); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(8)
    p = tf.add_paragraph()
    p.text = "1. Cylinder Pressure (Top-Left):\n" \
             "   • Continuous linear decay reflecting gas volume discharge.\n" \
             "   • Triggers warning at 50 bar, critical at 20 bar.\n\n" \
             "2. Oxygen Flow Rate (Top-Right):\n" \
             "   • Why does constant flow produce a horizontal line?\n" \
             "     A clinical medical regulator maintains a constant mass flow (e.g., 2.0 L/min) independent of declining tank pressure. Therefore, flow vs. time is a steady horizontal line.\n\n" \
             "3. Reserve Remaining % (Bottom-Left):\n" \
             "   • Normalized volume: (P_curr / P_max) * 100.\n\n" \
             "4. Estimated Time to Empty (Bottom-Right):\n" \
             "   • Derived as V_rem / F_flow; directly slopes downward towards zero."
    p.font.size = Pt(9); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s10,
        "Slide 10 addresses the graphical telemetry. A key viva question is: 'Why is the oxygen flow graph a flat horizontal line?' "
        "The answer is rooted in medical physics: Pressure regulators are engineered to deliver a constant mass flow rate "
        "— in this case, 2.0 liters per minute for nasal cannula delivery — regardless of internal cylinder pressure drops."
    )

    # =========================================================================
    # SLIDE 11: AI Integration Using Groq (Qwen Model)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)
    add_header(s11, "Cloud Intelligence Architecture", "AI Integration: Groq Cloud API & Qwen Model")

    ai_w = 5.65
    ai_h = 5.2

    # Left: AI Architecture & Logistics Role
    add_card(s11, 0.8, 1.6, ai_w, ai_h)
    tb = s11.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(ai_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Groq Cloud API & Qwen Architecture"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "• Ultra-Fast Inference via Groq LPU:\n" \
             "   • Leverages Groq's Tensor Streaming Architecture for sub-second text generation.\n" \
             "   • Eliminates cloud latency bottlenecks in clinical telemetry.\n\n" \
             "• Qwen High-Efficiency Model:\n" \
             "   • Processes structured telemetry JSON (cylinder ID, pressure, flow, ward location, ETE).\n" \
             "   • Formulates concise 2-sentence operational briefings for porters and nurses.\n\n" \
             "• Example Output:\n" \
             "   \"Cylinder CYL-REC-108 in Post-Op Bed 08 has 18 bar remaining (<15 min). Dispatch replacement Type E cylinder from central storage immediately.\""
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    # Right: Strict Safety Separation & Independence
    add_card(s11, 6.85, 1.6, ai_w, ai_h)
    tb = s11.shapes.add_textbox(Inches(7.05), Inches(1.8), Inches(ai_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Strict Medical Safety Independence"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = RED_ACCENT; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "• Independence of Critical Alarms:\n" \
             "   • Life-critical alerts (Normal, Low Supply <=50 bar, Critical <=20 bar) are 100% deterministic.\n" \
             "   • Run locally in Python with <0.1 ms latency, zero internet requirement, and zero hallucination risk.\n\n" \
             "• Strict Clinical Non-Prescription Boundary:\n" \
             "   • AI prompt rules explicitly prohibit prescribing oxygen dosage (FiO2, titration) or altering medical treatment.\n" \
             "   • Focus is strictly confined to supply chain logistics, replacement timing, and equipment safety.\n\n" \
             "• Graceful Offline Fallback:\n" \
             "   • If Groq API key is absent or network fails, system reverts smoothly to deterministic expert rule templates."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s11,
        "Slide 11 highlights our AI strategy. We use Groq Cloud with Qwen for ultra-fast natural language logistics advice. "
        "Crucially, safety-critical alerts are 100% independent of the LLM: alarms are deterministic code running offline in <0.1ms. "
        "The AI provides purely operational assistance and is strictly barred from medical prescribing."
    )

    # =========================================================================
    # SLIDE 12: Testing and Experimental Results
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12)
    add_header(s12, "Verification & Quality Assurance", "Testing & Results: Automated Pytest Validation")

    # Top Highlight Box: 51 Passed Tests
    top_stat = add_card(s12, 0.8, 1.6, 11.733, 1.1, bg_color=RGBColor(19, 45, 38), border_color=GREEN_ACCENT)
    tb = s12.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(11.3), Inches(0.9))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "✅ Automated Test Suite Verification: 51 Passed Tests in 4.77 Seconds (100% Pass Rate)"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = GREEN_ACCENT; p.space_after = Pt(3)
    p = tf.add_paragraph()
    p.text = "Verified via automated Pytest suites (test_backend.py and test_simulation.py) covering all backend and algorithmic modules."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_WHITE

    # 3 Category Breakdown Cards
    tw_col = 3.65
    add_card(s12, 0.8, 2.9, tw_col, 3.9)
    tb = s12.shapes.add_textbox(Inches(1.0), Inches(3.05), Inches(tw_col - 0.4), Inches(3.5))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = "Algorithmic & Math Testing"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(8)
    p = tf.add_paragraph()
    p.text = "• ETE Formula Accuracy: Verified linear time remaining across varying pressures.\n\n" \
             "• Zero-Flow Boundary Guard: Passed division-by-zero protection (flags 'Unavailable').\n\n" \
             "• Negative Pressure Clamping: Clamped to 0.0 bar without memory exceptions.\n\n" \
             "• Heartbeat Timeout (>3.5s): Accurately switches to SENSOR_DISCONNECTED."
    p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_card(s12, 0.8 + tw_col + gap, 2.9, tw_col, 3.9)
    tb = s12.shapes.add_textbox(Inches(1.0 + tw_col + gap), Inches(3.05), Inches(tw_col - 0.4), Inches(3.5))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = "Database & REST API Testing"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = TEAL_PRIMARY; p.space_after = Pt(8)
    p = tf.add_paragraph()
    p.text = "• Batch Ingestion Latency: <15 ms response time for 6 simultaneous cylinders.\n\n" \
             "• SQLite Persistence: Verified telemetry written to database via SQLAlchemy.\n\n" \
             "• 24h Data Retention Pruning: Verified automated deletion of aged records.\n\n" \
             "• CSV Audit Streaming: Validated RFC-4180 compliant export with ISO timestamps."
    p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_card(s12, 0.8 + 2*(tw_col + gap), 2.9, tw_col, 3.9)
    tb = s12.shapes.add_textbox(Inches(1.0 + 2*(tw_col + gap)), Inches(3.05), Inches(tw_col - 0.4), Inches(3.5))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = "AI Fallback & Fault Tolerance"; p.font.size = Pt(13); p.font.bold = True; p.font.color.rgb = PURPLE_ACCENT; p.space_after = Pt(8)
    p = tf.add_paragraph()
    p.text = "• Mocked Groq SDK Tests: Verified valid JSON handling from LLM responses.\n\n" \
             "• API Error Fallback: Passed graceful fallback to deterministic rule engine.\n\n" \
             "• Fleet Inventory Context: Verified multi-cylinder ward context injection.\n\n" \
             "• Authentication & Session: Verified doctor, admin, and nurse login security."
    p.font.size = Pt(9.5); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s12,
        "Slide 12 presents our rigorous testing results. We have 51 automated tests passing with 100% success rate "
        "in 4.77 seconds. We validated mathematical boundary conditions, REST API ingestion latency under 15ms, "
        "SQLite persistence, 24-hour pruning retention, and robust Groq API fallback."
    )

    # =========================================================================
    # SLIDE 13: Limitations and Future Scope
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    set_slide_background(s13)
    add_header(s13, "Project Roadmap & Evolution", "Limitations and Future Scope: Path to Clinical Deployment")

    fut_w = 5.65
    fut_h = 5.2

    # Left: Current Limitations (Phase 3)
    add_card(s13, 0.8, 1.6, fut_w, fut_h)
    tb = s13.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(fut_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Current Limitations (Evaluation Phase)"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = AMBER_ACCENT; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "1. Absence of Physical Sensors on Cylinders:\n" \
             "   • Physical pressure and flow transducers are not currently installed.\n" \
             "   • System relies on calibrated physics simulation and ESP32 serial input.\n\n" \
             "2. Sensor Signal Calibration Pending:\n" \
             "   • Piezoresistive sensor voltage outputs require temperature compensation and moving-average digital noise filtering.\n\n" \
             "3. Local Single-Host Storage:\n" \
             "   • Currently uses SQLite locally on the hospital workstation rather than a distributed cloud database.\n\n" \
             "4. Unpackaged Prototype:\n" \
             "   • Breadboard/evaluation module lacks medical-grade splash-proof enclosure."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    # Right: Future Scope (Phase 4 / Production)
    add_card(s13, 6.85, 1.6, fut_w, fut_h)
    tb = s13.shapes.add_textbox(Inches(7.05), Inches(1.8), Inches(fut_w - 0.4), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Future Scope & Production Roadmap"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.space_after = Pt(10)
    p = tf.add_paragraph()
    p.text = "1. Physical Sensor Fabrication & Calibration:\n" \
             "   • Mount MPX5700DP pressure sensor on mechanical cylinder regulator.\n" \
             "   • Bench calibrate with industrial dead-weight pressure testers.\n\n" \
             "2. Cloud Database Migration (Supabase):\n" \
             "   • Migrate SQLite to Supabase cloud PostgreSQL with real-time WebSocket subscriptions.\n\n" \
             "3. Public Online Cloud Deployment:\n" \
             "   • Deploy backend on cloud containers with HTTPS/TLS security.\n\n" \
             "4. Ergonomic IP65 Enclosure & Battery Optimization:\n" \
             "   • 3D print snap-fit cylinder collar enclosure with ESP32 deep-sleep duty cycles for 30+ day battery life."
    p.font.size = Pt(10); p.font.color.rgb = TEXT_MUTED

    add_speaker_note(s13,
        "Slide 13 provides an honest appraisal of limitations and future scope. Currently, physical sensors are not installed, "
        "and data is stored in local SQLite. For Phase 4, we plan physical sensor calibration on test benches, migrating to "
        "Supabase cloud PostgreSQL, online cloud deployment, and 3D printing an IP65 medical collar."
    )

    # =========================================================================
    # SLIDE 14: Conclusion and Thank You
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    set_slide_background(s14)
    add_header(s14, "Summary & Academic Defense", "Conclusion: Achievements & Expected Healthcare Impact")

    # Summary Card
    add_card(s14, 0.8, 1.6, 11.733, 3.2)
    tb = s14.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(11.3), Inches(2.8))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Major Project Achievements"
    p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = GREEN_ACCENT; p.space_after = Pt(8)
    p = tf.add_paragraph()
    p.text = "• Successfully engineered OxySense: a high-fidelity IoT digital twin and monitoring platform for hospital oxygen cylinders.\n" \
             "• Validated multi-threaded auto-serial hardware bridge for zero-configuration ESP32 connectivity.\n" \
             "• Implemented robust mathematical ETE algorithms with comprehensive division-by-zero and sensor timeout guards.\n" \
             "• Established dual-layer intelligence: <0.1 ms deterministic safety alerts + Groq AI Qwen operational logistics advice.\n" \
             "• Achieved 100% test pass rate across 51 automated Pytest suites verifying persistence, APIs, and simulation."
    p.font.size = Pt(10.5); p.font.color.rgb = TEXT_WHITE

    # Thank you / Q&A Box
    ty_card = add_card(s14, 0.8, 5.0, 11.733, 1.8, bg_color=CARD_BG_LIGHT, border_color=CYAN_PRIMARY)
    tb = s14.shapes.add_textbox(Inches(1.0), Inches(5.15), Inches(11.3), Inches(1.5))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Thank You! Questions & Technical Discussion"
    p.font.size = Pt(20); p.font.bold = True; p.font.color.rgb = CYAN_PRIMARY; p.alignment = PP_ALIGN.CENTER; p.space_after = Pt(6)
    p = tf.add_paragraph()
    p.text = "OxySense — IoT-Enabled Smart Oxygen Cylinder Monitoring System\n" \
             "Candidate: Abhishek Kumar  |  B.Tech CSE (AI/ML)  |  IILM University, Greater Noida"
    p.font.size = Pt(11); p.font.color.rgb = TEXT_MUTED; p.alignment = PP_ALIGN.CENTER

    add_speaker_note(s14,
        "To conclude, OxySense successfully bridges the critical gap between analog hospital oxygen cylinders and modern digital healthcare. "
        "We have established a working backend, database, dashboard, and 51 passing automated tests. "
        "Thank you for your time, and I am now ready for questions and technical discussion."
    )

    # Save presentation
    out_file = r"D:\IOT oxygen cylender demo\OxySense_Major_Project_Presentation.pptx"
    prs.save(out_file)
    print(f"Presentation successfully created at: {out_file}")

    # Copy to user Downloads folder
    dl_path = os.path.expanduser(r"~\Downloads\OxySense_Major_Project_Presentation.pptx")
    try:
        shutil.copy(out_file, dl_path)
        print(f"Copied to Downloads folder at: {dl_path}")
    except Exception as e:
        print(f"Could not copy to Downloads: {e}")

if __name__ == "__main__":
    build_deck()
