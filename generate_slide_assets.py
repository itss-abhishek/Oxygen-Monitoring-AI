"""
generate_slide_assets.py — Creates high-resolution, dark-themed diagram graphics
for the OxySense B.Tech Major Project presentation.
"""

import matplotlib.pyplot as plt
import numpy as np
import os

# Set dark theme style for matplotlib
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#334155'
plt.rcParams['axes.linewidth'] = 1.0

def create_telemetry_graphs(out_path):
    """Creates a 4-panel telemetry monitoring waveform matching the OxySense dashboard."""
    fig, axes = plt.subplots(2, 2, figsize=(10, 5.5), facecolor='#0B1120')
    
    # Time axis (past 30 minutes, 1 data point per minute)
    t = np.linspace(0, 30, 31)
    
    # 1. Cylinder Pressure Telemetry (Decay from 180 to 145 bar)
    ax1 = axes[0, 0]
    ax1.set_facecolor('#131E34')
    pressure = 180 - 1.15 * t + np.random.normal(0, 0.4, len(t))
    ax1.plot(t, pressure, color='#38BDF8', lw=2.2, label='Pressure (bar)')
    ax1.axhline(50, color='#F59E0B', ls='--', lw=1.2, label='Low Supply (50 bar)')
    ax1.axhline(20, color='#EF4444', ls='--', lw=1.2, label='Critical (20 bar)')
    ax1.set_title('1. Cylinder Pressure Telemetry', color='#F8FAFC', fontsize=11, fontweight='bold', pad=8)
    ax1.set_xlabel('Time (Minutes Ago)', color='#94A3B8', fontsize=9)
    ax1.set_ylabel('Pressure (bar)', color='#94A3B8', fontsize=9)
    ax1.tick_params(colors='#94A3B8', labelsize=8)
    ax1.grid(True, color='#1E293B', ls=':', alpha=0.7)
    ax1.legend(loc='upper right', facecolor='#0F172A', edgecolor='#334155', labelcolor='#F8FAFC', fontsize=7.5)
    
    # 2. Oxygen Flow Rate (Constant Flow = Horizontal Line explanation)
    ax2 = axes[0, 1]
    ax2.set_facecolor('#131E34')
    # Prescribed constant baseline flow at 2.0 LPM with realistic minor sensor noise (+-0.03)
    flow = 2.0 + np.random.normal(0, 0.03, len(t))
    ax2.plot(t, flow, color='#14B8A6', lw=2.2, label='Measured Flow (L/min)')
    ax2.axhline(2.0, color='#22C55E', ls=':', lw=1.5, label='Prescribed Target (2.0 LPM)')
    ax2.set_title('2. Oxygen Flow Rate (Constant Flow Curve)', color='#F8FAFC', fontsize=11, fontweight='bold', pad=8)
    ax2.set_xlabel('Time (Minutes Ago)', color='#94A3B8', fontsize=9)
    ax2.set_ylabel('Flow Rate (L/min)', color='#94A3B8', fontsize=9)
    ax2.set_ylim(0.0, 5.0)
    ax2.tick_params(colors='#94A3B8', labelsize=8)
    ax2.grid(True, color='#1E293B', ls=':', alpha=0.7)
    ax2.legend(loc='lower right', facecolor='#0F172A', edgecolor='#334155', labelcolor='#F8FAFC', fontsize=7.5)
    
    # 3. Cylinder Reserve Remaining (%)
    ax3 = axes[1, 0]
    ax3.set_facecolor('#131E34')
    reserve = (pressure / 200.0) * 100
    ax3.plot(t, reserve, color='#A855F7', lw=2.2, label='Reserve Remaining (%)')
    ax3.fill_between(t, reserve, color='#A855F7', alpha=0.15)
    ax3.set_title('3. Cylinder Reserve Remaining (%)', color='#F8FAFC', fontsize=11, fontweight='bold', pad=8)
    ax3.set_xlabel('Time (Minutes Ago)', color='#94A3B8', fontsize=9)
    ax3.set_ylabel('Reserve Percentage (%)', color='#94A3B8', fontsize=9)
    ax3.set_ylim(0, 100)
    ax3.tick_params(colors='#94A3B8', labelsize=8)
    ax3.grid(True, color='#1E293B', ls=':', alpha=0.7)
    ax3.legend(loc='upper right', facecolor='#0F172A', edgecolor='#334155', labelcolor='#F8FAFC', fontsize=7.5)
    
    # 4. Estimated Time to Empty (ETE in Hours)
    ax4 = axes[1, 1]
    ax4.set_facecolor('#131E34')
    # ETE in hours = (660 * (pressure/200)) / (2.0 * 60)
    ete_hours = (660.0 * (pressure / 200.0)) / (flow * 60.0)
    ax4.plot(t, ete_hours, color='#F59E0B', lw=2.2, label='Estimated Time to Empty (Hours)')
    ax4.axhline(0.75, color='#EF4444', ls='--', lw=1.2, label='Replacement Deadline (<45m)')
    ax4.set_title('4. Estimated Time to Empty (ETE Trend)', color='#F8FAFC', fontsize=11, fontweight='bold', pad=8)
    ax4.set_xlabel('Time (Minutes Ago)', color='#94A3B8', fontsize=9)
    ax4.set_ylabel('Estimated Hours Remaining', color='#94A3B8', fontsize=9)
    ax4.tick_params(colors='#94A3B8', labelsize=8)
    ax4.grid(True, color='#1E293B', ls=':', alpha=0.7)
    ax4.legend(loc='upper right', facecolor='#0F172A', edgecolor='#334155', labelcolor='#F8FAFC', fontsize=7.5)
    
    plt.tight_layout()
    plt.savefig(out_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Created telemetry waveforms at {out_path}")

from matplotlib.patches import FancyBboxPatch

def create_system_architecture_diagram(out_path):
    """Creates a clean, publication-quality block diagram of the OxySense system architecture."""
    fig, ax = plt.subplots(figsize=(11, 4.8), facecolor='#0B1120')
    ax.set_facecolor('#0B1120')
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 50)
    ax.axis('off')
    
    # Draw Layer Blocks
    # Layer 1: Data Source (ESP32 / Simulation)
    rect1 = FancyBboxPatch((2, 10), 18, 30, boxstyle="round,pad=0.5", facecolor='#131E34', edgecolor='#38BDF8', lw=2)
    ax.add_patch(rect1)
    ax.text(11, 35, "PERCEPTION /\nTELEMETRY LAYER", color='#38BDF8', fontsize=9, fontweight='bold', ha='center', va='center')
    ax.text(11, 26, "• ESP32 Node (Firmware)\n• Pressure Sensor (Planned)\n• Flow Sensor (Planned)\n• Telemetry Simulator (Active)", color='#F8FAFC', fontsize=7.5, ha='center', va='center')
    ax.text(11, 14, "[JSON Telemetry / Serial]", color='#94A3B8', fontsize=7, style='italic', ha='center')

    # Arrow 1 -> 2
    ax.annotate('', xy=(24, 25), xytext=(20, 25), arrowprops=dict(arrowstyle="->", color='#38BDF8', lw=2.5))

    # Layer 2: Ingestion & Backend (Flask REST API)
    rect2 = FancyBboxPatch((24, 10), 22, 30, boxstyle="round,pad=0.5", facecolor='#131E34', edgecolor='#14B8A6', lw=2)
    ax.add_patch(rect2)
    ax.text(35, 35, "PROCESSING &\nBACKEND LAYER", color='#14B8A6', fontsize=9, fontweight='bold', ha='center', va='center')
    ax.text(35, 26, "• Python 3 + Flask REST API\n• Auto-Serial Bridge Worker\n• Physics ETE Math Engine\n• Schema & Payload Validator", color='#F8FAFC', fontsize=7.5, ha='center', va='center')
    ax.text(35, 14, "[POST /api/telemetry]", color='#94A3B8', fontsize=7, style='italic', ha='center')

    # Arrow 2 -> 3 (Split: one to DB, one to Dashboard)
    ax.annotate('', xy=(50, 32), xytext=(46, 27), arrowprops=dict(arrowstyle="->", color='#14B8A6', lw=2))
    ax.annotate('', xy=(50, 18), xytext=(46, 23), arrowprops=dict(arrowstyle="->", color='#14B8A6', lw=2))

    # Layer 3A: Storage Layer (SQLite Local DB)
    rect3a = FancyBboxPatch((50, 25), 20, 16, boxstyle="round,pad=0.5", facecolor='#131E34', edgecolor='#A855F7', lw=1.8)
    ax.add_patch(rect3a)
    ax.text(60, 37, "PERSISTENCE LAYER", color='#A855F7', fontsize=8.5, fontweight='bold', ha='center', va='center')
    ax.text(60, 31, "• SQLite (Local Storage)\n• SQLAlchemy ORM Models\n• 24h Prune Retention Policy", color='#F8FAFC', fontsize=7, ha='center', va='center')

    # Layer 3B: Decision & Intelligence (Alerts + Groq AI)
    rect3b = FancyBboxPatch((50, 6), 20, 16, boxstyle="round,pad=0.5", facecolor='#131E34', edgecolor='#F59E0B', lw=1.8)
    ax.add_patch(rect3b)
    ax.text(60, 18, "INTELLIGENCE ENGINE", color='#F59E0B', fontsize=8.5, fontweight='bold', ha='center', va='center')
    ax.text(60, 12, "• Deterministic Safety Alerts\n• Groq Cloud API (Qwen Model)\n• Logistics Advisory Guardrails", color='#F8FAFC', fontsize=7, ha='center', va='center')

    # Arrow 3 -> 4
    ax.annotate('', xy=(74, 25), xytext=(70, 32), arrowprops=dict(arrowstyle="->", color='#38BDF8', lw=2))
    ax.annotate('', xy=(74, 25), xytext=(70, 15), arrowprops=dict(arrowstyle="->", color='#38BDF8', lw=2))

    # Layer 4: Presentation & UI Dashboard
    rect4 = FancyBboxPatch((74, 10), 24, 30, boxstyle="round,pad=0.5", facecolor='#131E34', edgecolor='#38BDF8', lw=2)
    ax.add_patch(rect4)
    ax.text(86, 35, "PRESENTATION LAYER\n(WEB DASHBOARD)", color='#38BDF8', fontsize=9, fontweight='bold', ha='center', va='center')
    ax.text(86, 26, "• Semantic HTML5 + CSS3\n• Chart.js 4.4 Telemetry Graphs\n• Multi-Ward Fleet Monitoring\n• Audio-Visual Alert Console", color='#F8FAFC', fontsize=7.5, ha='center', va='center')
    ax.text(86, 14, "[HTTP / 1 Hz Live Sync]", color='#94A3B8', fontsize=7, style='italic', ha='center')

    plt.tight_layout()
    plt.savefig(out_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Created architecture diagram at {out_path}")

    plt.tight_layout()
    plt.savefig(out_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Created architecture diagram at {out_path}")

if __name__ == "__main__":
    create_telemetry_graphs("D:\\IOT oxygen cylender demo\\telemetry_graphs.png")
    create_system_architecture_diagram("D:\\IOT oxygen cylender demo\\system_architecture.png")
