import matplotlib as mpl

def apply_figure_style(sizes=(8,7,6)):
    s1, s2, s3 = sizes
    mpl.rcParams.update({
        'font.size': s3,
        'axes.titlesize': s1,
        'axes.labelsize': s2,
        'xtick.labelsize': s3,
        'ytick.labelsize': s3,
        'legend.fontsize': s3,
    })
