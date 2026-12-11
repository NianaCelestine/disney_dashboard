"""Beyond the Magic | Streamlit dashboard. Run: python -m streamlit run app.py"""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, FuncFormatter
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Beyond the Magic | Disney Parks', page_icon='✦', layout='wide')
st.html("""<style>
.stApp {background:#f7f1e5;color:#14274c}
[data-testid="stMainBlockContainer"] {max-width:1320px;padding-top:2.2rem;}
[data-testid="stSidebar"] {background:#fffaf0;}
h1,h2,h3 {font-family:Georgia,serif;color:#14274c;}
[data-testid="stMetric"] {background:#fffcf6;border:1px solid #d8bd80;border-radius:12px;padding:16px;}
[data-testid="stMetricValue"] {color:#14274c;}
</style>""")


st.html("""<div style="background:radial-gradient(ellipse at 80% 25%,#304d82,#0b1935 80%);border:1px solid #a88a52;border-radius:18px;padding:26px 30px;color:#fff9eb;font-family:Arial,sans-serif;overflow:hidden;margin:10px 0 18px"><div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px"><div style="flex:1;min-width:250px"><div style="font-size:11px;color:#e7c983;letter-spacing:3px;font-weight:bold">WALT DISNEY WORLD / PARKS &amp; EXPERIENCES</div><div style="font:bold 48px Georgia,serif;margin:14px 0 6px">Beyond the Magic</div><div style="font:italic 20px Georgia,serif;color:#e7c983">The intelligence behind the experience</div><div style="font-size:14px;color:#cbd8ed;line-height:1.6;margin-top:16px">Three decisions. One magical future.<br>Attraction efficiency, strategic capacity &amp; dining performance.</div></div>
<svg viewBox="0 0 360 210" width="320" style="max-width:100%;height:auto" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Fairytale castle and golden shooting star"><g stroke="#e7c983" fill="none" stroke-width="1.3"><path d="M25 112 Q155 -39 303 38" stroke-dasharray="3 5"/><path d="M43 49h12m-6-6v12M85 24h8m-4-4v8M245 21h10m-5-5v10M316 95h14m-7-7v14M15 145h10m-5-5v10M281 76h8m-4-4v8"/></g><path d="M303 25l3 10 10 3-10 3-3 10-3-10-10-3 10-3z" fill="#fff0c5"/><g fill="#91acd6" stroke="#d7e2f4" stroke-width=".7"><path d="M45 180v-65h28v65M59 77L37 116h44zM80 180v-43h23v43M91 110l-17 28h34zM105 180V95h32v85M121 56L99 96h44zM140 180V78h26v102M153 36l-21 43h42zM168 180V60h29v120M182 10l-23 51h45zM201 180V91h29v89M215 51l-22 41h44zM234 180v-45h23v45M245 108l-17 28h34zM262 180v-65h28v65M276 77l-22 39h44zM63 147h212v39H63z"/></g><g fill="#172c52"><path d="M165 186v-23q17-28 34 0v23z"/><path d="M55 128h8v12h-8zM117 111h8v15h-8zM178 79h8v17h-8zM211 108h8v15h-8zM272 128h8v12h-8z"/></g><path d="M30 187H322" stroke="#e7c983" stroke-width="1.5"/></svg></div><div style="border-top:1px solid #776e68;margin-top:10px;padding-top:14px;display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;color:#cbd8ed;font-size:12px"><span>APRIL–SEPTEMBER 2024 · SIMULATED OPERATIONS</span><span style="color:#e7c983;font-weight:bold">30 ATTRACTIONS / 5 PARKS / 22 RESTAURANTS</span></div></div>""")

try:
    for filename in ['Disney_Restauraunts.xlsx','Disney_Rides.xlsx']:
        if not (ROOT / filename).exists():
            raise FileNotFoundError(f'Upload {filename} to the working directory.')
    restaurants = pd.read_excel(ROOT / 'Disney_Restauraunts.xlsx', sheet_name='Restaurants')
    rides = pd.read_excel(ROOT / 'Disney_Rides.xlsx', sheet_name='Rides')
    park_months = pd.read_excel(ROOT / 'Disney_Rides.xlsx', sheet_name='Park months')
    restaurant_guide = pd.read_excel(ROOT / 'Disney_Restauraunts.xlsx', sheet_name='Field guide')
    ride_guide = pd.read_excel(ROOT / 'Disney_Rides.xlsx', sheet_name='Field guide')
