# Nasam Revenue View — weekly builder (canonical). Run from this directory: python3 build.py
import os
import datetime
HERE=os.path.dirname(os.path.abspath(__file__))
import re, csv
from collections import defaultdict
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import rev5, old_gmv, add6, wafeq_api, po_plat, accounting, mapping

F="Arial"
BLACK=Font(name=F,size=10); BOLD=Font(name=F,size=10,bold=True)
HDR=Font(name=F,size=10,bold=True,color="FFFFFF")
HFILL=PatternFill("solid",fgColor="16323C"); GREY=PatternFill("solid",fgColor="F2EFE8")
SALES_F=PatternFill("solid",fgColor="E9F1F9"); BILLED_F=PatternFill("solid",fgColor="E7F2EA"); TOINV_F=PatternFill("solid",fgColor="FBF3DC")
SALLA_SHARE=0.15
SAR='#,##0.00;(#,##0.00);-'; SAR0='#,##0;(#,##0);-'
CUT='2025-11'
M=[f"20{y}-{m:02d}" for y,m in [(25,11),(25,12)]+[(26,i) for i in range(1,12)]]
MNAMES={1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
def mlbl(m): return f"{MNAMES[int(m[5:7])]} {m[:4]}"
ML=[mlbl(m) for m in M]
SONBOL="Sonbol"
SONBOL_OLD="سنبل - المتجر الإلكتروني - Sonbol"

SRC_WAFEQ="Wafeq invoice export"
SRC_PLAT="Nasam platform — revenue view"
SRC_ORD="Nasam platform — orders view"
SRC_PO="Nasam platform — closed POs"
SRC_CARD="Rate card (Tarik)"
SRC_SALLA="Salla Partners export"

CL=[
 ("Alfaris Group",["شركة مجموعة الفارس الصناعية"],"Active","",["SONDOS","Marah","Sense","Arabesque"]),
 ("Inivita",["مؤسسة صحة ونكهة للتجارة"],"Active","",["Invita"]),
 ("Nokush",["مؤسسة نقوش القهوة للتجارة"],"Active","",["Nokush"]),
 ("Wadi Halfa",["شركة وادي حلفا للتجارة"],"Active","",["Wadi Halfa"]),
 ("Dar Sonbol",["شركة دار سنبل للتجاره"],"Active","",[SONBOL]),
 ("Two United",["شركة تو المتحدة للتجارة - Two"],"Churned","2026-05",["Bonita","brio","circles","Feel","labelle","Reefi"]),
 ("Rimath",["شركة البخور الذكي - IOUD","شركة البخور الذكي - Thannah","شركة البخور الذكي - Oso spray"],"Churned","2026-06",["iOUD","Thannah","O'SO"]),
 ("Ancy & Shaya",["شركة التكامل الثلاثي للتجارة"],"Churned","2026-05",["Ancy","Shaya"]),
 ("Gamesir",["شركة قمة التطورات المستقبلية التجارية"],"Churned","2026-02",[]),
 ("Safwat Aljouf",["صفوة الجوف الزراعية التجارية"],"Churned","2026-02",["Safwat Aljawf"]),
 ("Reetal",["مؤسسة محمد صالح محمد العشري للتجارة"],"Churned","2026-06",["Reetal"]),
 ("House Mart",["شركة الريادية الابتكارية للتجارة"],"Churned","2026-04",[]),
 ("Al Safa",["مستودع الصفا للأدوية المحدودة"],"Active","",["Al-safa Care"]),
 ("Najd",["شركة نجد العذية للعطورات"],"Active","",[]),
 # Flagged isNasamManaged by the platform and trading in November, but mid-onboarding: no contract,
 # no Wafeq contact and no rate. Carried as clients so their GMV is visible with nothing earned on
 # it, rather than hidden in a memo. The client key is the brand name — there is no company name to
 # use until a contract exists.
 ("Lana Pets",["شركة لانا للتجارة"],"Active","",["Lana Pets"]),
 ("Alwaal",["شركة الوعل البري لتقديم المشروبات"],"Active","",["الوعل Alwaal"]),
 ("Coffee Address",[],"Active","",["عنوان القهوة"]),
 ("Mahasen",[],"Active","",["محاسن"]),
 ("The Beauty Secrets",[],"Active","",["The Beauty Secrets"]),
 ("Natural Touch",[],"Active","",["ناتشورال تاتش"]),
 ("Bimkook",[],"Active","",["Bimkook"]),
]
# Mid-onboarding, from the Drive onboarding master tracker read 6 Dec 2026: stage, days in
# onboarding and percent complete. These clients have GMV and no terms.
ONBOARDING={"Coffee Address":("5. Prices and go-live",12,70),
            "Mahasen":("5. Prices and go-live",12,70),"The Beauty Secrets":("6. Operations",12,67),
            "Natural Touch":("6. Operations",5,67),"Bimkook":("2. Kickoff prep",47,35)}
# Two clients signed in October, the first since the churn began in February:
#   Al Safa  — INV-000193 (5,499 setup, 13 Oct) and INV00194 (2,990 Salla subscription, 22 Oct).
#              Its store Al-safa Care was connected on 20 Oct; only GMV from that date is Nasam's.
#   Najd     — INV-000194 (3,500 setup, 25 Oct). No platform brand connected yet.
# Neither has commercial terms recorded in mapping.py, so neither can be commission-checked.
NEW_CLIENT={"Al Safa":"2026-10","Najd":"2026-10","Lana Pets":"2026-11","Alwaal":"2026-11"}
# Contacts whose invoices are NOT client revenue. The third is new and is a judgement call, not a
# pass-through: INV-000195 (1,422.27, "اشتراك سلة", PAID, 1 Nov 2026) is raised on Salla itself, and
# a new Wafeq project named "Salla" appeared in the same week. The likely reading is that Nasam's
# Salla Partners revenue now arrives as a Wafeq invoice instead of only as the quarterly PDF export
# behind SAAS_SUBS. If that is right, booking it as client revenue would DOUBLE COUNT against the
# SaaS net already in TOTAL (2,081.22 in the window), so it is excluded here and raised as Q26
# instead of being quietly counted. The 1,422.27 is real cash either way — it is the attribution
# that is unresolved, and the answer decides whether SAAS_SUBS and its 119-day-old export retire.
EXCL_CONTACT={"Cloud Shelf":"x","مؤسسة قيادة آمنة للتجارة":"x",
              "شركة منصة سلة للاتصالات وتقنية المعلومات (شخص واحد)":"x"}
C2K={}
for k,cons,*_ in CL:
    for c in cons: C2K[c]=k
CONTACT_BRAND={"شركة البخور الذكي - IOUD":"iOUD","شركة البخور الذكي - Thannah":"Thannah","شركة البخور الذكي - Oso spray":"O'SO"}
B2C={}; K2B={k:brs for k,_,_,_,brs in CL}; CHURN={k:chn for k,_,_,chn,_ in CL}
for k,_,_,_,brs in CL:
    for b in brs: B2C[b]=k
B2C[SONBOL_OLD]="Dar Sonbol"
DISP={SONBOL:"Sonbol (سنبل)",SONBOL_OLD:"Sonbol (سنبل)"}
def disp(b): return DISP.get(b,b)
def clabel(k,chn):
    if chn: return f"{k}  (churned {chn})"
    if k in ONBOARDING:
        st,days,pct=ONBOARDING[k]
        return f"{k}  (onboarding — {st}, day {days}, {pct}%)"
    if k in NEW_CLIENT: return f"{k}  (new — first invoice {mlbl(NEW_CLIENT[k])})"
    return k
def ckey(contact):
    if contact in C2K: return C2K[contact]
    s=str(contact or '')
    for c,k in C2K.items():
        if s[:15] and (c.startswith(s[:15]) or s[:12] in c): return k
    return None
SAAS={("SONDOS","Salla"),("Marah","Salla"),("Sense","Salla"),("Arabesque","Salla"),
      (SONBOL,"Salla"),("Ancy","Noon"),("Shaya","Noon")}
def model(b,ch):
    return "SaaS" if (b,ch) in SAAS else "FAM"
def commissioned(b,ch):
    """Does this brand-channel carry commission? What the platform actually bills wins (mapping.py,
    read off its own invoices); anything it has not billed falls back to the rate card. Commission
    off is a billing switch only — the orders still sync and the GMV still counts in sales."""
    f=mapping.commission_on(B2C.get(b),ch)
    return ((b,ch) not in SAAS) if f is None else f
def plat_note(b,ch):
    ck=B2C.get(b)
    if mapping.is_pending(ck,ch): return " · platform mapping: not billed yet — rate still to be set"
    f=mapping.commission_on(ck,ch)
    if f is None: return ""
    if not f: return " · platform mapping: بلا عمولة — commission off, orders still sync"
    r=mapping.rate(ck,ch)
    return f" · platform mapping: العمولة سارية at {r:g}%" if r else " · platform mapping: العمولة سارية"

# SaaS app subscriptions — Salla Partners export 18 Aug 2026 (منصة نسم)
SAAS_SUBS=[ # store, client, merchant#, plan, start, end, list, net ex-VAT, paid inc-VAT, coupon, status
 # --- paid (count as revenue) ---
 ("محمصة نقوش (Nokush)","Nokush","317767866","Annual","2026-05-14","2027-05-14",3999.00,999.75,1149.71,"SPNS75 (−75%)","Paid — active"),
 ("SONDOS","Alfaris Group","1052755076","Monthly","2026-07-02","2026-08-02",449.00,449.00,516.35,"—","Paid — ended, replaced by annual"),
 ("SONDOS","Alfaris Group","1052755076","Annual","2026-08-09","2027-08-09",3999.00,999.75,1149.71,"SPNS75 (−75%)","Paid — active"),
 # --- cancelled, no revenue: subscribed at full price because the SPNS75 coupon was not
 # applied; Salla cancelled it and Dar Sonbol will re-subscribe with the discount (~999.75 ex-VAT) ---
 ("Sonbol (سنبل)","Dar Sonbol","1773002475","Annual","2026-08-20","2027-08-20",3999.00,0.0,4598.85,"none — coupon missed","Cancelled via Salla — re-subscribing with SPNS75"),
 # --- trials running now ---
 ("Hattrick - هاتريك","— new lead","789609037","Monthly","2026-08-30","2026-09-06",None,0.0,0.0,"—","Trial — live to 6 Sep"),
 ("Erbi3a'a3228","— new lead","1695233027","Monthly","2026-08-28","2026-09-04",None,0.0,0.0,"—","Trial — live to 4 Sep"),
 ("المها | ALMAHA","— new lead","559840089","Annual","2026-08-26","2026-09-02",None,0.0,0.0,"—","Trial — live to 2 Sep"),
 ("HANAY ABAYA","— new lead","1852978713","Monthly","2026-08-24","2026-08-31",None,0.0,0.0,"—","Trial — live to 31 Aug"),
 # --- trials that converted ---
 ("Sonbol (سنبل)","Dar Sonbol","1773002475","Annual","2026-08-13","2026-08-20",None,0.0,0.0,"—","Trial — converted 20 Aug"),
 ("SONDOS","Alfaris Group","1052755076","Annual","2026-06-25","2026-07-02",None,0.0,0.0,"—","Trial — converted 2 Jul"),
 ("محمصة نقوش (Nokush)","Nokush","317767866","Annual","2026-05-14","2026-05-21",None,0.0,0.0,"—","Trial — converted 14 May"),
 # --- trials that lapsed without converting ---
 ("جوهرة الروح","— lapsed","524997780","Monthly","2026-08-22","2026-08-29",None,0.0,0.0,"—","Trial — lapsed"),
 ("جزيرة رجوة","— lapsed","1398934210","Monthly","2026-08-19","2026-08-26",None,0.0,0.0,"—","Trial — lapsed"),
 ("Pearly touch","— lapsed","1458981891","Monthly","2026-08-15","2026-08-22",None,0.0,0.0,"—","Trial — lapsed"),
 ("شركة جرافيتي ريزن","— lapsed","825450288","Monthly","2026-08-12","2026-08-19",None,0.0,0.0,"—","Trial — lapsed"),
 ("لوتانا بوتيك Lotana","— lapsed","277377837","Monthly","2026-07-29","2026-08-05",None,0.0,0.0,"—","Trial — lapsed"),
 ("سنديان Seindyan","— lapsed","1870570337","Annual","2026-07-09","2026-07-16",None,0.0,0.0,"—","Trial — lapsed"),
 ("فيلور للأناقة","— lapsed","1289067859","Annual","2026-06-22","2026-06-29",None,0.0,0.0,"—","Trial — lapsed"),
 ("ANARCHI","— lapsed","1771117031","Annual","2026-06-22","2026-06-29",None,0.0,0.0,"—","Trial — lapsed"),
 ("كودك ستور","— lapsed","7315862","Annual","2026-06-11","2026-06-18",None,0.0,0.0,"—","Trial — lapsed"),
 ("مذهلة","— lapsed","816144827","Annual","2026-06-02","2026-06-09",None,0.0,0.0,"—","Trial — lapsed"),
 ("العيسائي - موندو توندو","— lapsed","1439457817","Annual","2026-06-01","2026-06-08",None,0.0,0.0,"—","Trial — lapsed"),
 ("المبخرة الحجازية | Hejaz Oud","— lapsed","498974673","Annual","2026-06-01","2026-06-08",None,0.0,0.0,"—","Trial — lapsed"),
 ("شروق تأنّ","— lapsed","1553526899","Annual","2026-05-28","2026-06-04",None,0.0,0.0,"—","Trial — lapsed"),
 ("أضواء ADWAA","— lapsed","91801065","Annual","2026-05-16","2026-05-23",None,0.0,0.0,"—","Trial — lapsed"),
 ("إتحاد اللياقة","— lapsed","1146172804","Annual","2026-05-14","2026-05-21",None,0.0,0.0,"—","Trial — lapsed"),
]
saas_rev=defaultdict(float)
for s in SAAS_SUBS:
    if s[7]>0: saas_rev[s[4][:7]]+=s[7]
saas_total=sum(saas_rev.values())

# ---------- parse Wafeq ----------
AR_M={'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'ابريل':4,'مايو':5,'يونيو':6,'يوليو':7,'أغسطس':8,'اغسطس':8,'سبتمبر':9,'أكتوبر':10,'اكتوبر':10,'نوفمبر':11,'ديسمبر':12}
EN_M={'january':1,'february':2,'march':3,'april':4,'may':5,'june':6,'july':7,'august':8,'september':9,'october':10,'november':11,'december':12}
def parse_ref(ref,fallback):
    s=str(ref or '')
    m=re.search(r'(20\d\d)',s)
    if m:
        y=m.group(1)
        for name,mm in EN_M.items():
            if name in s.lower(): return f"{y}-{mm:02d}"
        for name,mm in AR_M.items():
            if name in s: return f"{y}-{mm:02d}"
    return fallback
def fnum(x):
    try: return float(x)
    except: return 0.0
CH_AR=[('أمازون للتجزئة','Amazon Retail'),('أمازون','Amazon'),('ترنديول','Trendyol'),('سلة','Salla'),('نمشي','Namshi'),('نون','Noon'),('منصات التجارة السريعة','Quick-commerce')]  # Namshi item created in Wafeq 10 Sep 2026, no invoice yet
def stream(item,desc,client):
    it=str(item or ''); de=str(desc or '')
    if 'كلاود شيلف' in de or 'كلاود شيلف' in it: return ('PassThrough',None)
    if 'PO#' in de or 'PO #' in de: return ('Commission','Ninja Retail' if 'Ninja' in de or 'نينجا' in de else 'Amazon Retail')
    if 'رسوم شهرية' in it: return ('Monthly fee',None)
    if it.startswith('عمولة مبيعات'):
        for a,e in CH_AR:
            if a in it: return ('Commission',e)
        return ('Commission','Other')
    if it.startswith('فتح حساب'): return ('Setup',None)
    if any(x in de for x in ['إدراج المنتجات','تحسين وصف','تصميم','تعديل بيانات']): return ('Setup',None)
    if 'عمولة' in de: return ('Commission','Other')
    if any(x in de for x in ['تسويق','تصوير']): return ('PassThrough',None)   # marketing rebilled to the client at cost — not Nasam revenue
    if 'فتح' in de or 'تسجيل' in de: return ('Setup',None)
    if client=='House Mart': return ('Setup',None)
    return ('Other',None)

def wafeq_lines():
    if wafeq_api.available():
        for L in wafeq_api.load(): yield L
        return
    ws0=load_workbook(os.path.join(HERE,'sources','wafeq_invoices_2026-08-17.xlsx'), data_only=True)['Sheet1']
    seen=set()
    for r in ws0.iter_rows(min_row=2, values_only=True):
        num=r[1]; first=num not in seen; seen.add(num)
        yield dict(num=num,date=str(r[2])[:10],contact=r[5],amount=fnum(r[8]),balance=fnum(r[10]),
                   status=str(r[0]),disc=fnum(r[26]),ref=r[32],item=str(r[12] or ''),desc=str(r[15] or ''),lam=fnum(r[23]),first=first)
SRC_MODE='Wafeq API' if wafeq_api.available() else 'manual xlsx export'
print('billing source:',SRC_MODE)
invmeta={}
fee=defaultdict(float); setup=defaultdict(float); other=defaultdict(float); disc=defaultdict(float); pth=defaultdict(float)
comm=defaultdict(float); comm_brand=defaultdict(float); rate_obs=defaultdict(set)
drafted=defaultdict(float)
for L in wafeq_lines():
    num=L['num']; contact=L['contact']; item=L['item']; desc=L['desc']; lam=L['lam']
    month=parse_ref(L['ref'], L['date'][:7])
    if contact in EXCL_CONTACT:
        era='Excluded'; ck='(excluded)'
    else:
        ck=ckey(contact) or f"UNRESOLVED:{contact}"
        era='Current' if month>=CUT else 'Old'
    if L['status']=='DRAFT':   # drafted, not issued: not billed, not receivable — memo only
        if num not in invmeta: invmeta[num]={'amount':L['amount'],'client':ck,'era':'Draft','month':month,'disc':L['disc']}
        if era=='Current' and L['first']: drafted[(ck,month)]+=L['amount']
        continue
    if num not in invmeta:
        invmeta[num]={'amount':L['amount'],'client':ck,'era':era,'month':month,'disc':L['disc']}
    if era!='Current': continue
    st,ch=stream(item,desc,ck)
    if st=='PassThrough': pth[(ck,month)]+=lam
    elif st=='Monthly fee': fee[(ck,month)]+=lam
    elif st=='Setup': setup[(ck,month)]+=lam
    elif st=='Other': other[(ck,month)]+=lam
    elif st=='Commission':
        comm[(ck,ch,month)]+=lam
        b=CONTACT_BRAND.get(contact)
        if b: comm_brand[(ck,b,ch,month)]+=lam
        mm=re.search(r'\((\d+(?:[.,]\d+)?)٪\)', str(desc or ''))
        if mm: rate_obs[(ck,ch)].add(mm.group(1).replace(',','.'))
for num,v in invmeta.items():
    if v['disc']>0.01 and v['era']=='Current':
        disc[(v['client'],v['month'])]-=v['disc']
unres=sorted({v['client'] for v in invmeta.values() if str(v['client']).startswith('UNRESOLVED')})
assert not unres, f"unresolved contacts: {unres}"
_x=os.path.join(HERE,'sources','wafeq_invoices_2026-08-17.xlsx')
if wafeq_api.available() and os.path.exists(_x):
    _w=load_workbook(_x, data_only=True)['Sheet1']; _seen=set(); _xt={}
    for _r in _w.iter_rows(min_row=2, values_only=True):
        if _r[1] in _seen: continue
        _seen.add(_r[1]); _xt[_r[1]]=fnum(_r[8])
    _d=[n for n in _xt if abs(_xt[n]-(invmeta.get(n,{}).get('amount',0)))>0.02]
    print(f"API-vs-export reconciliation: {len(_xt)} shared invoices, {len(_d)} mismatches"+(f" -> {_d[:5]}" if _d else ""))
allk=[k for k,*_ in CL]
billed_wafeq=defaultdict(float)
for num,v in invmeta.items():
    if v['era']=='Current': billed_wafeq[(v['client'],v['month'])]+=v['amount']
strip_total=sum(pth.values())
billed=defaultdict(float)
for kk,vv in billed_wafeq.items(): billed[kk]=vv
for (ck,m),v in pth.items(): billed[(ck,m)]-=v

# ---------- retail: closed POs from the platform (values live since 20 Aug), netted vs Wafeq ----------
acc=defaultdict(lambda: defaultdict(float)); acc_val=defaultdict(lambda: defaultdict(float)); acc_rate={}
plat=defaultdict(float)
for b,ch,ym,rec in po_plat.PO_CLOSED:
    if ym not in M: continue   # POs closed after the window belong to the next monthly close
    k=B2C[b]; rate=po_plat.RETAIL_RATE[b]
    acc_val[(k,b,ch)][ym]+=rec
    plat[(k,b,ch,ym)]+=rec*rate
    acc_rate[(k,b,ch)]=rate*100
plat_total=sum(plat.values())
billed_retail=defaultdict(float)
for (k2,ch2,m2),v in comm.items():
    if ch2 in ('Amazon Retail','Ninja Retail'): billed_retail[(k2,ch2)]+=v
over=0.0
for (k2,ch2),bill in billed_retail.items():
    keys=sorted([kk for kk in plat if kk[0]==k2 and kk[2]==ch2], key=lambda x:x[3])
    rem=bill
    for kk in keys:
        take=min(plat[kk],rem); plat[kk]-=take; rem-=take
        if rem<=0.005: break
    if rem>0.005: over+=rem
for (k2,b,ch2,m2),v in plat.items():
    if v>0.005: acc[(k2,b,ch2)][m2]+=v
acc_total=sum(v for d in acc.values() for v in d.values())
acc_val_total=sum(v for d in acc_val.values() for v in d.values())
billed_retail_total=sum(billed_retail.values())
print(f"retail: platform commission {plat_total:,.2f} | billed in Wafeq {billed_retail_total:,.2f} | net to invoice {acc_total:,.2f}"+(f" | over-billed vs platform {over:,.2f}" if over>0.005 else ""))

# ---------- GMV ----------
gmv=defaultdict(float); gmv_src={}
def covered(b,ym):
    k=B2C.get(b)
    if not k or ym<CUT: return False
    chn=CHURN.get(k)
    if chn and ym>chn: return False
    return True
for b,c,ym,g,o in rev5.REV_ACT:
    # Sonbol's SALLA rows only are skipped — Salla comes from add6.SONBOL_FROM_INTEGRATION, counted
    # from the 13 Aug integration. Its other channels used to be skipped with it, which meant the
    # Namshi and Trendyol commission the platform bills had its GMV shown on no sheet.
    if b==SONBOL and c=="Salla": continue
    if covered(b,ym): gmv[(b,c,ym)]+=g; gmv_src[(b,c)]=SRC_PLAT
for b,c,ym,o,g in old_gmv.OLD_M:
    if covered(b,ym): gmv[(b,c,ym)]+=g; gmv_src[(b,c)]=SRC_PLAT
for b,c,ym,g,o in add6.TWO_M:
    if covered(b,ym): gmv[(b,c,ym)]+=g; gmv_src[(b,c)]=SRC_ORD
for _m,(_g,_o) in add6.SONBOL_FROM_INTEGRATION.items(): gmv[(SONBOL,"Salla",_m)]=_g
for _m,(_g,_o) in rev5.AL_SAFA_FROM_INTEGRATION.items(): gmv[("Al-safa Care","Salla",_m)]=_g
gmv_src[("Al-safa Care","Salla")]=SRC_PLAT+" (from 20 Oct 2026)"
gmv_src[(SONBOL,"Salla")]=SRC_PLAT+" (from 13 Aug 2026)"
for b,c,ym,g,o in getattr(rev5,'NEW_MANAGED_ROWS',[]):
    if covered(b,ym):
        gmv[(b,c,ym)]+=g
        gmv_src[(b,c)]=SRC_PLAT+f" (from {rev5.NEW_MANAGED_FROM.get(b,'integration')})"

CH_PLAT={'Amazon':['Amazon'],'Trendyol':['Trendyol'],'Salla':['Salla'],'Noon':['Noon'],'Namshi':['Namshi'],
         'Quick-commerce':['Jahez','Hungerstation','NoonFood'],'Amazon Retail':[],'Other':[]}
P2W={'Amazon':'Amazon','Trendyol':'Trendyol','Salla':'Salla','Noon':'Noon','Namshi':'Namshi','Jahez':'Quick-commerce','Hungerstation':'Quick-commerce','NoonFood':'Quick-commerce'}

alloc=defaultdict(lambda: defaultdict(float)); alloc_note=set()
for (ck,ch,month),amt in comm.items():
    exact=[(b,v) for (c2,b,c3,m2),v in comm_brand.items() if c2==ck and c3==ch and m2==month]
    if exact:
        for b,v in exact: alloc[(ck,b,ch)][month]+=v
        continue
    brs=K2B.get(ck,[]); plat=CH_PLAT.get(ch,[])
    if brs and (len(brs)==1 or not plat):
        alloc[(ck,brs[0] if len(brs)==1 else '— all brands',ch)][month]+=amt
        continue
    if brs and plat:
        shares={b:sum(gmv.get((b,pc,month),0.0) for pc in plat) for b in brs}
        tot=sum(shares.values())
        if tot>0:
            live=[b for b,s in shares.items() if s>0]
            for b in live: alloc[(ck,b,ch)][month]+=amt*shares[b]/tot
            if len(live)>1: alloc_note.add((ck,ch))
            continue
    alloc[(ck,'— (no platform brand)',ch)][month]+=amt
for (ck,ch,month),amt in comm.items():
    got=sum(mm.get(month,0.0) for (c2,b,c3),mm in alloc.items() if c2==ck and c3==ch)
    assert abs(got-amt)<0.02, f"alloc mismatch {ck}/{ch}/{month}"
print("brand allocation preserves billed commission: OK")

def rate_str(ck,ch):
    v=sorted(rate_obs.get((ck,ch),set()))
    return " / ".join(f"{x}%" for x in v) if v else ""

wb=Workbook()
# Pin the workbook's own created/modified stamps. openpyxl writes the wall clock into
# docProps/core.xml, which made the committed .xlsx differ on every rebuild even when every cell
# was identical — so `git diff` could not answer "did anything actually change this week?".
# Pinning them to the run's read date makes the file a pure function of its inputs.
_STAMP=datetime.datetime.strptime(mapping.AS_OF,'%Y-%m-%d')
wb.properties.created=_STAMP; wb.properties.modified=_STAMP
def hdr(ws,hs,r=1,widths=None):
    for i,h in enumerate(hs,1):
        c=ws.cell(row=r,column=i,value=h); c.font=HDR; c.fill=HFILL
        c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
    if widths:
        for i,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(i)].width=w
    ws.freeze_panes=ws.cell(row=r+1,column=1)
    ws.sheet_properties.outlinePr.summaryBelow=False
def put(ws,r,c,v,font=BLACK,fmt=None,fill=None):
    cell=ws.cell(row=r,column=c,value=v); cell.font=font
    if fmt: cell.number_format=fmt
    if fill: cell.fill=fill
    return cell
def olvl(ws,r,lvl):
    if lvl>0: ws.row_dimensions[r].outline_level=lvl

# ---------- 0 ReadMe ----------
w=wb.active; w.title="0 ReadMe"
w.column_dimensions['B'].width=26; w.column_dimensions['C'].width=112
rows=[("Nasam Revenue View — weekly run · 22 Nov 2026",""),
("This run","A quiet week on billing — no invoice issued or amended, so the window holds at 245,606.33 — and two collections that both close reconciliation items the receivables table has carried since September: Reetal paid its whole remaining 684.49, and Nokush's July invoice part-paid by exactly the 185.55 the accountant had booked but Wafeq had not applied. With Alfaris's 739.48 cleared last week, three of the four known ledger-versus-Wafeq differences are now settled in Wafeq too. One thing to flag in the unmapped block: RIWAQ has been DEACTIVATED on the platform while still selling — last order 15 November, 2,463 confirmed orders — and a deactivated brand's revenue rollup stops being maintained, so its September had already fallen from 98,692 to 30,711 and its October had vanished. Its two rows are frozen at the last complete reading rather than left to decay, the same treatment the churned brands get. Two more stores joined that block: بريم بوكس PREMBOX, 12,261 since connecting on 26 Oct, and العيسائي's October nearly doubled to 105,784. The expense side is unchanged for an eighth week."),
("Sources","Wafeq API snapshot 22 Nov (176 invoices, unchanged; two collections) · platform commission mapping read 15 Nov from the October invoices as issued (5 clients) · platform sales and purchase orders pulled 22 Nov · Wafeq accounting exports 8 Sep: purchase bills, journal entries, customer-balances statement · churned-brand snapshots 15 Aug (frozen) · Salla Partners export 30 Aug (84 days old — the four trials live then have all since expired) · rate card 17 Aug. The closed-PO export is retired: purchase orders now carry their values in the platform read layer."),
("Monthly close — expense side two months behind","Sales are closed through October. Cost is not: the four Wafeq exports have not been shared since the 8 Sep drop, so sheet 4 stops at August and NEITHER September nor October can be judged against its own cost. Its months deliberately differ from sheet 1 rather than pairing two closed months' revenue with a cost of almost nothing. Send the four exports — sales invoices, purchase bills, journal entries, customer-balances statement — and both months close in the next run. August remains the newest month with both sides: revenue 13,722 against operating cost 22,091, 62% covered."),("Reporting rules","Window Nov 2025+ (current model) · GMV post-Nasam only (Sonbol from 13 Aug 2026) · post-churn months excluded · a channel is commissioned only if the platform says so (بلا عمولة = 0%, orders still sync and still show in sales); brands not yet read off the platform fall back to the rate card and SaaS brand-channels stay 0% · SaaS subscriptions net of Salla 15% · retail commission on the RECEIVED value of closed POs · pass-throughs excluded: Cloud Shelf recharges (3,355.01 in window) and marketing rebilled to a client at cost (INV-000137, 16,534.40, Oct 2025 — outside the window) · only the management fee on such work is revenue, and there was none on that invoice · all figures SAR ex-VAT."),
("Weekly update","Automatic: Wafeq API, platform sales, platform purchase orders with values, the commission mapping off the newest platform invoices, rebuild + verification + mapping check. Manual: only the Salla Partners subscriptions export — share it whenever it changes."),]
for i,(a,b) in enumerate(rows, start=2):
    w.cell(row=i,column=2,value=a).font=BOLD if i==2 else BLACK
    c=w.cell(row=i,column=3,value=b); c.font=BLACK; c.alignment=Alignment(wrap_text=True,vertical="top")
    w.row_dimensions[i].height=None if i==2 else 52

def month_row(ws,r,label,getter,src,font=BLACK,fill=None,fmt=SAR0,lvl=0,months=None):
    put(ws,r,2,label,font,fill=fill); tot=0.0
    for j,m in enumerate(months or M):
        v=getter(m); tot+=v
        put(ws,r,3+j,round(v,2) if abs(v)>0.005 else None,font,fmt,fill)
    put(ws,r,3+len(months or M),round(tot,2),font,fmt,fill)
    put(ws,r,4+len(months or M),src,BLACK)
    olvl(ws,r,lvl)
    return tot

# sales tree data: client -> brand -> channel -> {month: value}; retail received merged in
tree=defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(float))))
tree_src={}
for (b,c,m),v in gmv.items():
    k=B2C[b]; tree[k][b][c][m]+=v; tree_src[(k,b,c)]=gmv_src.get((b,c),SRC_PLAT)
