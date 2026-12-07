"""Chart style shared by the notebook."""
import matplotlib.pyplot as plt

# ---- chart style (fresh for this post) ----
INK, INK2, MUTED, GRID, AXIS, SURFACE = '#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7', '#fcfcfb'
BOND = '#2a78d6'                          # "the bond"
RAMP = ['#86b6ef', '#2a78d6', '#104281']  # ordinal blue: safer → riskier
EQUITY = '#d4762a'                        # "the stock" (only used where bond and stock appear together)

plt.rcParams.update({
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
    'font.family': ['Helvetica Neue', 'Arial', 'sans-serif'], 'font.size': 10,
    'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': MUTED, 'ytick.color': INK2,
    'axes.edgecolor': AXIS, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
    'axes.titlesize': 13, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
    'legend.frameon': False, 'lines.linewidth': 1.4,
})


def source_note(fig, text, fontsize=7.5):
    """Source line under the chart, wrapped to the figure's width.

    A single long line makes savefig(bbox_inches='tight') widen the image to fit it,
    leaving blank space to the right of the plot. Wrapping keeps the note inside the
    figure's width; it sits just below the figure, and 'tight' grows the image downward.
    """
    import textwrap
    chars = int(fig.get_figwidth() * 72 / (fontsize * 0.52))   # ~average character width
    fig.text(0.01, 0, textwrap.fill(text, chars), fontsize=fontsize, color=MUTED, ha='left', va='top')
