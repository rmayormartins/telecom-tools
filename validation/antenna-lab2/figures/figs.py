# Draws Figures 2 (coupling), 4 (groundplane), 5 (build) and 6 (validation) as PDF, from the data in this folder.
import os,json,csv,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':8,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888','axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'axes.axisbelow':True,'lines.linewidth':1.6,'legend.frameon':False,'pdf.fonttype':42,'axes.titlesize':8.5,'axes.titlelocation':'left'})
B,O,G,K='#2a78d6','#eb6834','#1baf7a','#555'
P=os.path.dirname(os.path.abspath(__file__))+'/';d=json.load(open(P+'data.json'));c=json.load(open(P+'coup.json'))
sv=lambda n:(plt.savefig(P+f'{n}.pdf',bbox_inches='tight'),plt.close())
# coupling
f=plt.figure(figsize=(7.2,2.1));gs=f.add_gridspec(1,4,width_ratios=[1,1,1,1.35],wspace=.42)
z=[np.array(c[k]['Z']) for k in('true','false')]
for i,(q,t) in enumerate(zip(z,('(a) |Z|, on','(b) |Z|, off'))):
    a=f.add_subplot(gs[i]);a.grid(False);m=a.imshow(np.log10(np.maximum(q,1e-1)),cmap='Blues',vmin=-1,vmax=3.5);a.set_title(t)
    a.set_xticks([9,28,47],['R','D','Dir']);a.set_yticks([9,28,47],['R','D','Dir']);a.tick_params(length=0)
    for v in(18.5,37.5):a.axhline(v,color=K,lw=.6);a.axvline(v,color=K,lw=.6)
a=f.add_subplot(gs[2],projection='polar');a.set_title('(c) Azimuth (dB)',pad=12)
for k,col,l in(('true',B,'on'),('false',O,'off')):
    p=np.array(c[k]['pat']);e=20*np.log10(p[:,1]/p[:,1].max());a.plot(np.radians(p[:,0]),np.maximum(e+30,0),color=col,label=l,ls='-' if l=='on' else '--')
a.set_rlim(0,30);a.set_rticks([10,20,30],['-20','-10','0'],fontsize=6);a.set_xticks(np.radians([0,90,180,270]));a.tick_params(labelsize=6.5,pad=-1);a.grid(color='#ddd')
a=f.add_subplot(gs[3]);a.set_title('(d) Peak |I| (mA/V)')
pk=lambda k:[1e3*max(c[k]['I'][s:s+19]) for s in(0,19,38)];x=np.arange(3)
print('peaks',pk('true'),pk('false'))
for j,(k,col,l) in enumerate((('true',B,'on'),('false',O,'off'))):
    v=pk(k);a.bar(x+(j-.5)*.36,v,.32,color=col,label='coupling '+l)
    for xi,q in zip(x,v):a.text(xi+(j-.5)*.36,q+.4,'%.0f'%q,ha='center',fontsize=6.5)
a.set_xticks(x,['Reflector','Driven','Director'],fontsize=7);a.set_ylim(0,31);a.legend(fontsize=6.5,loc='upper left',handlelength=1);a.grid(axis='x',visible=False);sv('coupling')
# validation
r=list(csv.DictReader(open(P+'../validation.csv')));r.sort(key=lambda q:float(q['dGamma']))
f,(a,b)=plt.subplots(1,2,figsize=(6.8,3.7),sharey=True,gridspec_kw=dict(wspace=.06));y=np.arange(len(r))
for ax,k,kf,t in((a,'dZ_pct','dZ_fine_pct','(a) |ΔZ| / |Z| (%)'),(b,'dGamma','dGamma_fine','(b) |ΔΓ|, 50 Ω reference')):
    u=[float(q[k]) for q in r];v=[float(q[kf]) for q in r];ax.hlines(y,u,v,color='#ccc',lw=1);ax.plot(u,y,'o',color=B,ms=4.5,label='default mesh');ax.plot(v,y,'D',mfc='white',mec=O,ms=4,label='3x finer mesh');ax.set_title(t);ax.set_xlim(left=0);ax.grid(axis='y',visible=False)
a.set_yticks(y,[q['antenna'].replace(' wl',' λ').replace('0.1 λ','0.1λ') for q in r],fontsize=6.8);b.legend(loc='lower right',fontsize=7);sv('validation')
# ground plane
swr=lambda R,X:(lambda g:(1+g)/(1-g))(np.abs((R+1j*X-50)/(R+1j*X+50)))
s=d['slope'];t=np.array(s['t']);l=np.array(s['lab']);n=np.array(s['nec'])
f,(a,b,e)=plt.subplots(1,3,figsize=(6.8,2.35),gridspec_kw=dict(wspace=.36,width_ratios=[1,1,1.25]))
a.plot(t,l[:,0],color=B,label='lab');a.plot(t[::2],n[::2,0],'o',mfc='white',mec=O,ms=4,label='NEC-2');a.plot(t[::2],n[::2,0]*n[::2,2],'x',color=O,ms=4,label='NEC-2, corrected');a.axhline(d['pec'][1][0],color=K,ls=':',lw=1);a.text(61,27,'infinite ground\n36.6 Ω',fontsize=6.5,color=K,ha='right',va='center');a.set_title('(a) R (Ω)');a.set_xlabel('radial slope (degrees)');a.legend(fontsize=6.5,loc='upper left');a.set_ylim(0,112)
b.plot(t,swr(l[:,0],l[:,1]),color=B);b.plot(t[::2],swr(n[::2,0],n[::2,1]),'o',mfc='white',mec=O,ms=4);b.set_title('(b) SWR, 50 Ω');b.set_xlabel('radial slope (degrees)');b.set_ylim(1,3.2)
for k,col,m in(('4',B,'4 radials'),('16',G,'16 radials')):
    q=np.array(d['length'][k]);e.plot(q[:,0],q[:,1],color=col,label=m,marker='.' if k=='16' else None);e.plot(q[::3,0] if k=='4' else q[:,0],q[::3,3] if k=='4' else q[:,3],'o',mfc='white',mec=O,ms=3.5)
e.axhline(d['pec'][0][0],color=K,ls=':',lw=1);e.set_title('(c) R (Ω), horizontal radials');e.set_xlabel('radial length (wavelengths)');e.legend(fontsize=6,loc='upper center',ncol=2,columnspacing=.8,handlelength=1.4,frameon=True,framealpha=1,edgecolor='white',borderpad=.2);e.set_ylim(0,165);e.set_yticks([0,40,80,120]);sv('groundplane')
# prediction for the build
q=json.load(open(P+'build.json'));f,a=plt.subplots(figsize=(4.4,2.3))
for k,col,ls in(('0',O,'-'),('37',B,'--'),('45',G,'-.')):
    v=np.array(q[k]);w=swr(v[:,1],v[:,2]);a.plot(v[:,0],w,color=col,ls=ls,label='radials at '+k+'°');i=w.argmin();print(k,'SWR145 %.2f min %.2f @%d'%(w[15],w[i],v[i,0]))
a.axhline(2,color='#bbb',lw=.8);a.set_ylim(1,6);a.set_xlim(130,162);a.set_xlabel('frequency (MHz)');a.legend(fontsize=7,loc='upper right');a.set_xlim(130,160);a.set_title('Predicted SWR, 50 Ω');sv('build')