for (k,b,ch),mm in acc_val.items():
    for m,v in mm.items(): tree[k][b][ch][m]+=v
    tree_src[(k,b,ch)]=SRC_PO+" — received value"

# ---------- 1 Revenue Summary ----------
w1=wb.create_sheet("1 Revenue Summary")
hdr(w1,["","Item"]+ML+["Total","Source"],widths=[3,34]+[10]*len(M)+[12,46])
r=2
put(w1,r,2,"SALES",BOLD); r+=1
def gmv_by(pred):
    return lambda m: sum(v for (b,c,m2),v in gmv.items() if m2==m and pred(b,c))
man_tot=month_row(w1,r,"Managed (FAM) marketplace GMV",gmv_by(lambda b,c: model(b,c)=="FAM"),SRC_PLAT); r+=1
_pend=[(b,c) for (b,c,_m) in gmv if mapping.is_pending(B2C.get(b),c)]
if _pend:   # managed, but the platform has not commissioned it and the rate is undecided
    _lbl=", ".join(sorted({f"{disp(b)} · {c}" for b,c in _pend}))
    month_row(w1,r,f"    of which NOT yet commissioned — {_lbl}",
              gmv_by(lambda b,c: mapping.is_pending(B2C.get(b),c)),
              SRC_PLAT+" — no commission line on any platform invoice; rate undecided (see mapping check)",lvl=1); r+=1
