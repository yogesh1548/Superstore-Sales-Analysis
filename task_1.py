"""
DATHEON - Superstore Sales Analysis (Task 1)

Analyzes customer purchase volume, monthly seasonality, category-wise revenue
and discount sensitivity for the Superstore dataset.

Usage:   python task_1.py
Input:   superstore_sales.csv (same folder)
Output:  console summaries + PNG charts in ./visualizations/
The same analysis, with narrative and executive takeaways, is in superstore_analysis.ipynb.
"""
import matplotlib
matplotlib.use('Agg')          # headless: save charts without opening windows
import pandas as pd

def display(obj):
    """Notebook display() replacement: print tables to the console."""
    print((obj.data if hasattr(obj, 'data') else obj).to_string()); print()

import pandas as pd, numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

# Palette: blue / orange / aqua are the first three validated categorical slots
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
INK, MUTED, GRID = '#191919', '#666666', '#e6e6e6'

sns.set_theme(style='white', rc={
    'axes.edgecolor': GRID, 'axes.labelcolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'axes.titlecolor': INK, 'axes.titleweight': 'bold', 'axes.titlesize': 13, 'axes.titlelocation': 'left',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID,
    'grid.linewidth': 0.8, 'figure.dpi': 110, 'figure.facecolor': 'white'})
def usd(v, k=False, d=0):
    sign = '-' if v < 0 else ''
    return f'{sign}${abs(v)/1e3:,.{d}f}K' if k else f'{sign}${abs(v):,.{d}f}'
money = mtick.FuncFormatter(lambda v, _: usd(v, k=abs(v) >= 1e3))

from pathlib import Path
BASE = Path(__file__).resolve().parent
PATH = BASE / 'superstore_sales.csv'
OUT = BASE / 'visualizations'; OUT.mkdir(exist_ok=True)
def save_show(name):
    plt.savefig(OUT / f'{name}.png', dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
raw = pd.read_csv(PATH)
print('Raw shape:', raw.shape)

# Order rows are the ones with a Sales value
orders = raw[raw['Sales'].notna()].copy()

# Appended Returns table: header row 'Returned','Order ID', then 'Yes', <OrderID>
tail = raw[raw['Sales'].isna()]
ret_start = tail.index[tail['Row ID'] == 'Returned'][0]
returns = (raw.loc[ret_start + 1:, ['Row ID', 'Order ID']]
              .rename(columns={'Row ID': 'Returned'}).drop_duplicates())
returned_ids = set(returns['Order ID'])

print(f'Order rows: {len(orders):,}   |   split-out lookup rows: {len(tail):,}')
print(f'Returned orders: {len(returned_ids)}')
print('Full-row duplicates in order data:', orders.duplicated().sum())
print('Duplicate Row IDs:', orders['Row ID'].duplicated().sum())

# Types and dates
orders['Row ID'] = orders['Row ID'].astype(int)
orders['Quantity'] = orders['Quantity'].astype(int)
orders['Order Date'] = pd.to_datetime(orders['Order Date'], format='%m/%d/%Y')
orders['Ship Date']  = pd.to_datetime(orders['Ship Date'],  format='%m/%d/%Y')
orders['Year']       = orders['Order Date'].dt.year
orders['Month']      = orders['Order Date'].dt.month
orders['Year-Month'] = orders['Order Date'].dt.to_period('M')
orders['Returned']   = orders['Order ID'].isin(returned_ids)

# Remaining nulls
nulls = orders.isna().sum()
print('\nRemaining nulls:'); print(nulls[nulls > 0])

# Postal Code is the only gap: 11 rows, all Burlington, Vermont (a known issue in this dataset).
print(orders.loc[orders['Postal Code'].isna(), ['City', 'State']].drop_duplicates())
orders.loc[orders['Postal Code'].isna(), 'Postal Code'] = 5401   # Burlington, VT
orders['Postal Code'] = orders['Postal Code'].astype(int).astype(str).str.zfill(5)

df = orders
print('\nClean shape:', df.shape, '| Date range:', df['Order Date'].min().date(), 'to', df['Order Date'].max().date())
print('Nulls left:', int(df.isna().sum().sum()))

total_sales, total_profit = df['Sales'].sum(), df['Profit'].sum()
kpi = pd.Series({
    'Total sales': f'${total_sales:,.0f}',
    'Total profit': f'${total_profit:,.0f}',
    'Profit margin': f'{total_profit/total_sales:.1%}',
    'Orders': f"{df['Order ID'].nunique():,}",
    'Customers': f"{df['Customer ID'].nunique():,}",
    'Avg order value': f"${total_sales/df['Order ID'].nunique():,.0f}",
    'Loss-making line items': f"{(df['Profit']<0).mean():.1%}",
})
print(kpi.to_string()); print()

def summarize(by):
    g = df.groupby(by).agg(Sales=('Sales','sum'), Profit=('Profit','sum'),
                           Orders=('Order ID','nunique'), Units=('Quantity','sum'),
                           AvgDiscount=('Discount','mean'))
    g['Margin'] = g['Profit'] / g['Sales']
    g['Sales share'] = g['Sales'] / g['Sales'].sum()
    return g.sort_values('Sales', ascending=False)

fmt = {'Sales':'${:,.0f}','Profit':'${:,.0f}','Orders':'{:,}','Units':'{:,}',
       'AvgDiscount':'{:.1%}','Margin':'{:.1%}','Sales share':'{:.1%}'}
by_cat, by_reg, by_seg = summarize('Category'), summarize('Region'), summarize('Segment')
for name, t in [('Category', by_cat), ('Region', by_reg), ('Segment', by_seg)]:
    print(f'--- {name} ---'); display(t.style.format(fmt))

# Combined view requested in the brief: Category x Region x Segment
combo = (df.groupby(['Category','Region','Segment'])
           .agg(Sales=('Sales','sum'), Profit=('Profit','sum')).reset_index())
combo['Margin'] = combo['Profit'] / combo['Sales']
print('Worst 8 Category-Region-Segment cells by profit:')
display(combo.sort_values('Profit').head(8).style.format({'Sales':'${:,.0f}','Profit':'${:,.0f}','Margin':'{:.1%}'}))

fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=False)
for ax, (name, t) in zip(axes, [('Category', by_cat), ('Region', by_reg), ('Segment', by_seg)]):
    m = t[['Sales','Profit']].reset_index().melt(id_vars=name, var_name='Measure', value_name='USD')
    sns.barplot(data=m, x=name, y='USD', hue='Measure', palette={'Sales': BLUE, 'Profit': AQUA},
                ax=ax, gap=0.1)
    ax.set_title(f'Sales and profit by {name.lower()}'); ax.set_xlabel(''); ax.set_ylabel('')
    ax.yaxis.set_major_formatter(money); ax.grid(axis='x', visible=False)
    ax.tick_params(axis='x', labelsize=9)
    for c in ax.containers:
        ax.bar_label(c, labels=[f'${v/1e3:,.0f}K' for v in c.datavalues], fontsize=8, color=INK, padding=2)
    if ax is not axes[0]: ax.get_legend().remove()
    else: ax.legend(frameon=False, loc='upper right')
