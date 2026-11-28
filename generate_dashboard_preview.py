"""
generate_dashboard_preview.py — Creates a high-fidelity visual render of the OxySense dashboard.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_dashboard_preview(out_path):
    fig, ax = plt.subplots(figsize=(12, 6.5), facecolor='#0B1120')
    ax.set_facecolor('#0B1120')
    ax.set_xlim(0, 1200)
    ax.set_ylim(0, 650)
    ax.axis('off')
    
    # 1. Top Navbar
    nav = patches.Rectangle((0, 590), 1200, 60, facecolor='#0F172A', edgecolor='#1E293B', lw=1)
    ax.add_patch(nav)
    ax.text(30, 620, "OxySense", color='#38BDF8', fontsize=16, fontweight='bold', va='center')
    ax.text(125, 620, "|  Clinical Oxygen Monitoring Console", color='#94A3B8', fontsize=11, va='center')
    
    # Nav pills
    pill1 = patches.FancyBboxPatch((800, 605), 160, 30, boxstyle="round,pad=2", facecolor='#132240', edgecolor='#38BDF8', lw=1)
    ax.add_patch(pill1)
    ax.text(880, 620, "● CYL-ICU-101 (Active)", color='#38BDF8', fontsize=9, fontweight='bold', ha='center', va='center')
    
    pill2 = patches.FancyBboxPatch((980, 605), 180, 30, boxstyle="round,pad=2", facecolor='#142B28', edgecolor='#14B8A6', lw=1)
    ax.add_patch(pill2)
    ax.text(1070, 620, "Simulation Stream (1Hz)", color='#14B8A6', fontsize=9, fontweight='bold', ha='center', va='center')

    # 2. Key Metric Cards (Row 1: Y=440 to 570)
    # Card 1: Pressure
    c1 = patches.FancyBboxPatch((30, 440), 265, 130, boxstyle="round,pad=3", facecolor='#131E34', edgecolor='#1E293B', lw=1.5)
    ax.add_patch(c1)
    ax.text(45, 545, "CYLINDER PRESSURE", color='#94A3B8', fontsize=9, fontweight='bold')
    ax.text(45, 500, "155.0 bar", color='#38BDF8', fontsize=24, fontweight='bold')
    ax.text(45, 465, "~2,248 PSI (Nominal Max 200 bar)", color='#64748B', fontsize=8.5)

    # Card 2: Flow Rate
    c2 = patches.FancyBboxPatch((325, 440), 265, 130, boxstyle="round,pad=3", facecolor='#131E34', edgecolor='#1E293B', lw=1.5)
    ax.add_patch(c2)
    ax.text(340, 545, "OXYGEN DISCHARGE FLOW", color='#94A3B8', fontsize=9, fontweight='bold')
    ax.text(340, 500, "2.0 L/min", color='#14B8A6', fontsize=24, fontweight='bold')
    ax.text(340, 465, "Target: 2.0 LPM (Constant Delivery)", color='#64748B', fontsize=8.5)

    # Card 3: Estimated Time to Empty (ETE)
    c3 = patches.FancyBboxPatch((620, 440), 265, 130, boxstyle="round,pad=3", facecolor='#131E34', edgecolor='#1E293B', lw=1.5)
    ax.add_patch(c3)
    ax.text(635, 545, "ESTIMATED TIME TO EMPTY", color='#94A3B8', fontsize=9, fontweight='bold')
    ax.text(635, 500, "4h 15m", color='#F59E0B', fontsize=24, fontweight='bold')
    ax.text(635, 465, "Safe Window: >45 min remaining", color='#64748B', fontsize=8.5)

    # Card 4: Status Classification
    c4 = patches.FancyBboxPatch((915, 440), 255, 130, boxstyle="round,pad=3", facecolor='#131E34', edgecolor='#1E293B', lw=1.5)
    ax.add_patch(c4)
    ax.text(930, 545, "SYSTEM HEALTH / STATUS", color='#94A3B8', fontsize=9, fontweight='bold')
    ax.text(930, 500, "NORMAL", color='#22C55E', fontsize=22, fontweight='bold')
    ax.text(930, 465, "All telemetry within green envelope", color='#64748B', fontsize=8.5)

    # 3. Middle Section: Telemetry Graph (Left: 30 to 680, Y=30 to 410)
    chart_box = patches.FancyBboxPatch((30, 30), 680, 390, boxstyle="round,pad=3", facecolor='#131E34', edgecolor='#1E293B', lw=1.5)
    ax.add_patch(chart_box)
    ax.text(50, 390, "Real-Time Bourdon Pressure Decay Waveform (Last 30 Min)", color='#F8FAFC', fontsize=11, fontweight='bold')
    
    # Internal chart line mockup
    xs = [60, 140, 220, 300, 380, 460, 540, 620, 680]
    ys = [340, 332, 320, 305, 298, 285, 274, 260, 250]
    ax.plot(xs, ys, color='#38BDF8', lw=3, label='Pressure (bar)')
    ax.fill_between(xs, [70]*len(xs), ys, color='#38BDF8', alpha=0.1)
    
    # Warning Threshold Line
    ax.axhline(140, xmin=0.06, xmax=0.58, color='#F59E0B', ls='--', lw=1.5)
    ax.text(70, 145, "Warning Threshold (50 bar)", color='#F59E0B', fontsize=8)
    
    # Critical Threshold Line
    ax.axhline(95, xmin=0.06, xmax=0.58, color='#EF4444', ls='--', lw=1.5)
    ax.text(70, 100, "Critical Threshold (20 bar)", color='#EF4444', fontsize=8)

    # 4. Right Section: Multi-Cylinder Fleet Inventory & Groq AI Insights (X=730 to 1170, Y=30 to 410)
    fleet_box = patches.FancyBboxPatch((730, 195), 440, 225, boxstyle="round,pad=3", facecolor='#131E34', edgecolor='#1E293B', lw=1.5)
    ax.add_patch(fleet_box)
    ax.text(750, 395, "Hospital Fleet Inventory (Active Cylinders)", color='#F8FAFC', fontsize=11, fontweight='bold')

    # Fleet rows
    cyls = [
        ("CYL-ICU-101", "ICU Bed 04", "155.0 bar", "NORMAL", '#22C55E'),
        ("CYL-ER-204", "Trauma Bay 1", "42.0 bar", "LOW SUPPLY", '#F59E0B'),
        ("CYL-GW-302", "General Ward 2", "190.0 bar", "NORMAL", '#22C55E'),
        ("CYL-REC-108", "Post-Op Bed 08", "18.0 bar", "CRITICAL", '#EF4444')
    ]
    y_pos = 355
    for cid, loc, p_val, st_val, st_col in cyls:
        ax.text(750, y_pos, f"• {cid}", color='#F8FAFC', fontsize=9, fontweight='bold')
        ax.text(870, y_pos, loc, color='#94A3B8', fontsize=8.5)
        ax.text(990, y_pos, p_val, color='#38BDF8', fontsize=8.5)
        ax.text(1080, y_pos, st_val, color=st_col, fontsize=8, fontweight='bold')
        y_pos -= 32

    # Groq AI Recommendation Box (X=730 to 1170, Y=30 to 180)
    ai_box = patches.FancyBboxPatch((730, 30), 440, 150, boxstyle="round,pad=3", facecolor='#142B28', edgecolor='#14B8A6', lw=1.5)
    ax.add_patch(ai_box)
    ax.text(750, 155, "Groq AI Logistics Advisory (Qwen Model Engine)", color='#14B8A6', fontsize=10.5, fontweight='bold')
    ax.text(750, 120, "• Advisory: CYL-REC-108 in Post-Op reached 18 bar. Dispatch spare", color='#F8FAFC', fontsize=8)
    ax.text(750, 102, "  Type E cylinder from central storage immediately (ETA: <15 min).", color='#F8FAFC', fontsize=8)
    ax.text(750, 75, "• Fleet Status: 2 Normal, 1 Warning, 1 Critical. Inventory stable.", color='#94A3B8', fontsize=8)
    ax.text(750, 48, "⚠️ Operational logistics guidance only. Not medical prescription.", color='#F59E0B', fontsize=7.5, style='italic')

    plt.tight_layout()
    plt.savefig(out_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Created dashboard preview at {out_path}")

if __name__ == "__main__":
    create_dashboard_preview("D:\\IOT oxygen cylender demo\\dashboard_ui_preview.png")