ret_tot=month_row(w1,r,"Managed retail — received value",lambda m: sum(d.get(m,0.0) for d in acc_val.values()),SRC_PO+" — received value"); r+=1
saas_tot=month_row(w1,r,"SaaS (unmanaged) GMV",gmv_by(lambda b,c: model(b,c)=="SaaS"),SRC_PLAT); r+=1
all_tot=month_row(w1,r,"Total sales",lambda m: sum(v for (b,c,m2),v in gmv.items() if m2==m)+sum(d.get(m,0.0) for d in acc_val.values()),"Sum of the three rows above",BOLD,GREY); r+=1
sales_hdr=r
put(w1,r,2,"SALES BY CLIENT / BRAND / CHANNEL",BOLD); r+=1
for k,cons,st_,chn,brs in CL:
    kb=tree.get(k)
    if not kb: continue
    brands=sorted(kb.keys())
    single_brand=len(brands)==1
    single_all=single_brand and len(kb[brands[0]])==1
    lbl=clabel(k,chn)
    if single_all:
        b=brands[0]; c=list(kb[b].keys())[0]
        month_row(w1,r,f"{lbl} — {disp(b)} · {c}",lambda m,bb=b,cc=c,kk=k: tree[kk][bb][cc].get(m,0.0),tree_src[(k,b,c)]); r+=1
        continue
    month_row(w1,r,lbl,lambda m,kk=k: sum(v for bb in tree[kk] for cc in tree[kk][bb] for m2,v in tree[kk][bb][cc].items() if m2==m),"Sum of rows below",BOLD); r+=1
    for b in brands:
        chans=sorted(kb[b].keys())
        if not single_brand:
            if len(chans)==1:
                c=chans[0]
                month_row(w1,r,f"{disp(b)} · {c}",lambda m,bb=b,cc=c,kk=k: tree[kk][bb][cc].get(m,0.0),tree_src[(k,b,c)],lvl=1); r+=1
                continue
            month_row(w1,r,disp(b),lambda m,bb=b,kk=k: sum(v for cc in tree[kk][bb] for m2,v in tree[kk][bb][cc].items() if m2==m),"Sum of rows below",BLACK,lvl=1); r+=1
        for c in chans:
            if not single_brand and len(chans)==1: continue
            month_row(w1,r,f"{disp(b)+' · ' if single_brand else '    '}{c}" if single_brand else f"    {c}",lambda m,bb=b,cc=c,kk=k: tree[kk][bb][cc].get(m,0.0),tree_src[(k,b,c)],lvl=1 if single_brand else 2); r+=1
