"""
generate_iilm_logo.py — Creates an elegant university crest/logo badge for Slide 1.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_iilm_logo(out_path):
    fig, ax = plt.subplots(figsize=(6, 2.2), facecolor='#0B1120')
    ax.set_facecolor('#0B1120')
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 110)
    ax.axis('off')
    
    # Shield / Emblem
    shield = patches.Polygon([[25, 95], [65, 95], [65, 50], [45, 20], [25, 50]], closed=True,
                             facecolor='#132240', edgecolor='#38BDF8', lw=2)
    ax.add_patch(shield)
    
    # Inner emblem design
    inner = patches.Polygon([[32, 90], [58, 90], [58, 52], [45, 28], [32, 52]], closed=True,
                            facecolor='#0F172A', edgecolor='#14B8A6', lw=1.2)
    ax.add_patch(inner)
    ax.text(45, 60, "IILM", color='#38BDF8', fontsize=11, fontweight='bold', ha='center', va='center')

    # University Typography
    ax.text(80, 78, "IILM UNIVERSITY", color='#F8FAFC', fontsize=18, fontweight='bold', va='center')
    ax.text(80, 56, "School of Computer Science & Engineering", color='#38BDF8', fontsize=10, fontweight='bold', va='center')
    ax.text(80, 36, "B.Tech CSE (Artificial Intelligence & Machine Learning)", color='#94A3B8', fontsize=8.5, va='center')
    ax.text(80, 20, "Major Project Evaluation — Academic Year 2026", color='#64748B', fontsize=7.5, va='center')

    plt.tight_layout()
    plt.savefig(out_path, dpi=200, facecolor=fig.get_facecolor(), edgecolor='none', bbox_inches='tight')
    plt.close()
    print(f"Created IILM logo badge at {out_path}")

if __name__ == "__main__":
    create_iilm_logo("D:\\IOT oxygen cylender demo\\iilm_logo.png")