plt.tight_layout(); save_show('01_sales_profit_by_category_region_segment')

# Profit margin heat-map: Region x Category (diverging around 0%, grey midpoint)
from matplotlib.colors import LinearSegmentedColormap
div = LinearSegmentedColormap.from_list('div', [ORANGE, '#e9e9e9', BLUE])
pm = df.pivot_table(index='Region', columns='Category', values=['Profit','Sales'], aggfunc='sum')
margin = pm['Profit'] / pm['Sales']
fig, ax = plt.subplots(figsize=(7.5, 3.8))
sns.heatmap(margin, annot=True, fmt='.1%', cmap=div, center=0, vmin=-0.2, vmax=0.2,
            linewidths=2, linecolor='white', cbar_kws={'label': 'Profit margin', 'format': mtick.PercentFormatter(1.0, 0)}, ax=ax)
ax.set_title('Profit margin by region and category'); ax.set_xlabel(''); ax.set_ylabel(''); ax.grid(False)
plt.tight_layout(); save_show('02_profit_margin_region_x_category')

# Sub-category profit: where is money made and lost?
sub = df.groupby(['Category','Sub-Category']).agg(Sales=('Sales','sum'), Profit=('Profit','sum')).reset_index()
sub['Margin'] = sub['Profit'] / sub['Sales']
sub = sub.sort_values('Profit')
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh(sub['Sub-Category'], sub['Profit'], color=np.where(sub['Profit'] < 0, ORANGE, BLUE), height=0.7)
for y, (p, m) in enumerate(zip(sub['Profit'], sub['Margin'])):
    ax.text(p + (1500 if p >= 0 else -1500), y, f'{usd(p, True, 1)}  ({m:.0%})', va='center',
            ha='left' if p >= 0 else 'right', fontsize=8.5, color=INK)