r+=1
put(w1,r,2,"NASAM REVENUE BY STREAM",BOLD); r+=1
sums={}
sums['Monthly fees']=month_row(w1,r,"Monthly fees",lambda m: sum(fee[(k,m)] for k in allk),SRC_WAFEQ); r+=1
sums['Commission']=month_row(w1,r,"Commission (billed)",lambda m: sum(v for (k,ch,m2),v in comm.items() if m2==m),SRC_WAFEQ); r+=1
sums['Setup']=month_row(w1,r,"Setup / one-time",lambda m: sum(setup[(k,m)] for k in allk),SRC_WAFEQ); r+=1
sums['Other']=month_row(w1,r,"Other",lambda m: sum(other[(k,m)] for k in allk),SRC_WAFEQ); r+=1
sums['Discounts']=month_row(w1,r,"Discounts",lambda m: sum(disc[(k,m)] for k in allk),SRC_WAFEQ); r+=1
tot_billed=month_row(w1,r,"TOTAL BILLED",lambda m: sum(billed[(k,m)] for k in allk),SRC_WAFEQ+" — ties to ledger",BOLD,GREY); r+=1
month_row(w1,r,"Memo: drafted in Wafeq, not yet issued (not in billed)",lambda m: sum(v for (k,m2),v in drafted.items() if m2==m),SRC_WAFEQ+" — DRAFT status; enters billed once sent"); r+=1
POSTW={m2:v for (k,m2),v in billed.items() if m2>M[-1]}
if POSTW:
    _pw=sum(POSTW.values()); _pm=", ".join(mlbl(x) for x in sorted(POSTW))
    put(w1,r,2,f"Memo: issued after the window closed ({_pm}) — not in any total above",BLACK)
    put(w1,r,3+len(M),round(_pw,2),BLACK,SAR0)
    put(w1,r,4+len(M),SRC_WAFEQ+" — enters the totals when that month closes",BLACK); r+=1
