import csv
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
h=Path(__file__).parent; out=h.parent/"figures"; INK="#1f1f1e"; MUT="#6b6a66"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":INK,"axes.labelcolor":INK,"xtick.color":INK,"ytick.color":INK})
# Figure 1
f,a=plt.subplots(figsize=(8.6,3.7)); a.set_xlim(0,100); a.set_ylim(0,44); a.axis("off")
def box(x,y,w,t,fc="#f4f3ef"):
    a.add_patch(FancyBboxPatch((x,y),w,11,boxstyle="round,pad=0,rounding_size=1.2",fc=fc,ec=MUT,lw=1)); a.text(x+w/2,y+5.5,t,ha="center",va="center",fontsize=9,linespacing=1.35)
def arr(p,q): a.annotate("",q,p,arrowprops=dict(arrowstyle="-|>",color=MUT,lw=1.3,shrinkA=0,shrinkB=0))
box(1,16,18,"Acceptance\ncriteria and\nscope")
box(28,29,19,"LLM extracts\nW, E, C, G facts",fc="#dfeaf8"); box(54,29,19,"Checker converts\nunits, compares\nscope, finds g*")
box(28,3,45,"LLM reasons directly to an answer",fc="#dfeaf8"); box(81,16,18,"Verdict,\nthreshold g*,\nclause IDs")
arr((19,24),(28,34)); arr((47,34.5),(54,34.5)); arr((73,34),(81,24)); arr((19,19),(28,9)); arr((73,9),(81,19))
a.text(28,41.6,"Structured condition",fontsize=9.5,weight="bold"); a.text(28,15.4,"Direct condition",fontsize=9.5,weight="bold")
f.savefig(out/"figure1_workflow.png",dpi=220,bbox_inches="tight",facecolor="white"); plt.close(f)
# Figure 2
d=list(csv.DictReader(open(h/"daily_intensity.csv"))); t=[r for r in csv.DictReader(open(h/"threshold_exceedance.csv")) if r["verdict_half_hour"]=="conditional"]
f,a=plt.subplots(figsize=(8.6,4.6)); x=range(len(d))
for r in sorted(t,key=lambda r:float(r["threshold"])):
    y=float(r["threshold"]); a.axhline(y,color="#b9b7b0",lw=1,ls=(0,(4,3)),zorder=1); a.text(6.62,y,f'{r["id"]}: {y:.0f}',va="center",fontsize=8.5,color=MUT)
a.vlines(x,[float(r["minimum"]) for r in d],[float(r["maximum"]) for r in d],color="#8d8b84",lw=1.6,zorder=2,label="Half-hour range")
for k,m,c,l in (("dirtiest","^","#eb6834","Highest-intensity 24 half-hours"),("even","o","#257de0","Even use (daily mean)"),("cleanest","v","#1baf7a","Lowest-intensity 24 half-hours")):
    a.scatter(x,[float(r[k]) for r in d],marker=m,s=62,color=c,edgecolor="white",lw=1.2,zorder=3,label=l)
a.set_xticks(list(x),[f"{int(r['day'][-2:])} Oct" for r in d]); a.set_xlim(-.5,6.55); a.set_ylim(0,260); a.set_ylabel("Carbon intensity (g CO$_2$/kWh)")
for s in("top","right"): a.spines[s].set_visible(False)
a.tick_params(length=0); a.legend(loc="upper center",bbox_to_anchor=(.5,-.09),ncol=2,frameon=False,fontsize=9)
f.savefig(out/"figure2_daily_intensity.png",dpi=220,bbox_inches="tight",facecolor="white")