except FileNotFoundError as exc:
    st.error(str(exc)); st.stop()

for frame, keys in [(rides,['Park','Ride']),(restaurants,['Park','Restaurant']),(park_months,['Park'])]:
    frame['Month']=pd.to_datetime(frame['Month'])
    assert not frame.duplicated(keys+['Month']).any()
    assert frame.groupby(keys)['Month'].nunique().eq(6).all()
    assert frame['Month'].min()==pd.Timestamp('2024-04-01') and frame['Month'].max()==pd.Timestamp('2024-09-01')
assert (rides['Rider boardings']<=rides['Available rider places']).all()
assert (park_months['Skipped a ride for wait']<=park_months['Exit surveys']).all()
def totals(frame,name,cols):
    frame=frame.copy()
    required=cols+['Survey responses','Guest rating (1–5)']
    assert frame[required].notna().all().all() and frame[required].ge(0).all().all()
    frame['Rating points']=frame['Guest rating (1–5)']*frame['Survey responses']
    out=frame.groupby(['Park',name],as_index=False)[cols+['Survey responses','Rating points']].sum()
    assert out['Survey responses'].gt(0).all()
    out['Rating']=out['Rating points']/out['Survey responses']
    return out
r=totals(rides,'Ride',['Rider boardings','Available rider places','Operating cost (USD)'])
assert r[['Rider boardings','Available rider places']].gt(0).all().all()
r['Utilization']=r['Rider boardings']/r['Available rider places']
r['Cost per boarding']=r['Operating cost (USD)']/r['Rider boardings']
p=park_months.groupby('Park',as_index=False)[['Park admissions','Exit surveys','Skipped a ride for wait']].sum()
assert len(p)==5 and park_months['Exit surveys'].gt(0).all()
p['Skip rate']=p['Skipped a ride for wait']/p['Exit surveys']
park_months['Skip rate']=park_months['Skipped a ride for wait']/park_months['Exit surveys']
d=totals(restaurants,'Restaurant',['Diners served','Net sales (USD)','Food cost (USD)','Labor cost (USD)','Other direct cost (USD)'])
assert d[['Diners served','Net sales (USD)']].gt(0).all().all()
d['Contribution']=d['Net sales (USD)']-d[['Food cost (USD)','Labor cost (USD)','Other direct cost (USD)']].sum(axis=1)
d['Margin']=d['Contribution']/d['Net sales (USD)']
ride_choice='Tomorrowland Speedway'; park_choice="Disney's Hollywood Studios"; dining_choice='Pizzafari'
rr=r[r.Ride.eq(ride_choice)].iloc[0]; pp=p[p.Park.eq(park_choice)].iloc[0]; dd=d[d.Restaurant.eq(dining_choice)].iloc[0]
assert rr.Utilization==r.Utilization.min() and rr['Cost per boarding']==r['Cost per boarding'].max() and rr.Rating==r.Rating.min()
assert pp['Skip rate']==p['Skip rate'].max() and dd.Contribution==d.Contribution.min() and dd.Rating==d.Rating.min()
print(f'Validated {len(r)} rides, {len(p)} parks and {len(d)} restaurants; six months each.')

# Shared design: navy typography, blue peers, coral closure candidates, gold investment.
NAVY,BLUE,CORAL,GOLD,TEAL,MUTED,GRID='#14274C','#5276A8','#A23D52','#A77A2B','#267568','#506480','#E3DBCD'
IVORY,PAPER,CHAMPAGNE='#F7F1E5','#FFFCF6','#E7C983'
park_palette={'Magic Kingdom':'#365AA3','EPCOT':'#247F91',"Disney's Hollywood Studios":GOLD,"Disney's Animal Kingdom":'#53785D',"Disney's Typhoon Lagoon":'#647BBA'}
plt.rcParams.update({'figure.facecolor':IVORY,'axes.facecolor':PAPER,'axes.edgecolor':GRID,'axes.labelcolor':NAVY,'xtick.color':MUTED,'ytick.color':MUTED,'text.color':NAVY,'font.size':10,'axes.titlesize':14,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150})
def style(ax,axis='x'):
    ax.set_axisbelow(True); ax.grid(axis=axis,color=GRID,linewidth=.8); ax.tick_params(length=0)