acc_row=month_row(w1,r,"Retail commission — closed POs, to invoice",lambda m: sum(d.get(m,0.0) for d in acc.values()),SRC_PO+" — net of retail already billed in Wafeq"); r+=1
saas_row=month_row(w1,r,"SaaS subscriptions (Salla App Store, gross)",lambda m: saas_rev.get(m,0.0),SRC_SALLA); r+=1
for s in SAAS_SUBS:
    if s[7]>0:
        month_row(w1,r,f"    {s[0]} — {s[3].lower()}, paid {mlbl(s[4][:7])}",lambda m,ss=s: ss[7] if m==ss[4][:7] else 0.0,SRC_SALLA,lvl=1); r+=1
share_row=month_row(w1,r,"less: Salla share (15%)",lambda m: -saas_rev.get(m,0.0)*SALLA_SHARE,"15% per Tarik — not pullable from Salla"); r+=1
tot_all=month_row(w1,r,"TOTAL REVENUE",lambda m: sum(billed[(k,m)] for k in allk)+sum(d.get(m,0.0) for d in acc.values())+saas_rev.get(m,0.0)*(1-SALLA_SHARE),"Billed + to-invoice + SaaS net of Salla share",BOLD,GREY); r+=2
put(w1,r,2,"BY CLIENT (billed)",BOLD); r+=1
for k,cons,st_,chn,brs in CL:
    lbl=clabel(k,chn)
    month_row(w1,r,lbl,lambda m,kk=k: billed[(kk,m)],SRC_WAFEQ); r+=1
tot_clients=month_row(w1,r,"TOTAL",lambda m: sum(billed[(k,m)] for k in allk),SRC_WAFEQ,BOLD,GREY); r+=1
assert abs(tot_billed-tot_clients)<0.02 and abs(sum(sums.values())-tot_billed)<0.02
assert abs(tot_all-tot_billed-acc_total-saas_total*(1-SALLA_SHARE))<0.02

# ---------- platform mapping check ----------
# Nasam fixed the per-channel commission mapping in the platform, so the platform's own toggle is
# now the authority on whether a channel is invoiced. This block reads that mapping (mapping.py) and
# holds it against what the workbook actually bills, so a switch flipped in the platform and never
# reflected in an invoice — or the reverse — shows up here instead of going unnoticed.
# The mapping check holds the platform's invoices against the ledger, so it can only use a month
# that has actually been ISSUED. September is drafted, not released, so that month is reported
# separately (DRAFTED below) rather than compared.
CLOSED=mapping.BILLED_MONTH
assert CLOSED in M, CLOSED
known={(k,c) for k in tree for b in tree[k] for c in tree[k][b]}|{(kk,ch) for (kk,b,ch) in alloc}
gmv_cc=defaultdict(float)
# commission is keyed by the WAFEQ channel name, so normalise the platform's name the same way
# before comparing — otherwise a Jahez sale billed as "Quick-commerce" reads as unbilled.
for (b,c,m),v in gmv.items(): gmv_cc[(B2C[b],P2W.get(c,c),m)]+=v
fee_c={k:{m:fee[(k,m)] for m in M} for k in allk}
rate_f={kk:{float(x) for x in vv} for kk,vv in rate_obs.items()}
findings=mapping.validate(known,gmv_cc,comm,fee_c,rate_f,M,CLOSED)
r+=1
put(w1,r,2,"PLATFORM MAPPING CHECK",BOLD); r+=1
put(w1,r,2,f"Read {mapping.AS_OF} · checked against the {mapping.BILLED_MONTH} issued invoices · {len(mapping.confirmed())} of {len({k for k,c in known})} clients read from the platform · {mapping.DRAFT_MONTH} is drafted, not released",BLACK)
put(w1,r,4+len(M),mapping.SOURCE,BLACK); r+=1
if not findings:
    put(w1,r,2,"Platform mapping and billing agree — nothing to resolve.",BLACK); r+=1
