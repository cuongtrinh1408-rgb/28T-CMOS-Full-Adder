"""Plot the eight-vector run and the isolated falling A-to-S transition."""
from pathlib import Path
import matplotlib.pyplot as plt
from verify import NG, ROOT, ngspice, check, falling_time

rows = list(ngspice(ROOT / 'circuit' / 'run.dat'))
samples = list(check(rows, NG))
t, a, b, ci, co, s = zip(*rows)
fig, axes = plt.subplots(5, 1, figsize=(10, 5.4), sharex=True)
fig.subplots_adjust(left=.08,right=.98,top=.9,bottom=.12,hspace=.15)
for ax, label, v, color in zip(axes, ['A','B','Ci','Co','S'], [a,b,ci,co,s],
                              ['#335774']*3 + ['#007c71','#b84a0b']):
    for j in range(0,8,2):
        ax.axvspan(200*j,200*(j+1),color='#eef3f8',lw=0)
    ax.plot(t, v, color=color, lw=1.8)
    ax.set(xlim=(0,1600), ylim=(-1,6), yticks=[0,5], xticks=range(0,1601,200))
    ax.set_ylabel(label,rotation=0,weight='bold',color=color,labelpad=16,va='center')
    ax.tick_params(length=0, pad=5, colors='#506077', labelsize=9)
    ax.spines[:].set_visible(False)
    ax.set_yticklabels(['0 V','5 V'])
for time, pattern, *_ in samples:
    axes[0].text(time,7,pattern,ha='center',weight='bold',color='#132f46')
axes[-1].set_xlabel('Time (ns)',labelpad=7)
fig.savefig(ROOT/'docs/eight-vectors.png',dpi=160)
fig, ax = plt.subplots(figsize=(8,3.0),layout='constrained')
ta, ts = [falling_time(rows,i,800)-800 for i in (0,4)]
for signal, color, label, edge in [(a,'#335774','A',ta),(s,'#b84a0b','S',ts)]:
    ax.plot([x-800 for x in t],signal,color=color,label=label,lw=2)
    ax.plot(edge,2.5,'o',color=color)
ax.axhline(2.5,color='#7c8a98',lw=.9,ls=':',zorder=0)
ax.annotate('',(ts,2.5),(ta,2.5),arrowprops=dict(arrowstyle='<->',color='#182e46'))
ax.text((ta+ts)/2,2.93,f'{ts-ta:.3f} ns',ha='center',weight='bold')
ax.set(xlim=(-.2,2.5),ylim=(-.4,5.6),yticks=[0,2.5,5],ylabel='Voltage (V)',xlabel='Time from start of the A ramp (ns)')
ax.legend(frameon=False,loc='upper right')
ax.spines[['top','right']].set_visible(False)
fig.savefig(ROOT/'docs/delay.png',dpi=160)