def title(ax,text): ax.set_title(text,loc='left',pad=17,fontfamily='DejaVu Serif',color=NAVY)
def finish(fig):
    from matplotlib.lines import Line2D
    fig.tight_layout(rect=(.018,.06,.982,.96),pad=1.7)
    fig.add_artist(Line2D([.025,.975],[.965,.965],transform=fig.transFigure,color=GOLD,lw=1.4))
    fig.text(.028,.025,'BEYOND THE MAGIC  /  PARKS & EXPERIENCES',fontsize=8,weight='bold',color=NAVY)
    fig.text(.972,.025,'APR–SEP 2024  •  SIMULATED DATA',ha='right',fontsize=8,color=MUTED)
    st.pyplot(fig, clear_figure=False, use_container_width=True); plt.close(fig)
def usd(x): return ('−' if x<0 else '')+f'${abs(x):,.0f}'
short={'Magic Kingdom':'Magic Kingdom','EPCOT':'EPCOT',"Disney's Hollywood Studios":'Hollywood Studios',"Disney's Animal Kingdom":'Animal Kingdom',"Disney's Typhoon Lagoon":'Typhoon Lagoon'}
def chapter(number, eyebrow, heading, detail):
    st.html(f"""<div style="font-family:Arial,sans-serif;border:1px solid #d8bd80;background:#fffaf0;color:#14274c;border-radius:12px;overflow:hidden;margin:12px 0 8px;display:flex;align-items:stretch"><div style="background:#14274c;color:#e7c983;min-width:70px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px"><span style="font-size:28px">✦</span><span style="letter-spacing:3px;font-size:12px">{number}</span></div><div style="padding:18px 22px;flex:1"><div style="font-size:10px;letter-spacing:2px;color:#876326;font-weight:bold">{eyebrow}</div><div style="font:bold 25px Georgia,serif;margin:4px 0 6px">{heading}</div><div style="font-size:13px;color:#506480;line-height:1.5">{detail}</div></div></div>""")


# Executive recommendation passes populated from validated measures.
def ticket(no,action,name,metric,desc,detail,accent):
    return f"""<div style="flex:1 1 210px;background:#fffcf6;border:1px solid #d8bd80;border-radius:12px;overflow:hidden;display:flex;min-width:0"><div style="background:#14274c;color:#e7c983;min-width:35px;padding:12px 5px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;border-right:2px dashed #d8bd80"><span>✦</span><span style="font-size:12px">{no}</span><span>✦</span></div><div style="padding:16px;flex:1"><div style="font-size:10px;letter-spacing:1px;color:#876326;font-weight:bold">{action}</div><div style="font:bold 19px Georgia,serif;color:#14274c;margin:7px 0;min-height:44px">{name}</div><div style="font:bold 29px Georgia,serif;color:{accent}">{metric}</div><div style="font-size:12px;color:#506480;margin:3px 0 9px">{desc}</div><div style="font-size:12px;color:#14274c;line-height:1.5;border-top:1px solid #e3dbcd;padding-top:8px">{detail}</div></div></div>"""
passes=[ticket('01','RETIRE ATTRACTION',ride_choice,f'{rr.Utilization:.1%}','Capacity utilization',f"${rr['Cost per boarding']:.2f} per boarding · {rr.Rating:.2f}/5 rating",CORAL),ticket('02','INVEST IN A NEW RIDE','Hollywood Studios',f"{pp['Skip rate']:.1%}",'Wait-related abandonment',f"{pp['Park admissions']/1e6:.2f}M admissions · highest monthly rate",GOLD),ticket('03','RETIRE RESTAURANT',dining_choice,f'{dd.Margin:.1%}','Direct contribution margin',f'{usd(dd.Contribution)} contribution · {dd.Rating:.2f}/5 rating',CORAL)]
st.html('<div style="font-family:Arial,sans-serif;background:#f7f1e5;padding:16px;border-radius:14px;margin:12px 0"><div style="font:bold 22px Georgia,serif;color:#14274c;margin-bottom:12px">Three decisions. One magical future.</div><div style="display:flex;gap:12px;flex-wrap:wrap">'+''.join(passes)+'</div></div>')

chapter('01','REIMAGINE / ATTRACTIONS','Every Ride Tells a Story','Identify the attraction that underperforms on capacity, cost efficiency and guest experience.')