# brands the platform syncs that this workbook does not cover — reported, never folded into a total
if rev5.UNMAPPED:
    r+=1
    put(w1,r,2,"BRANDS THE PLATFORM SYNCS THAT THIS WORKBOOK DOES NOT COVER",BOLD); r+=1
    _u=sorted({b for b,_m,_g,_o,_s in rev5.UNMAPPED})
    put(w1,r,2,f"{len(_u)} brands, none mapped to a Wafeq client and none ever invoiced. "
               f"GMV below counts only from each one's own integration date.",BLACK)
    put(w1,r,4+len(M),"Not in any total on this sheet — what they are is an open question: Salla App Store "
                      "subscribers, prospects mid-onboarding, or test data",BLACK); r+=1
    for b in _u:
        d={mm:g for bb,mm,g,o,sy in rev5.UNMAPPED if bb==b}
        sy=[sy for bb,mm,g,o,sy in rev5.UNMAPPED if bb==b][0]
        fz=getattr(rev5,'UNMAPPED_FROZEN',{}).get(b)
        note=SRC_PLAT+f" — connected {sy}"+(f" · DEACTIVATED {fz}, figures frozen at the last complete reading" if fz else "")
        month_row(w1,r,f"    {b}"+(" (deactivated)" if fz else ""),lambda m,dd=d: dd.get(m,0.0),note,lvl=1); r+=1
    month_row(w1,r,"    TOTAL (not counted above)",
              lambda m: sum(g for _b,mm,g,_o,_s in rev5.UNMAPPED if mm==m),
              "Sum of the rows above",BOLD,GREY,lvl=1); r+=1
    if rev5.UNMAPPED_NO_SALES:
        put(w1,r,2,f"    Also synced, no sales since: {', '.join(rev5.UNMAPPED_NO_SALES)}",BLACK)
        olvl(w1,r,1); r+=1

# brands connected AFTER the window — post-window memo, never in a window total
_NM=[]; _SS=getattr(rev5,'SELF_SERVE_NOV',[])
if _NM or _SS:
    r+=1
    put(w1,r,2,"CONNECTED LATE \u2014 NOT IN ANY TOTAL ON THIS SHEET",BOLD); r+=1
    put(w1,r,2,f"{len(_NM)+len(_SS)} brands the platform syncs that this workbook does not cover, each connected "
               f"between 26 Oct and 27 Nov 2026. Thirteen of them joined in November, after this window closed; "
               f"all arrived with their history backfilled, so nothing they show inside the window is Nasam's. "
               f"Bimkook is the one exception \u2014 connected 26 Oct, so 97.48 of its sales fall inside October, "
               f"too small and too untermed to carry as a client row. Figures are each brand's own sales from "
               f"its integration date to {mapping.AS_OF}.",BLACK)
    put(w1,r,4+len(M),"The integration-date rule, same as Sonbol / Invita\u00b7Salla / Al-safa Care",BLACK); r+=1
    def _pw(rows,title,note):
        global r
        put(w1,r,2,f"    {title}",BOLD); put(w1,r,4+len(M),note,BLACK)
        put(w1,r,3+len(M),round(sum(g for _b,_d,g,_o in rows),2),BOLD,SAR0); olvl(w1,r,1); r+=1
        for b,d,g,o in sorted(rows,key=lambda x:(-x[2],x[0])):
            put(w1,r,2,f"        {b}",BLACK)
            put(w1,r,3+len(M),round(g,2),BLACK,SAR0)
            put(w1,r,4+len(M),f"{SRC_PLAT} \u2014 connected {d} \u00b7 {o:,} orders since",BLACK)
            olvl(w1,r,2); r+=1
    if _NM: _pw(_NM,"Nasam-managed (isNasamManaged on the platform)",
                "CLIENTS. No Wafeq contact, no recorded terms \u2014 nothing to bill November on; "
                "the December close needs a rate per channel for each")
    if _SS: _pw(_SS,"Self-serve App Store stores (not Nasam-managed)",
                "Not Nasam's revenue \u2014 listed so the block above is not read as all the platform syncs")

LBL={'x':"Decide: ",'d':"Drafted: ",'i':"Note: "}
for sev,b,c,txt in findings:
    put(w1,r,2,LBL[sev]+f"{b}"+(f" · {c}" if c!='—' else ""),BOLD if sev=='x' else BLACK)
    put(w1,r,4+len(M),txt,BLACK); r+=1
print("platform mapping check:", sum(1 for f in findings if f[0]=='x'), "to decide,",
      sum(1 for f in findings if f[0]=='d'), "drafted,", sum(1 for f in findings if f[0]=='i'), "notes")
for sev,b,c,txt in findings: print("   ", sev if sev!='i' else " ", b, "·", c, "—", txt)

# ---------- 2 Brand-Channel Detail (merged, grouped) ----------
w2=wb.create_sheet("2 Brand-Channel Detail")
hdr(w2,["Client","Brand","Channel","Metric","Model","Rate"]+ML+["Total","Source / Notes"],
    widths=[16,17,14,17,7,8]+[10]*len(M)+[11,50])
NC=7+len(M)+1
r=2
NOTES={("Wadi Halfa","fee"):"Temporary support discount (supply issues); card fee 2,000",
       ("Reetal","fee"):"Card 5% + 1,000; billed 4% + 2,000 under setup-period arrangement",
       ("Rimath","fee"):"Card 1,500 = 500 × 3 brands",
       ("Dar Sonbol","fee"):f"Agreed fee {mapping.ORGS['Dar Sonbol']['fee']:,.0f}/mo, confirmed by Tarik 10 Nov 2026, running from {mlbl(mapping.ORGS['Dar Sonbol']['fee_from'])} — the first month billed. Supersedes the 8,000 the organization dialog showed in Sep and the card's 5,000. Card: FAM 2% + 5,000/mo. Salla SaaS = separate added deal.",
       ("Nokush","fee"):"Card: 7%, no monthly fee"}
CARD={"Two United":"Card: MP 2% / Retail 1.5% + 5,000/mo","Ancy & Shaya":"Card: 4% + 1,500/mo",
      "Safwat Aljouf":"Card: 6%","Gamesir":"Card: 1.5%","Inivita":"Card: 7% + 1,500/mo",
      "Wadi Halfa":"Card: MP 4.5% / Retail 4% + 2,000/mo","Alfaris Group":"Card: 6% + 2,500/mo (Salla = SaaS)"}
# headline FAM marketplace rate from the same rate card as CARD/NOTES — shown on a mapped channel
# that has not been invoiced yet, where there is no billed rate to observe.
CARD_PCT={"Dar Sonbol":"2%","Two United":"2%","Ancy & Shaya":"4%","Safwat Aljouf":"6%","Gamesir":"1.5%",
          "Inivita":"7%","Nokush":"7%","Wadi Halfa":"4.5%","Alfaris Group":"6%","Reetal":"5%"}
def mrow(r,cells,vals,src,font=BLACK,fill=None,lvl=0,fmt=SAR):
    for i,v in enumerate(cells,1): put(w2,r,i,v,font,fill=fill)
    tot=0.0
    for j,m in enumerate(M):
        v=vals(m); tot+=v
        put(w2,r,7+j,round(v,2) if abs(v)>0.005 else None,font,fmt,fill)
    put(w2,r,7+len(M),round(tot,2),font,fmt,fill)
    put(w2,r,NC,src,BLACK)
    olvl(w2,r,lvl)
    return tot
