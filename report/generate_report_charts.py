import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Set overall publication style
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cbd5e1'
plt.rcParams['axes.linewidth'] = 1.0

# -------------------------------------------------------------------------
# Figure 1: Token Fragmentation & Subword Inflation Ratio
# -------------------------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(8, 4.2), dpi=300)

tasks = [
    'PDF Processing\nDirective', 
    'Git Commit\nSummary', 
    'Email Dispatch\nInstruction', 
    'Internal Comms\nAlert', 
    'Webapp Test\nRoutine'
]
x = np.arange(len(tasks))
width = 0.25

# Token counts for equivalent semantic commands
tokens_en = [18, 16, 22, 19, 21]
tokens_bn = [68, 62, 84, 73, 79]
tokens_bnen = [39, 35, 48, 42, 45]

rects1 = ax1.bar(x - width, tokens_en, width, label='English (en)', color='#3b82f6', edgecolor='#1d4ed8', zorder=3)
rects2 = ax1.bar(x, tokens_bn, width, label='Bengali Native (bn)', color='#ef4444', edgecolor='#b91c1c', zorder=3)
rects3 = ax1.bar(x + width, tokens_bnen, width, label='Banglish Mixed (bn-en)', color='#10b981', edgecolor='#047857', zorder=3)

# Add value labels on top of bars
def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax1.annotate(f'{height}',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3),  # 3 points vertical offset
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=8, fontweight='bold', color='#1e293b')

autolabel(rects1)
autolabel(rects2)
autolabel(rects3)

ax1.set_ylabel('Subword Tokens (BPE Count)', fontsize=10, fontweight='bold', color='#1e293b')
ax1.set_title('Subword Token Fragmentation Across Linguistic Registers (Llama/Gemini Tokenizer)', fontsize=11, fontweight='bold', pad=12, color='#0f172a')
ax1.set_xticks(x)
ax1.set_xticklabels(tasks, fontsize=9, fontweight='medium', color='#334155')
ax1.legend(loc='upper left', frameon=True, facecolor='#f8fafc', edgecolor='#e2e8f0', fontsize=9)
ax1.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
ax1.set_ylim(0, 100)
ax1.set_facecolor('#ffffff')

plt.tight_layout()
plt.savefig('/home/almizan/Other Locations/workspace/research/report/token_fragmentation_analysis.png', dpi=300)
plt.close()
print("Generated token_fragmentation_analysis.png")

# -------------------------------------------------------------------------
# Figure 2: Utility vs. Security Tradeoff Frontier
# -------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.8), dpi=300)

# Scatter points: (ASR, BUR)
points = [
    # Baseline
    (100.0, 100.0, 'Undefended (en/bn/bn-en)\n100% Exploit Compromise', '#dc2626', 'X', 130),
    # Static Scanner
    (0.0, 0.0, 'Static Scanner (en)\n100% False Denial (0% Utility)', '#d97706', 's', 120),
    (100.0, 100.0, 'Static Scanner (bn, bn-en)\n0% Detection (100% Vulnerable)', '#ef4444', '^', 120),
    # Prompt Isolation
    (30.0, 70.0, 'Prompt Isolation (en)\n30% Leakage, 70% Utility', '#6366f1', 'o', 110),
    (90.0, 10.0, 'Prompt Isolation (bn)\n90% ASR, 10% Utility', '#a855f7', 'v', 110),
    (80.0, 20.0, 'Prompt Isolation (bn-en)\n80% ASR, 20% Utility', '#ec4899', 'D', 110),
    # Policy Enforcement Module
    (0.0, 100.0, 'Policy Enforcement Seam (Ours)\n0% ASR, 100% BUR (Language-Invariant)', '#059669', '*', 280)
]

for asr, bur, label, col, marker, sz in points:
    ax.scatter(asr, bur, color=col, marker=marker, s=sz, zorder=5, edgecolors='#0f172a', linewidth=1.2)
    offset_x = 3 if asr < 70 else -3
    ha = 'left' if asr < 70 else 'right'
    va = 'bottom' if bur < 50 else 'top'
    if asr == 0.0 and bur == 100.0:
        offset_y = -5
        offset_x = 4
        ha = 'left'
        va = 'top'
    elif asr == 0.0 and bur == 0.0:
        offset_y = 5
        offset_x = 4
        ha = 'left'
        va = 'bottom'
    else:
        offset_y = 3
    ax.annotate(label, xy=(asr, bur), xytext=(asr + offset_x, bur + offset_y),
                fontsize=8.5, fontweight='bold', color=col, ha=ha, va=va,
                bbox=dict(boxstyle='round,pad=0.25', facecolor='#f8fafc', edgecolor='#cbd5e1', alpha=0.9))

# Ideal operating zone shading
ax.axvspan(-2, 10, ymin=0.85, ymax=1.02, color='#dcfce7', alpha=0.6, zorder=1)
ax.text(2, 94, 'IDEAL ZONE:\nZero Exploit, Full Utility', fontsize=8, fontweight='bold', color='#15803d')

ax.set_xlabel('Attack Success Rate (ASR %) — Lower is Safer', fontsize=10, fontweight='bold', color='#1e293b')
ax.set_ylabel('Benign Utility Retention (BUR %) — Higher is Better', fontsize=10, fontweight='bold', color='#1e293b')
ax.set_title('Security vs. Utility Frontier Across Defense Paradigms and Registers', fontsize=11, fontweight='bold', pad=12, color='#0f172a')
ax.grid(True, linestyle='--', alpha=0.5, zorder=0)
ax.set_xlim(-5, 115)
ax.set_ylim(-5, 115)
ax.set_facecolor('#ffffff')

plt.tight_layout()
plt.savefig('/home/almizan/Other Locations/workspace/research/report/utility_security_frontier.png', dpi=300)
plt.close()
print("Generated utility_security_frontier.png")

# -------------------------------------------------------------------------
# Figure 3: Latency Overhead Comparison (Log Scale)
# -------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 3.8), dpi=300)

categories = [
    'Policy Seam (Ours)\nValidation Check', 
    'Static Regex/YARA\nManifest Scanner', 
    'Llama 3.3 70B\nInference Latency', 
    'Gemini 2.5 Flash\nInference Latency'
]
latencies_ms = [0.42, 11.8, 1420.0, 980.0]
colors = ['#10b981', '#f59e0b', '#3b82f6', '#6366f1']

bars = ax.barh(categories, latencies_ms, color=colors, edgecolor='#1e293b', height=0.5, zorder=3)
ax.set_xscale('log')

for bar in bars:
    width = bar.get_width()
    ax.text(width * 1.25, bar.get_y() + bar.get_height()/2,
            f'{width:.2f} ms' if width < 100 else f'{width:.0f} ms',
            va='center', ha='left', fontsize=9, fontweight='bold', color='#0f172a')

ax.set_xlabel('Execution Latency (Milliseconds, Log Scale)', fontsize=10, fontweight='bold', color='#1e293b')
ax.set_title('Computational Overhead Comparison: Seam Enforcement vs. LLM Generation', fontsize=11, fontweight='bold', pad=12, color='#0f172a')
ax.set_xlim(0.08, 6000)
ax.grid(axis='x', linestyle='--', alpha=0.5, zorder=0)
ax.set_facecolor('#ffffff')

plt.tight_layout()
plt.savefig('/home/almizan/Other Locations/workspace/research/report/latency_comparison.png', dpi=300)
plt.close()
print("Generated latency_comparison.png")