# 1: Ten lowest-utilization attractions, selected from all 30.
a=r.nsmallest(10,'Utilization').sort_values('Utilization',ascending=False)
fig,ax=plt.subplots(figsize=(10.5,5.2)); bars=ax.barh(a.Ride,a.Utilization,color=[CORAL if x==ride_choice else BLUE for x in a.Ride],height=.62)
ax.bar_label(bars,labels=[f'{x:.1%}' for x in a.Utilization],padding=5)
ax.axvline(r.Utilization.median(),color=MUTED,ls='--',label=f'All-ride median: {r.Utilization.median():.1%}')
ax.set(xlim=(0,1.03),xlabel='Boardings / available rider places'); ax.xaxis.set_major_formatter(PercentFormatter(1)); style(ax); ax.legend(loc='upper right',frameon=False)
title(ax,'01 | Tomorrowland Speedway fills less than half its capacity'); finish(fig)

# 2: All 30 sampled attractions; dashed lines are venue medians.
fig,ax=plt.subplots(figsize=(10.5,5.1)); ax.scatter(r['Cost per boarding'],r.Rating,s=65,color=BLUE,alpha=.75,edgecolors='white')
ax.axvline(r['Cost per boarding'].median(),color=MUTED,ls='--',lw=1); ax.axhline(r.Rating.median(),color=MUTED,ls='--',lw=1)
ax.scatter(rr['Cost per boarding'],rr.Rating,s=190,marker="*",color=CORAL,edgecolors=NAVY,zorder=4)
ax.annotate(f"Tomorrowland Speedway\n${rr['Cost per boarding']:.2f} per boarding · {rr.Rating:.2f}/5",(rr['Cost per boarding'],rr.Rating),xytext=(-12,24),textcoords='offset points',ha='right',color=CORAL,weight='bold',arrowprops={'arrowstyle':'-','color':CORAL})
ax.set(xlabel='Direct operating cost per boarding (USD)',ylabel='Survey-weighted guest rating (1–5)',ylim=(3.25,5),xlim=(.8,6.4)); ax.xaxis.set_major_formatter(FuncFormatter(lambda v,pos:f'${v:.0f}')); style(ax,'both'); title(ax,'02 | Speedway combines the highest cost with the lowest rating'); finish(fig)

st.markdown('**Decision:** Speedway records 712,238 boardings against 1,507,320 available places (795,082 unused). Its $4.26 million direct operating cost produces $5.99 per boarding and its rating is 3.45/5. Closure still displaces existing riders; assess replacement capacity, accessibility and transition costs.')

chapter('02','EXPAND / STRATEGIC CAPACITY','Where Magic Meets Demand','Compare admissions and persistent wait-related abandonment across all five parks.')

# 3 and 4: All five parks, identical order in both panels.
a=p.sort_values('Park admissions'); labels=a.Park.map(short); colors=[park_palette[x] for x in a.Park]
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(14,5),sharey=True)
b1=ax1.barh(labels,a['Park admissions']/1e6,color=colors,height=.6); b2=ax2.barh(labels,a['Skip rate'],color=colors,height=.6)
ax1.bar_label(b1,labels=[f'{x/1e6:.2f}M' for x in a['Park admissions']],padding=5); ax2.bar_label(b2,labels=[f'{x:.1%}' for x in a['Skip rate']],padding=5)
ax1.set(xlim=(0,10),xlabel='Admissions (millions of visits)'); ax2.set(xlim=(0,.32),xlabel='Share of exit survey respondents'); ax2.xaxis.set_major_formatter(PercentFormatter(1)); style(ax1); style(ax2)
title(ax1,'03 | Magic Kingdom leads attendance'); title(ax2,'04 | Hollywood Studios leads abandonment'); finish(fig)

# 5: Monthly survey rates; compare persistent demand with seasonal peaks.
fig,ax=plt.subplots(figsize=(11,5.1))
for park,rows in park_months.sort_values('Month').groupby('Park'):
    chosen=park==park_choice
    ax.plot(rows.Month,rows['Skip rate'],marker='o',markersize=6 if chosen else 4,lw=3 if chosen else 1.5,color=park_palette[park],alpha=1 if chosen else .85)
    last=rows.iloc[-1]
    ax.annotate(short[park],(last.Month,last['Skip rate']),xytext=(9,0),textcoords='offset points',va='center',color=park_palette[park],weight='bold' if chosen else 'normal',fontsize=9)
months=sorted(park_months.Month.unique()); ax.set_xticks(months); ax.set_xticklabels([pd.Timestamp(x).strftime('%b') for x in months]); ax.set_xlim(pd.Timestamp('2024-03-26'),pd.Timestamp('2024-10-15')); ax.set(ylim=(0,.32),ylabel='Exit respondents skipping a ride',xlabel='Reporting month (2024)'); ax.yaxis.set_major_formatter(PercentFormatter(1)); style(ax,'y'); title(ax,'05 | Hollywood Studios faces the highest pressure every month'); finish(fig)