grand=defaultdict(float)
for k,cons,st_,chn,brs in CL:
    haseco=k in tree or any(kk==k for (kk,b,ch) in alloc) or any(abs(fee[(k,m)])+abs(setup[(k,m)])+abs(other[(k,m)])+abs(disc[(k,m)])>0.005 for m in M)
    if not haseco: continue
    lbl=clabel(k,chn)
    mrow(r,[lbl,None,None,"Billed revenue",None,None],lambda m,kk=k: billed[(kk,m)],SRC_WAFEQ+((" · "+CARD[k]) if k in CARD else ""),BOLD,BILLED_F)
    for j,m in enumerate(M): grand[m]+=billed[(k,m)]
    r+=1
    kb=tree.get(k,{})
    brands=sorted(set(list(kb.keys())+[b for (kk,b,ch) in alloc if kk==k and not b.startswith('—')]+[b for (kk,b,ch) in acc if kk==k]))
    single_brand=len(brands)==1
    pend={(bb,ch):d for (kk,bb,ch),d in alloc.items() if kk==k and not bb.startswith('—')}
    shown=set()
    for b in brands:
        chans=sorted(set(list(kb.get(b,{}).keys())+[ch for (bb,ch) in pend if bb==b]+[ch for (kk,bb,ch) in acc if kk==k and bb==b]))
        blvl=1
        if not single_brand:
            mrow(r,[k,disp(b),None,"Sales",None,None],lambda m,bb=b,kk=k: sum(tree[kk][bb][cc].get(m,0.0) for cc in tree[kk].get(bb,{})),"Sum of channel sales below",BLACK,SALES_F,lvl=1)
            r+=1; blvl=2
        for c in chans:
            wch=P2W.get(c,c); shown.add((b,c)); shown.add((b,wch))
            has_sales=c in kb.get(b,{})
            if has_sales:
                mdl=model(b,c)
                mrow(r,[k,disp(b),c,"Sales",mdl,"0%" if not commissioned(b,c) else None],lambda m,bb=b,cc=c,kk=k: tree[kk][bb][cc].get(m,0.0),tree_src.get((k,b,c),SRC_PLAT)+plat_note(b,c),BLACK,SALES_F,lvl=blvl)
                r+=1
            key=(b,c) if (b,c) in pend else ((b,wch) if (b,wch) in pend else None)
            am=pend.pop(key) if key else None
            if am:
                ach=key[1]
                rs=rate_str(k,ach) or ({"Alfaris Group":"6%"}.get(k,"") if ach=='Amazon Retail' else "")
                src=SRC_WAFEQ+(" · brand split pro-rata platform GMV" if (k,ach) in alloc_note else "")
                mrow(r,[k,disp(b)+(" ≈" if (k,ach) in alloc_note else ""),ach,"Commission (billed)",model(b,ach),rs],lambda m,d=am: d.get(m,0.0),src,BLACK,BILLED_F,lvl=blvl)
                r+=1
            if (k,b,c) in acc:
                mrow(r,[k,disp(b),c,"Commission (to invoice)","FAM",f"{acc_rate[(k,b,c)]:g}%"],lambda m,d=acc[(k,b,c)]: d.get(m,0.0),SRC_PO+" — net of billed; on received value",BLACK,TOINV_F,lvl=blvl)
                r+=1
    for (kk,b,ch) in sorted(alloc.keys()):
        if kk==k and b.startswith('—'):
            rs=rate_str(k,ch) or ({"Alfaris Group":"6%"}.get(k,"") if ch=='Amazon Retail' else "")
            mrow(r,[k,b,ch,"Commission (billed)","FAM",rs],lambda m,d=alloc[(kk,b,ch)]: d.get(m,0.0),SRC_WAFEQ,BLACK,BILLED_F,lvl=1)
            r+=1
    # channels the platform maps for this client that carry no figure of their own yet
    o=mapping.ORGS.get(k) or {}
    for chn2 in sorted(set(o.get('on',{}))|set(o.get('off',[]))):
        if any((b,chn2) in shown for b in K2B.get(k,[])): continue
        b0=K2B.get(k,[None])[0]
        on2=mapping.commission_on(k,chn2)
        mrow(r,[k,disp(b0) if b0 else "—",chn2,"Mapping",model(b0,chn2) if b0 else None,
                "0%" if not on2 else f"{mapping.rate(k,chn2):g}%"],
             lambda m: 0.0,SRC_PLAT+" — mapped, no sales and no invoice yet"
             +(plat_note(b0,chn2) if b0 else ""),BLACK,lvl=1)
        r+=1
    if k=="Dar Sonbol":
        mrow(r,[k,disp(SONBOL),"aivi","Mapping","FAM","2%"],lambda m: 0.0,SRC_CARD+" — integration WIP, not a platform channel",BLACK,lvl=1)
        r+=1
    for label,src_,notekey in [("Monthly fee",fee,"fee"),("Setup / one-time",setup,None),("Other",other,None),("Discounts",disc,None)]:
        vals={m:src_[(k,m)] for m in M if abs(src_[(k,m)])>0.005}
        if not vals:
            if label=="Monthly fee" and k in ("Dar Sonbol","Nokush"):
                note=SRC_CARD+" · "+NOTES[(k,"fee")]
                mrow(r,[k,"—",None,label,None,"0" if k=="Nokush" else "—"],lambda m: 0.0,note,BLACK,lvl=1)
                r+=1
            continue
        note=SRC_WAFEQ
        if notekey and (k,notekey) in NOTES: note+=" · "+NOTES[(k,notekey)]
        if label=="Discounts": note+=" · setup-period 50% AM fee / agreed reduction / pricing error"
        mrow(r,[k,"—",None,label,None,None],lambda m,d=dict(vals): d.get(m,0.0),note,BLACK,BILLED_F,lvl=1)
        r+=1
    r+=1
mrow(r,["ALL CLIENTS",None,None,"Billed revenue",None,None],lambda m: grand[m],SRC_WAFEQ,BOLD,GREY); r+=1
mrow(r,["ALL CLIENTS",None,None,"Commission (to invoice)",None,None],lambda m: sum(d.get(m,0.0) for d in acc.values()),SRC_PO,BLACK,TOINV_F); r+=1
mrow(r,["ALL CLIENTS",None,None,"TOTAL incl. to-invoice",None,None],lambda m: grand[m]+sum(d.get(m,0.0) for d in acc.values()),"Billed + closed-PO commission",BOLD,GREY); r+=1

# ---------- 3 SaaS Subscriptions ----------
w3=wb.create_sheet("3 SaaS Subscriptions")
hdr(w3,["Store","Client","Merchant no.","Plan","Start","End","List price","Net (ex-VAT)","Paid (inc-VAT)","Coupon","Status","Source"],
    widths=[22,14,12,9,11,11,10,11,11,13,17,24])
r=2
for s in SAAS_SUBS:
    for i,v in enumerate(s,1):
        c=put(w3,r,i,v)
        if i in (7,8,9) and isinstance(v,(int,float)): c.number_format=SAR
    put(w3,r,12,SRC_SALLA)
    r+=1
put(w3,r,1,"TOTAL PAID (ex-VAT)",BOLD)
put(w3,r,8,round(saas_total,2),BOLD,SAR,GREY)
put(w3,r,12,SRC_SALLA)