ax.axvline(0, color=MUTED, lw=1); ax.xaxis.set_major_formatter(money)
ax.set_xlim(sub['Profit'].min() * 1.9, sub['Profit'].max() * 1.35)
ax.set_title('Profit by sub-category (margin in brackets); orange = loss-making'); ax.grid(axis='y', visible=False)
plt.tight_layout(); save_show('03_profit_by_subcategory')

monthly = (df.groupby('Year-Month').agg(Sales=('Sales','sum'), Profit=('Profit','sum'), Orders=('Order ID','nunique'))
             .rename_axis('ym').reset_index())
monthly['Date'] = monthly['ym'].dt.to_timestamp()
monthly['Sales 3M avg'] = monthly['Sales'].rolling(3).mean()
monthly['MoM %'] = monthly['Sales'].pct_change()

fig, ax = plt.subplots(figsize=(13, 4.8))
ax.plot(monthly['Date'], monthly['Sales'], color=BLUE, lw=2, marker='o', ms=4, label='Monthly sales')
ax.plot(monthly['Date'], monthly['Sales 3M avg'], color=ORANGE, lw=2, ls='--', label='3-month moving average')
peaks = monthly[monthly['Date'].dt.month.eq(11)]
for _, r in peaks.iterrows():
    ax.annotate(f"Nov {r['Date'].year}\n${r['Sales']/1e3:,.0f}K", (r['Date'], r['Sales']), xytext=(0, 12),
                textcoords='offset points', ha='center', fontsize=8.5, color=INK)
ax.yaxis.set_major_formatter(money); ax.set_ylim(0, monthly['Sales'].max() * 1.18)
ax.set_title('Monthly sales velocity, 2015-2018'); ax.set_xlabel(''); ax.set_ylabel('')
ax.grid(axis='x', visible=False); ax.legend(frameon=False, loc='upper left')
plt.tight_layout(); save_show('04_monthly_sales_velocity')

# Seasonality: average share of each year's sales that lands in each calendar month
ym = df.pivot_table(index='Year', columns='Month', values='Sales', aggfunc='sum')
share = ym.div(ym.sum(axis=1), axis=0)
avg_share = share.mean()
seas = pd.DataFrame({'Share of annual sales': avg_share, 'Avg monthly sales': ym.mean()})
seas.index = pd.to_datetime(seas.index, format='%m').strftime('%b')

fig, axes = plt.subplots(1, 2, figsize=(14, 4.6), gridspec_kw={'width_ratios': [1.15, 1]})
hi = avg_share.rank(ascending=False) <= 3
axes[0].bar(seas.index, seas['Share of annual sales'], color=np.where(hi, BLUE, '#a9c9f0'), width=0.7)
for i, v in enumerate(seas['Share of annual sales']):
    axes[0].text(i, v + 0.003, f'{v:.0%}', ha='center', fontsize=9, color=INK)
axes[0].axhline(1/12, color=MUTED, lw=1, ls=':'); axes[0].text(-0.4, 1/12 + 0.004, 'even split = 8.3%', ha='left', fontsize=8.5, color=MUTED)
axes[0].yaxis.set_major_formatter(mtick.PercentFormatter(1.0, 0)); axes[0].grid(axis='x', visible=False)
axes[0].set_title('Average share of annual sales by month')

sns.heatmap(share.mul(100), annot=True, fmt='.0f', cmap=sns.light_palette(BLUE, as_cmap=True), cbar=False,
            linewidths=2, linecolor='white', ax=axes[1], annot_kws={'fontsize': 9})
axes[1].set_xticklabels(seas.index, rotation=0); axes[1].set_title('% of each year\'s sales, by month')
axes[1].set_xlabel(''); axes[1].set_ylabel(''); axes[1].grid(False)
plt.tight_layout(); save_show('05_monthly_seasonality')

top3 = avg_share.nlargest(3)
print('Top 3 months:', ', '.join(pd.to_datetime(top3.index, format='%m').strftime('%b')), f'= {top3.sum():.1%} of annual sales')
print('Weakest 2 months (Jan+Feb):', f'{avg_share.loc[[1,2]].sum():.1%}')

# Yearly growth and margin
yr = df.groupby('Year').agg(Sales=('Sales','sum'), Profit=('Profit','sum'))
yr['Margin'] = yr['Profit'] / yr['Sales']; yr['Sales growth'] = yr['Sales'].pct_change()
cagr = (yr['Sales'].iloc[-1] / yr['Sales'].iloc[0]) ** (1/3) - 1
display(yr.style.format({'Sales':'${:,.0f}','Profit':'${:,.0f}','Margin':'{:.1%}','Sales growth':'{:.1%}'}))
print(f'2015-2018 sales CAGR: {cagr:.1%}')

