"""Draw the result figures of the manuscript from the retained records.

The analysis scripts of the artifact compute every number reported in the text
and tables. This script only redraws their figures in the common style of the
manuscript and writes them to article/figures/paper/. It reads the derived CSV
files and the JSONL records, and changes no result.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / 'experiments/results'
OUT = ROOT / 'article/figures/paper'
OUT.mkdir(parents=True, exist_ok=True)

FONTS = Path('/System/Library/Fonts/Supplemental')
for name in ['Arial.ttf', 'Arial Bold.ttf', 'Arial Italic.ttf', 'Arial Bold Italic.ttf']:
    if (FONTS / name).exists():
        font_manager.fontManager.addfont(str(FONTS / name))
plt.rcParams.update({
    'font.family': 'Arial', 'mathtext.fontset': 'custom', 'mathtext.rm': 'Arial',
    'mathtext.it': 'Arial:italic', 'mathtext.bf': 'Arial:bold',
    'font.size': 7.5, 'axes.titlesize': 7.5, 'axes.labelsize': 7.5, 'legend.fontsize': 6.8,
    'xtick.labelsize': 6.8, 'ytick.labelsize': 6.8, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'lines.linewidth': 1.2,
    'lines.markersize': 4, 'axes.grid': True, 'axes.grid.axis': 'y', 'grid.color': '#e3e3e3', 'grid.linewidth': 0.5,
    'legend.frameon': False, 'pdf.fonttype': 42, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.02,
    'axes.titlelocation': 'left', 'axes.titleweight': 'bold',
})
# Pure blue and pure red for the two main series, distinguished in grey scale by markers and line styles.
BLUE, RED, GREY, BLACK = '#0000FF', '#FF0000', '#555555', '#000000'
W = 4.6  # inches, at most 118 mm


def save(fig, name):
    fig.savefig(OUT / f'{name}.pdf')
    plt.close(fig)


def jsonl(name):
    return [json.loads(l) for l in (RES / name).read_text().splitlines() if l.strip()]


# Demand data: median and spread of the 30 normalized series of each source.
def data_profiles():
    fig, axes = plt.subplots(1, 2, figsize=(W, 1.9), constrained_layout=True)
    for ax, fname, letter, unit in [(axes[0], 'retail_weekly.csv', '(a) Retail, weekly sales', 'Week'),
                                    (axes[1], 'nhs_monthly.csv', '(b) Hospital, monthly attendances', 'Month')]:
        d = pd.read_csv(ROOT / 'data/processed' / fname, dtype={'series': str})
        mats = []
        for code, z in d.groupby('series', sort=False):
            v = z.sort_values('period').demand.to_numpy(float)
            den = np.mean(v[:13]) if unit == 'Week' else v[0]
            mats.append(v / max(den, 1))
        M = np.array(mats)
        t = np.arange(1, M.shape[1] + 1)
        q10, q25, q50, q75, q90 = np.percentile(M, [10, 25, 50, 75, 90], axis=0)
        color = BLUE if unit == 'Week' else RED
        ax.fill_between(t, q10, q90, color=color, alpha=.13, lw=0, label='10% to 90%')
        ax.fill_between(t, q25, q75, color=color, alpha=.30, lw=0, label='25% to 75%')
        ax.plot(t, q50, color=color, lw=1.4, label='Median')
        ax.axhline(1, color=GREY, lw=.6, ls=':')
        ax.set(xlabel=unit, ylabel='Normalized demand')
        if unit == 'Month':
            ax.set_xticks(range(1, 13))
        else:
            ax.axvspan(.5, 13.5, color='#f2f2f2', zorder=-3, lw=0)
            ax.text(7, ax.get_ylim()[1] * .95, 'calibration', ha='center', va='top', fontsize=6, color=GREY)
        ax.set_title(letter)
        if unit == 'Week':
            ax.legend(loc='upper right', fontsize=6)
    save(fig, 'data_profiles')


def main_results():
    return pd.read_csv(RES / 'all_results.csv')


def runtime(df):
    main = df[df.profile == 'main']
    ok = main[main.status == 'SOLVER_VALIDATED']
    paired = ok.pivot(index=['id', 'mode', 'family', 'seed'], columns='method', values='seconds').dropna().reset_index()
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.15), constrained_layout=True)
    ax = axes[0]
    for fam, c, mk in [('retail', BLUE, 'o'), ('hospital', RED, '^')]:
        z = paired[paired.family == fam]
        ax.scatter(z.ccg, z.multicut, s=14, color=c, marker=mk, alpha=.8, label=fam.capitalize(), lw=0)
    lo, hi = paired[['ccg', 'multicut']].min().min() * .7, paired[['ccg', 'multicut']].max().max() * 1.4
    ax.plot([lo, hi], [lo, hi], color=GREY, lw=.7, ls='--')
    ax.text(hi * .55, hi * .3, 'equal time', fontsize=6, color=GREY, rotation=45, ha='center', va='center')
    ax.set(xscale='log', yscale='log', xlim=(lo, hi), ylim=(lo, hi), xlabel='CCG time (s)', ylabel='Multicut time (s)')
    ax.grid(True, axis='both')
    ax.legend(loc='upper left')
    ax.set_title('(a) Paired times')
    ax = axes[1]
    for method, c, ls, lab in [('ccg', BLUE, '-', 'CCG'), ('multicut', RED, '--', 'Multicut')]:
        n = len(main[main.method == method])
        z = np.sort(ok[ok.method == method].seconds.to_numpy())
        ax.step(np.r_[z[0] * .8, z], np.r_[0, np.arange(1, len(z) + 1) / n], where='post', color=c, ls=ls, label=lab)
    ax.set(xscale='log', ylim=(0, 1), xlabel='Time (s)', ylabel='Share of runs validated')
    ax.legend(loc='upper left')
    ax.set_title('(b) Runs validated over time')
    save(fig, 'runtime')


def anytime_budgets():
    df = pd.read_csv(RES / 'revision_results.csv')
    long = df[(df.profile == 'extended') & (df.method.isin(['cold', 'warm'])) & (df.seed == 1)]
    fig, axes = plt.subplots(1, 2, figsize=(W, 1.95), constrained_layout=True, sharey=True)
    for ax, field, title in [(axes[0], 'feasible', '(a) Explanation available'), (axes[1], 'optimal', '(b) Optimality proved')]:
        for method, c, mk, ls, lab in [('cold', BLUE, 'o', '-', 'Cold start'), ('warm', RED, 's', '--', 'Initialized')]:
            counts = long[long.method == method].groupby('budget')[field].sum()
            ax.plot(counts.index, counts.values, color=c, marker=mk, ls=ls, mfc='white' if method == 'warm' else c, label=lab)
        ax.set(xlabel='Time budget (s)', xticks=[20, 60, 120, 300], ylim=(-.3, 6.4), yticks=range(7))
        ax.set_title(title)
    axes[0].set_ylabel('Queries (of 6)')
    axes[1].legend(loc='lower right')
    save(fig, 'anytime_budgets')


def sparsity(df):
    s = df[df.profile == 'sensitivity']
    fig, axes = plt.subplots(1, 2, figsize=(W, 1.95), constrained_layout=True)
    ax = axes[0]
    for fam, c, mk in [('retail', BLUE, 'o'), ('hospital', RED, '^')]:
        z = s[(s.family == fam) & (s['mode'] == 'weak') & (s.epsilon == 0)]
        counts = z.groupby('K').status.apply(lambda x: int((x == 'SOLVER_VALIDATED').sum()))
        ax.plot(counts.index, counts.values, color=c, marker=mk, label=fam.capitalize())
    ax.set(xlabel='Period budget $K_T$', ylabel='Foils explained (of 4)', xticks=[1, 2, 6], ylim=(-.2, 4.4), yticks=range(5))
    ax.legend(loc='lower right')
    ax.set_title('(a) Existence')
    ax = axes[1]
    styles = [('weak', 0.0, 'Weak', 'o', '-'), ('weak', .1, r'Approximate, $\varepsilon=0.1$', 's', '--'), ('strong', 0.0, r'Strong, $\gamma=0.1$', '^', ':')]
    for fam, c in [('retail', BLUE), ('hospital', RED)]:
        for mode, eps, lab, mk, ls in styles:
            z = s[(s.family == fam) & (s['mode'] == mode) & (s.epsilon == eps)]
            st = z.pivot(index='id', columns='K', values='status')
            common = set(st.index[(st == 'SOLVER_VALIDATED').all(axis=1)])
            v = z[z.id.isin(common)].groupby('K').objective.median()
            ax.plot(v.index, v.values, color=c, marker=mk, ls=ls, mfc='white' if mode != 'weak' or eps else c)
    ax.set(xlabel='Period budget $K_T$', ylabel='Median cost, paired foils', xticks=[1, 2, 6])
    handles = [Line2D([], [], color=GREY, marker=mk, ls=ls, mfc='white' if lab != 'Weak' else GREY, label=lab) for _, _, lab, mk, ls in styles]
    handles += [Line2D([], [], color=BLUE, lw=3, label='Retail'), Line2D([], [], color=RED, lw=3, label='Hospital')]
    fig.legend(handles=handles, fontsize=6.3, loc='lower center', ncol=5, bbox_to_anchor=(.5, -.12), handlelength=2.2)
    ax.set_title('(b) Cost')
    save(fig, 'sparsity')


def compound():
    df = pd.read_csv(RES / 'revision_results.csv')
    c = df[df.profile == 'compound']
    Ks = [1, 2, 3, 6]
    fig, axes = plt.subplots(1, 2, figsize=(W, 1.95), constrained_layout=True)
    ax = axes[0]
    for fam, col in [('retail', BLUE), ('hospital', RED)]:
        for mode, mk, ls in [('weak', 'o', '-'), ('strong', 's', '--')]:
            z = c[(c.family == fam) & (c.literals == 2) & (c['mode'] == mode)]
            piv = z.pivot(index='id', columns='K', values='optimal')
            common = set(piv.index[piv.all(axis=1)])
            if not common:
                continue
            v = z[z.id.isin(common)].groupby('K').upper_bound.median()
            ax.plot(v.index, v.values, color=col, marker=mk, ls=ls, mfc=col if mode == 'weak' else 'white',
                    label=f'{fam.capitalize()}, {mode} ($n$={len(common)})')
    ax.set(xlabel='Period budget $K_T$', ylabel='Median cost, paired foils', xticks=Ks)
    ax.legend(fontsize=6.2, loc='upper right')
    ax.set_title('(a) Two-literal foils, cost')
    ax = axes[1]
    for nlit, col, mks in [(2, GREY, ('o', 's')), (3, BLACK, ('^', 'D'))]:
        for (mode, ls), mk in zip([('weak', '-'), ('strong', '--')], mks):
            z = c[(c.literals == nlit) & (c['mode'] == mode)]
            v = z.groupby('K').optimal.sum()
            ax.plot(v.index, v.values, color=col, marker=mk, ls=ls, mfc=col if mode == 'weak' else 'white', label=f'{nlit} literals, {mode}')
    ax.set(xlabel='Period budget $K_T$', ylabel='Gaps closed (of 8)', xticks=Ks, ylim=(-.3, 8.5), yticks=range(0, 9, 2))
    ax.legend(fontsize=6.2, loc='lower right')
    ax.set_title('(b) Foils of two or three literals')
    save(fig, 'compound_sensitivity')


def audit_sparsity():
    S = pd.read_csv(RES / 'audit_sparsity.csv')
    Ks = [1, 2, 3, 4, 8]
    paired = set()
    for key, x in S.groupby(['id', 'k', 'mode', 'cb']):
        x = x.set_index('K')
        if all(k in x.index and bool(x.loc[k, 'optimal']) for k in Ks):
            paired.add(key)
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.0), constrained_layout=True)
    marks = {2: ('o', '-'), 3: ('s', '--'), 4: ('D', ':')}
    for cb, col in [(.8, BLUE), (.4, RED)]:
        for k, (mk, ls) in marks.items():
            x = S[(S.cb == cb) & (S.k == k)]
            xp = x[[(i, kk, md, c) in paired for i, kk, md, c in zip(x.id, x.k, x['mode'], x.cb)]]
            if len(xp):
                m = xp.groupby('K').cost.median()
                axes[0].plot(m.index, m.values, color=col, marker=mk, ls=ls, mfc=col if cb > .5 else 'white')
            axes[1].plot(Ks, [int(x[x.K == K].optimal.sum()) for K in Ks], color=col, marker=mk, ls=ls, mfc=col if cb > .5 else 'white')
    axes[0].set(xlabel='Period budget $K_T$', ylabel='Median edit cost, paired foils', xticks=Ks)
    axes[0].set_title('(a) Cost')
    axes[1].set(xlabel='Period budget $K_T$', ylabel='Gaps closed (of 20)', xticks=Ks, ylim=(-.5, 21))
    axes[1].set_title('(b) Optimality proved')
    handles = [Line2D([], [], color=GREY, marker=mk, ls=ls, label=f'{k} literals') for k, (mk, ls) in marks.items()]
    handles += [Line2D([], [], color=BLUE, lw=3, label=r'Edit bound $0.8c^0$'), Line2D([], [], color=RED, lw=3, label=r'Edit bound $0.4c^0$')]
    fig.legend(handles=handles, fontsize=6, loc='lower center', ncol=5, bbox_to_anchor=(.5, -.1), handlelength=2.2)
    save(fig, 'audit_sparsity')


def uc_example():
    bench = []
    for f in sorted(RES.glob('uc_bench_w*.jsonl')):
        bench += jsonl(f.name)
    sel = sorted([a for a in bench if a['levers'] == 'F-R' and a['result']['status'] == 'SOLVER_VALIDATED' and a['foil'][0][2] == 1],
                 key=lambda a: a['key'])
    a = sel[0]
    m = a['instance']
    G, T = len(m['pmin']), len(m['demand'])
    mat = lambda x: np.array(x, dtype=float).reshape(T, G).T if np.array(x).ndim == 1 else np.array(x, dtype=float)
    de = mat(a['result']['delta']) / np.array(m['noload'])[:, None]
    u = mat(a['result']['u'])
    names = [n.replace('_', ' ') for n in m['names']]
    g0, t0, _ = a['foil'][0]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.35), constrained_layout=True, sharey=True)
    for ax in axes:
        ax.grid(False)
        ax.set_xticks(range(T)); ax.set_xticklabels(range(1, T + 1), fontsize=6.2); ax.set_xlabel('Hour')
        ax.set_xticks(np.arange(-.5, T), minor=True); ax.set_yticks(np.arange(-.5, G), minor=True)
        ax.grid(which='minor', color='white', lw=.8); ax.tick_params(which='minor', length=0)
        for side in ['left', 'bottom']:
            ax.spines[side].set_visible(False)
    axes[0].imshow(u, cmap='Greys', vmin=0, vmax=1.5, aspect='auto')
    axes[0].set_yticks(range(G)); axes[0].set_yticklabels(names, fontsize=6.2)
    axes[0].set_title('(a) Counterfactual commitment')
    im = axes[1].imshow(np.where(np.abs(de) > 1e-9, de, np.nan), cmap=LinearSegmentedColormap.from_list('pure_red', ['#ffffff', RED]), vmin=0, vmax=.8, aspect='auto')
    axes[1].set_facecolor('#efefef')
    axes[1].tick_params(axis='y', length=0)
    for g, t in np.argwhere(np.abs(de) > 1e-9):
        axes[1].text(t, g, f'{100 * de[g, t]:+.0f}', ha="center", va="center", fontsize=5.8, color='white' if de[g, t] > .5 else 'black')
    axes[1].set_title('(b) No-load cost edits (%)')
    for ax in axes:
        ax.add_patch(Rectangle((t0 - 1.5, g0 - 1.5), 1, 1, fill=False, lw=1.4, ec=RED))
    axes[0].annotate('query', xy=(t0 - 1, g0 - 1.5), xytext=(t0 - 3.2, g0 - 3.2), fontsize=6, color=RED,
                     arrowprops=dict(arrowstyle='->', color=RED, lw=.8))
    save(fig, 'uc_example')


def robustness():
    z = pd.read_csv(RES / 'robustness.csv')
    fig, ax = plt.subplots(figsize=(W, 1.55), constrained_layout=True)
    rows = [('retail', 'weak'), ('retail', 'strong'), ('hospital', 'weak'), ('hospital', 'strong')]
    rng = np.random.default_rng(1)
    for i, (fam, mode) in enumerate(rows):
        v = 100 * z[(z.family == fam) & (z['mode'] == mode)].lower.to_numpy()
        col = BLUE if fam == 'retail' else RED
        ax.scatter(v, np.full(len(v), i) + rng.uniform(-.17, .17, len(v)), s=10, color=col, alpha=.75, lw=0,
                   marker='o' if mode == 'strong' else 'x' if False else 'o')
        if len(v):
            ax.plot([np.median(v)] * 2, [i - .3, i + .3], color='black', lw=1)
            ax.text(max(v.max(), .02) + .02, i, f'$n$={len(v)}', va='center', fontsize=6, color=GREY)
    ax.set_yticks(range(4)); ax.set_yticklabels([f'{f.capitalize()}, {m}' for f, m in rows])
    ax.set_xlabel('Estimated cost radius (%)'); ax.grid(True, axis='x'); ax.grid(False, axis='y')
    ax.set_ylim(3.6, -.6); ax.set_xlim(-.03, None)
    save(fig, 'robustness')


def audit_margin():
    M = pd.read_csv(RES / 'audit_margin.csv')
    ok = M[M.ok == True]
    g = sorted(ok.gamma.unique())
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.05), constrained_layout=True)
    ax = axes[0]
    data = [100 * ok[ok.gamma == x].radius.dropna().to_numpy() for x in g]
    bp = ax.boxplot(data, positions=range(len(g)), widths=.55, patch_artist=True, showfliers=True,
                    flierprops=dict(marker='o', ms=2, mfc=GREY, mec='none'), medianprops=dict(color='black', lw=1))
    for b in bp['boxes']:
        b.set(facecolor='#d9d9ff', edgecolor=BLUE, lw=.7)
    for k in ['whiskers', 'caps']:
        for l in bp[k]:
            l.set(color=BLUE, lw=.7)
    ax.set_xticks(range(len(g))); ax.set_xticklabels([f'{x:g}' for x in g])
    ax.set(xlabel=r'Margin $\gamma$', ylabel='Cost radius (%)')
    ax.set_title('(a) What a margin buys')
    ax = axes[1]
    pts = [(x, ok[ok.gamma == x].cost.median(), 100 * ok[ok.gamma == x].radius.median()) for x in g]
    ax.plot([p[1] for p in pts], [p[2] for p in pts], color=RED, marker='o', mfc='white')
    offsets = {0.01: (6, -3), 0.05: (-26, 2), 0.1: (5, -4), 0.2: (5, -4), 0.5: (-30, -3)}
    for x, cst, r in pts:
        if x in offsets:
            ax.annotate(rf'$\gamma$={x:g}', (cst, r), xytext=offsets[x], textcoords="offset points", fontsize=6.2, color=GREY)
    ax.set(xlabel='Median edit cost', ylabel='Median cost radius (%)')
    ax.grid(True, axis='both')
    ax.set_title('(b) Price of stability')
    save(fig, 'audit_margin')


def case_study():
    recs = jsonl('main.jsonl')
    cases = sorted([a for a in recs if a['status'] == 'SOLVER_VALIDATED' and a['job']['method'] == 'ccg' and a['job']['mode'] == 'strong'
                    and a['instance']['family'] == 'retail' and a['instance']['I'] == 2], key=lambda a: a['key'])
    a = cases[0]
    m, r = a['instance'], a['result']
    I, T = m['I'], m['T']
    mat = lambda x: np.array(x, dtype=float).reshape((I, T), order='F')
    dem, ny, cy, rel = mat(m['demand']), mat(a['nominal_y']), mat(r['y']), mat(r['delta']) / mat(m['fixed'])
    fig, axes = plt.subplots(1, 2, figsize=(W, 1.85), constrained_layout=True, gridspec_kw={'width_ratios': [1, 1.25]})
    ax = axes[0]
    for i, col, mk in zip(range(I), [BLUE, RED], ['o', 's']):
        ax.plot(np.arange(1, T + 1), dem[i], color=col, marker=mk, label=f'Item {i + 1}')
    ax.set(xlabel='Week', ylabel='Normalized demand', xticks=range(1, T + 1))
    ax.legend(loc='upper left')
    ax.set_title('(a) Observed demand')
    ax = axes[1]
    ax.grid(False)
    for i in range(I):
        for t in range(T):
            y = I - 1 - i
            if ny[i, t] > .5:
                ax.add_patch(Rectangle((t + .62, y + .18), .76, .64, fill=False, ec=GREY, lw=.9, ls='--'))
            if cy[i, t] > .5:
                ax.add_patch(Rectangle((t + .72, y + .28), .56, .44, color=[BLUE, RED][i]))
            if abs(rel[i, t]) > 1e-9:
                ax.text(t + 1, y + .02, f'{100 * rel[i, t]:+.0f}%', ha='center', va='top', fontsize=6, color='black')
    ax.set(xlim=(.5, T + .5), ylim=(-.45, I), xticks=range(1, T + 1), yticks=[I - 1 - i + .5 for i in range(I)],
           yticklabels=[f'Item {i + 1}' for i in range(I)], xlabel='Week')
    ax.spines['left'].set_visible(False)
    ax.set_title('(b) Setups and cost edits')
    save(fig, 'case_study')


if __name__ == '__main__':
    df = main_results()
    data_profiles(); runtime(df); anytime_budgets(); sparsity(df); compound(); audit_sparsity()
    uc_example(); robustness(); audit_margin(); case_study()