# ---------- 4 Cost & Break-even ----------
if accounting.available():
    AOF=accounting.as_of(); SRC_ACC=f"Wafeq accounting export {AOF}"
    ser=accounting.series()
    # The drop carries data to the day before its date, so the last month it covers in full is the
    # one before its own month. Showing a later month here would put real revenue beside a cost of
    # almost nothing and make the break-even read far better than it is.
    _y,_mo=int(AOF[:4]),int(AOF[5:7])
    ACCT_LAST=f"{_y-1}-12" if _mo==1 else f"{_y}-{_mo-1:02d}"
    MC=[m for m in M if m<=ACCT_LAST]; MLC=[mlbl(m) for m in MC]
    def m4(*a,**k): return month_row(*a,months=MC,**k)
    w4=wb.create_sheet("4 Cost & Break-even")
    hdr(w4,["","Item"]+MLC+["Total","Source"],widths=[3,40]+[10]*len(MC)+[12,52])
    r=2
    put(w4,r,2,"REVENUE (from sheet 1)",BOLD); r+=1
    rev_b=m4(w4,r,"Billed revenue",lambda m: sum(billed[(k,m)] for k in allk),SRC_WAFEQ); r+=1
    rev_a=m4(w4,r,"Retail commission — closed POs, to invoice",lambda m: sum(d.get(m,0.0) for d in acc.values()),SRC_PO); r+=1
    rev_s=m4(w4,r,"SaaS subscriptions, net of Salla 15%",lambda m: saas_rev.get(m,0.0)*(1-SALLA_SHARE),SRC_SALLA); r+=1
    revf=lambda m: sum(billed[(k,m)] for k in allk)+sum(d.get(m,0.0) for d in acc.values())+saas_rev.get(m,0.0)*(1-SALLA_SHARE)
    rev_t=m4(w4,r,"TOTAL REVENUE",revf,"Sum of the three rows above",BOLD,GREY); r+=1
    r+=1

    put(w4,r,2,"NASAM OPERATING COST",BOLD); r+=1
    salf=lambda m: ser['salaries'].get(m,0.0)+ser['staff_adj'].get(m,0.0)
    m4(w4,r,"Salaries and staff cost",salf,SRC_ACC+" — journal, accounts 5201/5231 (+GOSI and insurance adjustments)"); r+=1
    op_accts=sorted({a for (a,m) in ser['operating'] if m in MC},
                    key=lambda a: (-sum(ser['operating'].get((a,m),0.0) for m in MC), a))
    for a in op_accts:
        if sum(ser['operating'].get((a,m),0.0) for m in MC)<=0.005: continue
        m4(w4,r,a,lambda m,a=a: ser['operating'].get((a,m),0.0),SRC_ACC+" — bills",lvl=1); r+=1
    zkf=lambda m: ser['zakat'].get(m,0.0)
    if sum(zkf(m) for m in MC)>0.005:
        m4(w4,r,"Zakat",zkf,SRC_ACC+" — journal, account 545",lvl=1); r+=1
    costf=lambda m: salf(m)+sum(ser['operating'].get((a,m),0.0) for a in op_accts)+zkf(m)
    cost_t=m4(w4,r,"TOTAL OPERATING COST",costf,"Salaries + bills (own cost) + zakat",BOLD,GREY); r+=1
    r+=1

    put(w4,r,2,"RESULT",BOLD); r+=1
    gapf=lambda m: revf(m)-costf(m)
    m4(w4,r,"Revenue less operating cost",gapf,"Break-even is this row at zero",BOLD,GREY); r+=1
    m4(w4,r,"Cost covered by revenue (%)",lambda m: (revf(m)/costf(m)*100) if costf(m)>0.005 else 0.0,
              "Revenue / operating cost",BLACK,None,'0"%"')
    put(w4,r,3+len(MC),round(rev_t/cost_t*100,1) if cost_t>0.005 else None,BLACK,'0.0"%"')  # window, not a sum of months
    r+=1
    r+=1

    put(w4,r,2,"SPENT ON A CLIENT'S BEHALF — rebill decision open",BOLD); r+=1
    cs_accts=sorted({a for (a,m) in ser['client_side'] if m in MC},
                    key=lambda a: (-sum(ser['client_side'].get((a,m),0.0) for m in MC), a))
    for a in cs_accts:
        if sum(ser['client_side'].get((a,m),0.0) for m in MC)<=0.005: continue
        note=accounting.CLIENT_SIDE.get(a,'')
        m4(w4,r,a,lambda m,a=a: ser['client_side'].get((a,m),0.0),SRC_ACC+" — bills · "+note,lvl=1); r+=1
    csf=lambda m: sum(ser['client_side'].get((a,m),0.0) for a in cs_accts)
    m4(w4,r,"TOTAL SPENT ON CLIENTS' BEHALF",csf,"Excluded from operating cost above — confirm what is rebilled",BOLD,GREY); r+=1
    r+=1

    put(w4,r,2,"HOW THE GAP WAS FUNDED",BOLD); r+=1
    m4(w4,r,"Partner contributions",lambda m: ser['funding'].get(m,0.0),SRC_ACC+" — journal, accounts 3231-3234 (funding, not revenue)"); r+=1
    if sum(ser['grant'].get(m,0.0) for m in MC)>0.005:
        m4(w4,r,"Monshaat support",lambda m: ser['grant'].get(m,0.0),SRC_ACC+" — journal, account 421"); r+=1
    m4(w4,r,"Salla payouts received (settlement account)",lambda m: ser['settlement'].get(m,0.0),SRC_ACC+" — journal, account 418 · cash timing, not a second revenue stream"); r+=1
    r+=1

    # ---- receivables: Wafeq live vs the accountant's statement ----
    ar=accounting.ar_statement()
    if ar:
        put(w4,r,2,f"RECEIVABLES — Wafeq live vs the accountant's statement ({ar['as_of']})",BOLD); r+=1
        for i,h in enumerate(["Client","Wafeq (live invoices)","Accountant statement","Difference","What the difference is"],2):
            c=put(w4,r,i,h,HDR); c.fill=HFILL
        r+=1
        wl=defaultdict(float)
        for L in wafeq_lines():
            if not L['first'] or L['status']=='DRAFT' or L['balance']<=0: continue
            wl[ckey(L['contact']) or L['contact']]+=L['balance']
        st=defaultdict(float)
        for row in ar['rows']: st[row['client']]+=row['closing']
        DIFF_NOTE={'Rimath':'Receipts booked in the ledger, not applied to the invoices in Wafeq',
                   'Alfaris Group':'739.48 — the six duplicated retail invoices, credited in the ledger only',
                   'Wadi Halfa':'Receipt booked in the ledger, not applied in Wafeq',
                   'Nokush':'Receipt booked in the ledger, not applied in Wafeq'}
        tw=ts=0.0
        for k in sorted(set(wl)|set(st), key=lambda k: (-st.get(k,0.0), -wl.get(k,0.0), k)):
            a,b=wl.get(k,0.0),st.get(k,0.0); tw+=a; ts+=b
            put(w4,r,2,k); put(w4,r,3,round(a,2) or None,BLACK,SAR); put(w4,r,4,round(b,2) or None,BLACK,SAR)
            put(w4,r,5,round(a-b,2) or None,BLACK,SAR)
            note=DIFF_NOTE.get(k,'') if abs(a-b)>0.01 else ''
            if k not in wl and b>0: note='Pass-through contact — excluded from revenue, still an open balance'
            put(w4,r,6,note); r+=1
        put(w4,r,2,"TOTAL",BOLD); put(w4,r,3,round(tw,2),BOLD,SAR,GREY); put(w4,r,4,round(ts,2),BOLD,SAR,GREY)
        put(w4,r,5,round(tw-ts,2),BOLD,SAR,GREY)
        put(w4,r,6,"Statement rows tie to debit less credit ("+f"{ar['rows_total']:,.2f}"+"); its printed footer says "
                   +f"{ar['printed_total']:,.2f}"+" — with the accountant",BOLD); r+=2
    put(w4,r,2,"Read this sheet with care",BOLD); r+=1
    for t in ["Cost is on a cash-recorded basis: a bill lands in the month it was entered, so months are lumpy (accounting fees, insurance and government fees arrive in blocks).",
              "Salaries come from the journal, bills from the purchase ledger. Nothing here is accrued or apportioned.",
              "The client-side block is excluded from operating cost on purpose. Until each line is confirmed as rebilled or absorbed, the true cost sits between the two totals.",
              "Partner contributions are how the gap has been funded to date. They are not revenue and never enter the revenue sheets."]:
        c=put(w4,r,2,t); c.alignment=Alignment(wrap_text=True,vertical="top"); w4.row_dimensions[r].height=28; r+=1

OUT=os.path.join(HERE,"output","Nasam_Revenue_View.xlsx")
# Only the weekly run writes the workbook. verify.py and ad-hoc analysis import this module for its
# client map and parsed figures; re-saving on import rewrote the committed file with fresh zip
# timestamps and left the tree dirty with no change of content.
def _freeze(path, stamp):
    """Make the saved .xlsx a pure function of its inputs.

    openpyxl stamps the wall clock into docProps/core.xml on every save (writer/excel.py sets
    properties.modified during save_workbook, so setting it beforehand does not survive), and it
    writes the current time into each zip entry's header. Both made the committed workbook differ
    on every rebuild even when every cell was identical, which meant `git diff` could not answer
    "did anything actually change this week?". This rewrites the archive with the modified stamp
    and all entry timestamps pinned to the run's read date. Cells are untouched.
    """
    import zipfile, re
    with zipfile.ZipFile(path) as z:
        members=[(i, z.read(i.filename)) for i in z.infolist()]
    iso=stamp.strftime('%Y-%m-%dT%H:%M:%SZ')
    dt=(stamp.year, stamp.month, stamp.day, 0, 0, 0)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for info, data in members:
            if info.filename=='docProps/core.xml':
                data=re.sub(rb'(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)',
                            rb'\g<1>'+iso.encode()+rb'\g<2>', data)
            ni=zipfile.ZipInfo(info.filename, date_time=dt)
            ni.compress_type=info.compress_type; ni.external_attr=info.external_attr
            z.writestr(ni, data)

if __name__=='__main__':
    wb.save(OUT)
    _freeze(OUT, _STAMP)
    print('SAVED', os.path.getsize(OUT), 'bytes')
_bw=sum(v for (k,m),v in billed.items() if m in M)
print('billed:', round(_bw,2), '| to-invoice:', round(acc_total,2), '| SaaS gross:', round(saas_total,2), '| SaaS net:', round(saas_total*(1-SALLA_SHARE),2),
      '| TOTAL:', round(_bw+acc_total+saas_total*(1-SALLA_SHARE),2))
if POSTW: print('post-window (issued, outside the window):', round(sum(POSTW.values()),2), sorted(POSTW))
print('sales: managed', round(man_tot), '+ retail', round(ret_tot,2), '+ SaaS', round(saas_tot), '=', round(all_tot))