cust = df.groupby('Customer ID').agg(Sales=('Sales','sum'), Profit=('Profit','sum'),
                                     Orders=('Order ID','nunique'), Units=('Quantity','sum')).sort_values('Sales', ascending=False)
cust['cum_share'] = cust['Sales'].cumsum() / cust['Sales'].sum()
cust['rank_pct'] = np.arange(1, len(cust) + 1) / len(cust)
top20_share = cust.loc[cust['rank_pct'] <= 0.2, 'Sales'].sum() / cust['Sales'].sum()
repeat = (cust['Orders'] > 1).mean()
print(f"Customers: {len(cust)} | median orders/customer: {cust['Orders'].median():.0f} | repeat customers: {repeat:.1%}")
print(f"Top 20% of customers = {top20_share:.1%} of sales | median lifetime spend ${cust['Sales'].median():,.0f}")
print(f"Customers with negative lifetime profit: {(cust['Profit']<0).sum()} ({(cust['Profit']<0).mean():.1%})")

fig, axes = plt.subplots(1, 2, figsize=(14, 4.6))
sns.histplot(cust['Orders'], bins=range(1, 19), color=BLUE, edgecolor='white', ax=axes[0])
axes[0].axvline(cust['Orders'].median(), color=ORANGE, lw=2, ls='--'); axes[0].text(cust['Orders'].median() + 0.2, axes[0].get_ylim()[1]*0.92, f"median {cust['Orders'].median():.0f}", color=INK, fontsize=9)
axes[0].set_title('Orders per customer (4 years)'); axes[0].set_xlabel('Orders'); axes[0].set_ylabel('Customers'); axes[0].grid(axis='x', visible=False)
axes[1].plot(cust['rank_pct'], cust['cum_share'], color=BLUE, lw=2.5)
axes[1].plot([0, 1], [0, 1], color=MUTED, lw=1, ls=':')
axes[1].scatter([0.2], [top20_share], color=ORANGE, s=60, zorder=5, edgecolor='white', linewidth=2)
axes[1].annotate(f'Top 20% of customers\n= {top20_share:.0%} of sales', (0.2, top20_share), xytext=(0.32, top20_share - 0.17), fontsize=9.5, color=INK,
                 arrowprops=dict(arrowstyle='-', color=MUTED))
axes[1].xaxis.set_major_formatter(mtick.PercentFormatter(1.0, 0)); axes[1].yaxis.set_major_formatter(mtick.PercentFormatter(1.0, 0))
axes[1].set_title('Customer concentration (cumulative sales)'); axes[1].set_xlabel('Customers, ranked by spend'); axes[1].set_ylabel('')
plt.tight_layout(); save_show('06_customer_purchase_volume')

bands = pd.cut(df['Discount'], [-0.001, 0, 0.1, 0.2, 0.3, 0.5, 0.8],
               labels=['0%', '1-10%', '11-20%', '21-30%', '31-50%', '51-80%'])
disc = df.groupby(bands, observed=True).agg(Items=('Sales','size'), Sales=('Sales','sum'), Profit=('Profit','sum'),
                                            AvgProfit=('Profit','mean'))
disc['Margin'] = disc['Profit'] / disc['Sales']; disc['Share of items'] = disc['Items'] / disc['Items'].sum()
display(disc.style.format({'Items':'{:,}','Sales':'${:,.0f}','Profit':'${:,.0f}','AvgProfit':'${:,.1f}','Margin':'{:.1%}','Share of items':'{:.1%}'}))
print(f"Correlation Discount vs Profit: {df['Discount'].corr(df['Profit']):.2f}")
print(f"Correlation Discount vs Profit margin (Profit/Sales): {df['Discount'].corr(df['Profit']/df['Sales']):.2f}")

# Discount-vs-profit scatter (discount levels are discrete, so add horizontal jitter)
rng = np.random.default_rng(42)
s = df.copy(); s['Disc_j'] = s['Discount'] + rng.normal(0, 0.006, len(s)); s['Loss'] = s['Profit'] < 0
lim = s['Profit'].quantile([0.005, 0.995]).values       # trim extreme outliers for readability only

fig, ax = plt.subplots(figsize=(11, 5.6))
for loss, col, lab in [(False, BLUE, 'Profitable line item'), (True, ORANGE, 'Loss-making line item')]:
    d = s[s['Loss'] == loss]
    ax.scatter(d['Disc_j'], d['Profit'], s=11, alpha=0.35, color=col, edgecolor='none', label=lab)