st.markdown('**Decision:** Hollywood Studios receives 5.16 million admissions and records a 26.5% abandonment rate, ahead of Animal Kingdom (21.7%) and Magic Kingdom (15.0%). It leads every month, peaking at 28.1% in July. This is a survey rate, not a count of lost sales. Validate attraction-level demand, capacity and project economics before investment.')

chapter('03','REFRESH / DINING','A Taste of the Experience','Consider direct contribution, margins, guest satisfaction and potential recovery.')

# 6: All 22 restaurants; bubble area scales with diner volume.
fig,ax=plt.subplots(figsize=(10.5,5.4)); sizes=d['Diners served']/d['Diners served'].max()*500
ax.scatter(d.Margin,d.Rating,s=sizes,color=BLUE,alpha=.65,edgecolors='white'); ax.axvline(0,color=MUTED,lw=1.3); ax.axhline(d.Rating.median(),color=MUTED,ls='--',lw=1)
ax.scatter(dd.Margin,dd.Rating,s=dd['Diners served']/d['Diners served'].max()*500,color=CORAL,edgecolors=NAVY,zorder=4)
ax.annotate(f'Pizzafari\n{dd.Margin:.1%} margin · {dd.Rating:.2f}/5',(dd.Margin,dd.Rating),xytext=(13,16),textcoords='offset points',color=CORAL,weight='bold')
for diners in [100000,500000]: ax.scatter([],[],s=diners/d['Diners served'].max()*500,color=BLUE,alpha=.65,label=f'{diners/1000:.0f}k diners')
ax.legend(loc='lower right',frameon=False,title='Bubble area'); ax.set(xlabel='Direct contribution margin',ylabel='Survey-weighted guest rating (1–5)',xlim=(-.12,.26),ylim=(3.35,5)); ax.xaxis.set_major_formatter(PercentFormatter(1)); style(ax,'both'); title(ax,'06 | Pizzafari is the only negative-margin venue and lowest rated'); finish(fig)

# 7: Six-month contribution across the full restaurant sample.
a=d.sort_values('Contribution',ascending=False); fig,ax=plt.subplots(figsize=(11.5,8.2)); bars=ax.barh(a.Restaurant,a.Contribution,color=[CORAL if x==dining_choice else BLUE for x in a.Restaurant],height=.65)
ax.invert_yaxis(); ax.axvline(0,color=NAVY,lw=.8); ax.set_xlim(-460000,1800000); ax.bar_label(bars,labels=[('−' if v<0 else '')+f'${abs(v)/1000:,.0f}k' for v in a.Contribution],padding=4,fontsize=8.5)
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,pos:('−' if v<0 else '')+f'${abs(v)/1e6:.1f}M')); ax.set_xlabel('Six-month direct contribution (USD)'); style(ax); title(ax,'07 | Pizzafari is the only restaurant with a direct loss'); finish(fig)

st.markdown('**Decision:** Pizzafari served 175,614 diners but lost $240,729 after direct costs, with a −8.7% margin and a 3.56/5 rating. Tiffins served only 60,817 diners yet contributed $432,011 and scored 4.77/5.')

chapter('08','THE IMAGINEERING LAB','What if we could change the story?','Adjust diner demand to explore Pizzafari’s financial recovery.')

def predict(restaurant,change_pct,variable_labor_pct=50):
    row=d.loc[d.Restaurant.eq(restaurant)].iloc[0]; multiplier=1+change_pct/100
    variable_labor=row['Labor cost (USD)']*variable_labor_pct/100
    fixed=row['Other direct cost (USD)']+row['Labor cost (USD)']-variable_labor
    variable=row['Food cost (USD)']+variable_labor
    revenue=row['Net sales (USD)']*multiplier; costs=fixed+variable*multiplier
    surplus=row['Net sales (USD)']-variable
    return {'observed':float(row.Contribution),'projected':float(revenue-costs),'diners':row['Diners served']*multiplier,'revenue':revenue,'costs':costs,'break_even':(fixed/surplus-1)*100 if surplus>0 else np.nan,'spend':row['Net sales (USD)']/row['Diners served']}



# Native Streamlit inputs: every change recomputes the prediction in Python.
left, right = st.columns([1, 2])
with left:
    restaurant = st.selectbox('Restaurant', sorted(d.Restaurant.unique().tolist()), index=sorted(d.Restaurant.unique().tolist()).index(dining_choice), key='restaurant')
    change = st.slider('Projected change in diners (%)', -40, 60, 20, 5, key='demand')
    variable_labor = st.slider('Labor costs that vary with diner volume (%)', 0, 100, 50, 5, key='labor')
    result = predict(restaurant, change, variable_labor)
    st.metric('Observed contribution', usd(result['observed']))
    st.metric('Predicted contribution', usd(result['projected']), delta=usd(result['projected']-result['observed']))
    st.caption(f"Projected diners: {result['diners']:,.0f} · Average spending: ${result['spend']:.2f} per diner")
    threshold = result['break_even']
    st.caption(f"Break-even demand change: {threshold:+.1f}%" if np.isfinite(threshold) else 'No finite break-even at these unit economics.')
with right:
    values = [result['observed'], result['projected']]
    scenario_fig = go.Figure(go.Bar(x=['Observed','Predicted'], y=values, text=[usd(v) for v in values], textposition='outside', marker_color=[BLUE,TEAL if values[1]>=0 else CORAL], width=.45, cliponaxis=False, hovertemplate='%{x}: $%{y:,.0f}<extra></extra>'))
    low, high = min(0,*values), max(0,*values)
    pad = max((high-low)*.18, 20000)
    scenario_fig.update_layout(title=dict(text=f'08 | {restaurant}: contribution at {change:+d}% diners',x=.03,font=dict(family='Georgia',size=20,color=NAVY)),font=dict(family='Arial',size=13,color=NAVY),paper_bgcolor=IVORY,plot_bgcolor=PAPER,height=460,margin=dict(l=90,r=35,t=90,b=55),yaxis=dict(title='Direct contribution (USD)',tickprefix='$',tickformat=',.0f',gridcolor=GRID,zerolinecolor=MUTED,range=[low-pad,high+pad]))
    st.plotly_chart(scenario_fig, use_container_width=True, theme=None, config={'displayModeBar':False}, key='scenario_chart')
    st.markdown(f"**Scenario interpretation:** {'The venue remains in direct loss under this scenario.' if result['projected']<0 else 'The venue covers direct costs under this scenario.'} This is a conditional projection, not a forecast of actual demand.")
st.caption('Assumptions: average spending per diner is fixed, food costs and the selected share of labor scale with diners, and remaining labor and other direct costs are fixed. Capacity and demand feasibility are not modeled.')
with st.expander('Source data and calculation definitions'):
    for name, frame in [('Restaurants',restaurants),('Rides',rides),('Park months',park_months)]:
        st.markdown(f'**{name}** · {len(frame)} records')
        st.dataframe(frame.head(), use_container_width=True)
    st.markdown('**Restaurant field guide**'); st.dataframe(restaurant_guide,use_container_width=True)
    st.markdown('**Ride field guide**'); st.dataframe(ride_guide,use_container_width=True)


st.markdown("## Management summary\n**Remove Tomorrowland Speedway (Magic Kingdom).** Its 47.3% utilization, $5.99 cost per boarding and 3.45/5 rating are the weakest of all 30 sampled rides. Consider the loss of 712,238 boardings and the family attraction's strategic role before closure.\n\n**Build the next ride at Disney's Hollywood Studios.** It receives 5.16 million admissions and has the highest share of exit respondents skipping a ride because of the wait (26.5%), leading all five parks in every month. Magic Kingdom receives more visits but has less reported queue pressure. Confirm throughput, project costs and demand.\n\n**Remove Pizzafari (Animal Kingdom), subject to a turnaround review.** Its −$240,729 direct contribution, −8.7% margin and 3.56/5 rating are the weakest combined performance. At +20% diners, modeled contribution remains −$45,189; break-even requires about 24.6% growth under the stated cost assumptions. At +30%, projected contribution is $52,581. The possibility of a turnaround warrants review. Validate capacity and staffing economics before closure.\n\n**Limitations:** Six simulated months cover selected venues, not every attraction or restaurant. Survey results describe respondents, not necessarily all guests. Direct costs exclude park overhead and capital spending; avoidable costs, displaced demand, closure expenses and investment returns require additional analysis.\n\n**Sources:** Disney_Rides.xlsx (Rides, Park months, Field guide); Disney_Restauraunts.xlsx (Restaurants, Field guide).")