mean_by = df.groupby('Discount')['Profit'].mean()
ax.plot(mean_by.index, mean_by.values, color=INK, lw=2, marker='o', ms=6, mfc='white', mew=2, label='Average profit at each discount level')
ax.axhline(0, color=MUTED, lw=1)
ax.set_ylim(lim); ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0, 0)); ax.yaxis.set_major_formatter(money)
ax.set_xlabel('Discount'); ax.set_ylabel('Profit per line item')
ax.set_title('Discount vs profit: profit turns negative above ~20% discount')
ax.legend(frameon=False, loc='lower left', markerscale=2.2); ax.grid(axis='x', visible=False)
plt.tight_layout(); save_show('07_discount_vs_profit_scatter')
print(f'(y-axis trimmed to the 0.5-99.5 percentile range: {lim[0]:,.0f} to {lim[1]:,.0f})')

fig, axes = plt.subplots(1, 2, figsize=(14, 4.6))
axes[0].bar(disc.index.astype(str), disc['AvgProfit'], color=np.where(disc['AvgProfit'] < 0, ORANGE, BLUE), width=0.7)
for i, v in enumerate(disc['AvgProfit']):
    axes[0].text(i, v + (3 if v >= 0 else -3), usd(v), ha='center', va='bottom' if v >= 0 else 'top', fontsize=9, color=INK)
axes[0].axhline(0, color=MUTED, lw=1); axes[0].set_title('Average profit per line item, by discount band'); axes[0].grid(axis='x', visible=False)
axes[0].set_xlabel('Discount band'); axes[0].yaxis.set_major_formatter(money); axes[0].set_ylim(disc['AvgProfit'].min()*1.25, disc['AvgProfit'].max()*1.2)

axes[1].bar(disc.index.astype(str), disc['Profit'], color=np.where(disc['Profit'] < 0, ORANGE, BLUE), width=0.7)
for i, v in enumerate(disc['Profit']):
    axes[1].text(i, v + (4000 if v >= 0 else -4000), usd(v, True), ha='center', va='bottom' if v >= 0 else 'top', fontsize=9, color=INK)
axes[1].axhline(0, color=MUTED, lw=1); axes[1].set_title('Total profit by discount band'); axes[1].grid(axis='x', visible=False)
axes[1].set_xlabel('Discount band'); axes[1].yaxis.set_major_formatter(money); axes[1].set_ylim(disc['Profit'].min()*1.25, disc['Profit'].max()*1.15)
plt.tight_layout(); save_show('08_discount_band_profit')

# Where the deep discounts hit: category/sub-category/region
deep = df['Discount'] >= 0.3
print(f"Items discounted >=30%: {deep.sum():,} ({deep.mean():.1%} of items), profit ${df.loc[deep,'Profit'].sum():,.0f} "
      f"vs ${df.loc[~deep,'Profit'].sum():,.0f} on the rest")
t = df.groupby(['Category','Sub-Category']).apply(
    lambda g: pd.Series({'Avg discount': g['Discount'].mean(), 'Profit': g['Profit'].sum(),
                         'Profit at <=20% disc': g.loc[g['Discount']<=0.2,'Profit'].sum(),
                         'Profit at >20% disc': g.loc[g['Discount']>0.2,'Profit'].sum()}), include_groups=False)
display(t.sort_values('Profit').head(6).style.format({'Avg discount':'{:.1%}','Profit':'${:,.0f}','Profit at <=20% disc':'${:,.0f}','Profit at >20% disc':'${:,.0f}'}))
reg_disc = df.groupby('Region').agg(AvgDiscount=('Discount','mean'), Margin=('Profit', 'sum'), Sales=('Sales','sum'))
reg_disc['Margin'] = reg_disc['Margin'] / reg_disc['Sales']
display(reg_disc.drop(columns='Sales').style.format({'AvgDiscount':'{:.1%}','Margin':'{:.1%}'}))
st = df.groupby('State')['Profit'].sum().sort_values()
print('Loss-making states:', (st < 0).sum(), '| worst 5:'); display(st.head(5).to_frame('Profit').style.format('${:,.0f}'))

# Returns (from the appended Returns table)
ret_share = df.loc[df['Returned'], 'Sales'].sum() / df['Sales'].sum()
print(f"Returned orders: {df.loc[df['Returned'],'Order ID'].nunique()} of {df['Order ID'].nunique()} "
      f"({df.loc[df['Returned'],'Order ID'].nunique()/df['Order ID'].nunique():.1%}) | {ret_share:.1%} of sales value")

print(f'Done. Charts saved to {OUT}')
