"""
╔═══════════════════════════════════════════════════════════╗
║           PHANTOMTRACE v4.0 — THE BEAST                  ║
║         Advanced OSINT Investigation Framework            ║
║                    by  S H A N X                          ║
║              Leave No Trace. Find Everything.             ║
╚═══════════════════════════════════════════════════════════╝
"""

import socket,requests,threading,sqlite3,ssl,json,os,re,hashlib
import urllib.parse,subprocess,time,sys,webbrowser,struct,ipaddress
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor,as_completed
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.rule import Rule
from rich import print as rprint
from credits import check_and_spend, show_credits_info, get_credits, init_credits_db, admin_generate_codes

console=Console()

# ══════════════════════════════════════════════════════════════════
#  PDF ENGINE
# ══════════════════════════════════════════════════════════════════
def generate_pdf(module_name,target,findings):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,HRFlowable,PageBreak
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        W,H=A4
        RED=colors.HexColor("#CC0000"); DARK=colors.HexColor("#080810")
        DG=colors.HexColor("#111122"); MID=colors.HexColor("#333345")
        DW=colors.HexColor("#AAAACC"); GR=colors.HexColor("#00CC66")
        WH=colors.white; GRID=colors.HexColor("#1A1A2A")
        BG1=colors.HexColor("#0D0D1A"); BG2=colors.HexColor("#111120")
        ts=datetime.now().strftime("%Y%m%d_%H%M%S")
        st=re.sub(r'[^a-zA-Z0-9_.-]','_',target)[:30]
        op=f"PhantomTrace_{module_name.replace(' ','_')}_{st}_{ts}.pdf"
        def cbg(c,d):
            c.saveState(); c.setFillColor(DARK); c.rect(0,0,W,H,fill=1,stroke=0)
            c.setFillColor(RED); c.rect(0,H-6*mm,W,6*mm,fill=1,stroke=0)
            c.setFillColor(RED); c.rect(0,0,W,4*mm,fill=1,stroke=0)
            p=c.beginPath(); p.moveTo(0,H*0.62); p.lineTo(W,H*0.45); p.lineTo(W,H*0.48); p.lineTo(0,H*0.65); p.close()
            c.setFillColor(colors.HexColor("#1A0000")); c.drawPath(p,fill=1,stroke=0); c.restoreState()
        def ibg(c,d):
            c.saveState(); c.setFillColor(DARK); c.rect(0,0,W,H,fill=1,stroke=0)
            c.setFillColor(DG); c.rect(0,H-14*mm,W,14*mm,fill=1,stroke=0)
            c.setFillColor(RED); c.rect(0,H-14*mm,W,1.5*mm,fill=1,stroke=0)
            c.setFillColor(WH); c.setFont("Helvetica-Bold",9); c.drawString(15*mm,H-10*mm,"PHANTOMTRACE")
            c.setFont("Helvetica",8); c.setFillColor(DW); c.drawRightString(W-15*mm,H-10*mm,f"{module_name}  |  {target[:40]}")
            c.setFillColor(DG); c.rect(0,0,W,10*mm,fill=1,stroke=0)
            c.setFillColor(RED); c.rect(0,9.5*mm,W,0.5*mm,fill=1,stroke=0)
            c.setFillColor(MID); c.setFont("Helvetica",7)
            c.drawString(15*mm,3.5*mm,"PHANTOMTRACE  |  by Shanx  |  Confidential  |  Ethical Use Only")
            c.drawRightString(W-15*mm,3.5*mm,f"Page {d.page}"); c.restoreState()
        doc=SimpleDocTemplate(op,pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=20*mm,bottomMargin=16*mm)
        def S(n,**k):
            from reportlab.lib.styles import getSampleStyleSheet
            b=k.pop("base","Normal"); return ParagraphStyle(n,parent=getSampleStyleSheet()[b],**k)
        sH=S("H",fontSize=48,textColor=WH,fontName="Helvetica-Bold",leading=56,alignment=TA_CENTER)
        sT=S("T",fontSize=16,textColor=RED,fontName="Helvetica-Bold",leading=20,alignment=TA_CENTER)
        sM=S("M",fontSize=10,textColor=DW,fontName="Helvetica",leading=14,alignment=TA_CENTER)
        sS=S("S",fontSize=11,textColor=RED,fontName="Helvetica-Bold",leading=14)
        sB=S("B",fontSize=9,textColor=DW,fontName="Helvetica",leading=13)
        def sec(t): return [Spacer(1,4*mm),Paragraph(f"[ {t.upper()} ]",sS),HRFlowable(width="100%",thickness=1,color=RED,spaceAfter=4,spaceBefore=2)]
        def ft(rows):
            if not rows: return [Paragraph("No data.",sB)]
            data=[[Paragraph(str(k),S(f"k{i}",fontSize=9,textColor=WH,fontName="Helvetica-Bold")),
                   Paragraph(str(v),S(f"v{i}",fontSize=9,textColor=GR,fontName="Helvetica"))]
                  for i,(k,v) in enumerate(rows)]
            t=Table(data,colWidths=[55*mm,110*mm])
            t.setStyle(TableStyle([("ROWBACKGROUNDS",(0,0),(-1,-1),[BG1,BG2]),("GRID",(0,0),(-1,-1),0.3,GRID),
                ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5),
                ("LEFTPADDING",(0,0),(-1,-1),6),("RIGHTPADDING",(0,0),(-1,-1),6),
                ("VALIGN",(0,0),(-1,-1),"TOP"),("LINEBELOW",(0,0),(-1,0),1,RED)]))
            return [t]
        story=[]
        story.append(Spacer(1,60*mm)); story.append(Paragraph("PHANTOMTRACE",sH))
        story.append(Spacer(1,4*mm)); story.append(Paragraph("Advanced OSINT Investigation Framework",sT))
        story.append(Spacer(1,8*mm)); story.append(HRFlowable(width="50%",thickness=1.5,color=RED,hAlign="CENTER",spaceAfter=8))
        story.append(Paragraph(f"Module:  {module_name}",sM)); story.append(Spacer(1,3*mm))
        story.append(Paragraph(f"Target:  {target}",sM)); story.append(Spacer(1,3*mm))
        story.append(Paragraph(f"Date:    {datetime.now().strftime('%B %d, %Y  %H:%M:%S')}",sM))
        story.append(Spacer(1,5*mm))
        story.append(Paragraph("by  S H A N X",S("by",fontSize=14,textColor=RED,fontName="Helvetica-Bold",leading=18,alignment=TA_CENTER)))
        story.append(Spacer(1,4*mm))
        story.append(Paragraph("CONFIDENTIAL  |  FOR AUTHORISED USE ONLY",S("cf",fontSize=8,textColor=MID,fontName="Helvetica-Bold",leading=12,alignment=TA_CENTER)))
        story.append(PageBreak())
        story+=sec("Investigation Summary")
        story+=ft([("Target",target),("Module",module_name),("Timestamp",datetime.now().strftime("%Y-%m-%d %H:%M:%S")),("Status","Complete")])
        for st2,rows in findings.items():
            story+=sec(st2)
            if isinstance(rows,list) and rows: story+=ft(rows)
            elif isinstance(rows,str): story.append(Paragraph(rows,sB))
            story.append(Spacer(1,3*mm))
        story+=sec("Disclaimer")
        story.append(Paragraph("This report was generated by PhantomTrace for authorised OSINT investigation only. Any misuse is strictly prohibited. Shanx bears no responsibility for misuse.",sB))
        doc.build(story,onFirstPage=cbg,onLaterPages=ibg)
        console.print(f"\n[bold red][ PDF REPORT ][/bold red] [green]Saved → {op}[/green]")
        return op
    except Exception as e:
        console.print(f"[yellow]PDF skipped: {e}[/yellow]"); return None

# ══════════════════════════════════════════════════════════════════
#  BANNER
# ══════════════════════════════════════════════════════════════════
def banner():
    console.print("""
[bold red]
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝
[/bold red]
[bold white]              T R A C E[/bold white] [red]|[/red] [white]v4.0  —  The Beast[/white]
[dim]                   Advanced OSINT Investigation Framework[/dim]
[bold red]                         by  S H A N X[/bold red]
[dim]              Leave No Trace.  Find Everything.  Always.[/dim]
[dim]          ─────────────────────────────────────────────────[/dim]
""")

# ══════════════════════════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════════════════════════
def init_db():
    conn=sqlite3.connect('phantomtrace.db'); c=conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY AUTOINCREMENT,
        target TEXT,module TEXT,result TEXT,timestamp TEXT)''')
    conn.commit(); conn.close()

def save_result(target,module,result):
    conn=sqlite3.connect('phantomtrace.db'); c=conn.cursor()
    c.execute("INSERT INTO scans(target,module,result,timestamp)VALUES(?,?,?,?)",
              (target,module,str(result),datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close()

def view_history():
    conn=sqlite3.connect('phantomtrace.db'); c=conn.cursor()
    c.execute("SELECT id,target,module,timestamp FROM scans ORDER BY id DESC LIMIT 20")
    rows=c.fetchall(); conn.close()
    t=Table(show_header=True,header_style="bold red")
    t.add_column("ID",style="red",width=5); t.add_column("Target",style="white",width=28)
    t.add_column("Module",style="green",width=22); t.add_column("Time",style="dim",width=20)
    for row in rows: t.add_row(str(row[0]),row[1],row[2],row[3])
    console.print(f"\n[bold red][ SCAN HISTORY ][/bold red]\n"); console.print(t)

HEADERS={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120"}

def mk_table(c1="Field",c2="Value",w1=28):
    t=Table(show_header=True,header_style="bold red")
    t.add_column(c1,style="white",width=w1); t.add_column(c2,style="green"); return t

def auto_browser(urls):
    """Auto open multiple URLs in browser tabs"""
    for url in urls:
        try: webbrowser.open(url,new=2)
        except: pass

# ══════════════════════════════════════════════════════════════════
#  IP FROM PHONE — OUR OWN ENGINE
# ══════════════════════════════════════════════════════════════════
def get_ip_from_phone(phone):
    """
    Attempt to find IP related info from phone number.
    Method: WhatsApp web check + Telegram + public OSINT
    Note: Direct SS7-level IP lookup requires carrier access (illegal without auth)
    We use all legal public methods.
    """
    clean=re.sub(r'[\s\-\(\)\+]','',phone)
    results={}
    console.print(f"\n[bold red][ IP HUNT FROM PHONE ][/bold red] +{clean}\n")
    console.print(f"[dim]Attempting all legal IP discovery methods...[/dim]\n")

    t=mk_table("Method","Result")

    # Method 1: WhatsApp CDN — when WhatsApp loads profile pic, it reveals CDN IP
    try:
        wa_url=f"https://wa.me/{clean}"
        r=requests.get(wa_url,headers=HEADERS,timeout=8,allow_redirects=True)
        final_url=r.url
        t.add_row("WhatsApp Redirect",f"[green]{final_url}[/green]")
        # Check if WhatsApp account exists
        if "send" in final_url.lower() or clean in final_url:
            t.add_row("WhatsApp Account","[green]EXISTS[/green]")
            results['whatsapp']="Active"
        else:
            t.add_row("WhatsApp Account","[red]NOT FOUND[/red]")
    except Exception as e:
        t.add_row("WhatsApp Check",f"[yellow]{e}[/yellow]")

    # Method 2: Telegram account check
    try:
        tg_url=f"https://t.me/+{clean}"
        r=requests.get(tg_url,headers=HEADERS,timeout=8)
        if r.status_code==200 and "tgme_page" in r.text:
            t.add_row("Telegram Account","[green]EXISTS[/green]")
            results['telegram']="Active"
        else:
            t.add_row("Telegram Account","[red]NOT FOUND[/red]")
    except:
        t.add_row("Telegram Check","[yellow]Could not check[/yellow]")

    # Method 3: Carrier DNS lookup
    clean_cc=clean[:2] if clean.startswith("91") else clean[:1]
    try:
        # Try to resolve carrier domains
        carrier_domains={
            "91":["airtel.in","jio.com","vodafoneidea.com","bsnl.co.in"],
            "1": ["att.com","verizon.com","t-mobile.com"],
            "44":["ee.co.uk","o2.co.uk","vodafone.co.uk","three.co.uk"],
            "49":["telekom.de","vodafone.de","o2online.de"],
        }
        if clean_cc in carrier_domains:
            t.add_row("Carrier Domains","[dim]Checking...[/dim]")
            for domain in carrier_domains[clean_cc]:
                try:
                    ip=socket.gethostbyname(domain)
                    t.add_row(f"Carrier {domain}",f"[green]{ip}[/green]")
                except: pass

    except: pass

    # Method 4: Google dork for IP mentions
    dorks=[
        (f'"{phone}" IP address',        "IP Dork"),
        (f'"+{clean}" IP',               "Full Number IP"),
        (f'"{phone}" location tracker',  "Location Dork"),
    ]
    t.add_row("","")
    t.add_row("[bold]Google Dorks[/bold]","[dim]Open these to find IP mentions[/dim]")
    for dork,purpose in dorks:
        enc=urllib.parse.quote(dork)
        t.add_row(purpose,f"https://google.com/search?q={enc}")

    console.print(t)

    # Auto open WhatsApp check in browser
    console.print(f"\n[bold red][ AUTO BROWSER OPENING ][/bold red]")
    urls=[
        f"https://wa.me/{clean}",
        f"https://t.me/+{clean}",
        f"https://www.truecaller.com/search/in/{clean}",
    ]
    console.print(f"[dim]Opening {len(urls)} tabs automatically...[/dim]")
    auto_browser(urls)
    console.print(f"[green]✓ {len(urls)} browser tabs opened[/green]")

    # Important note
    console.print(f"\n[yellow][ NOTE ] True IP-from-phone requires SS7 network access[/yellow]")
    console.print(f"[yellow]which is only available to telecom carriers and law enforcement.[/yellow]")
    console.print(f"[yellow]PhantomTrace uses all LEGAL public methods above.[/yellow]")

    return results

# ══════════════════════════════════════════════════════════════════
#  MODULE 1 — IP INTELLIGENCE
# ══════════════════════════════════════════════════════════════════
def ip_intel(target):
    console.print(f"\n[bold red][ IP INTELLIGENCE ][/bold red] Target: [white]{target}[/white]\n")
    results={}; findings={}
    try:
        ip=socket.gethostbyname(target)
        console.print(f"[green]✓[/green] Resolved: [bold white]{ip}[/bold white]")
        r=requests.get(f"https://ipinfo.io/{ip}/json",timeout=10); data=r.json()
        t=mk_table()
        basic=[("IP Address",data.get("ip","N/A")),("Hostname",data.get("hostname","N/A")),
               ("City",data.get("city","N/A")),("Region",data.get("region","N/A")),
               ("Country",data.get("country","N/A")),("Coordinates",data.get("loc","N/A")),
               ("ISP / Org",data.get("org","N/A")),("Timezone",data.get("timezone","N/A")),
               ("Postal Code",data.get("postal","N/A"))]
        for f,v in basic: t.add_row(f,str(v)); results[f]=str(v)
        console.print(t)
        loc=data.get("loc","")
        if loc:
            maps=f"https://maps.google.com/?q={loc}"
            console.print(f"\n[bold red]Maps:[/bold red] [green]{maps}[/green]")
            results["Maps"]=maps
            console.print(f"[dim]Auto-opening Google Maps...[/dim]")
            webbrowser.open(maps,new=2)
        try:
            r2=requests.get(f"http://ip-api.com/json/{ip}?fields=status,isp,org,as,mobile,proxy,hosting",timeout=8)
            d2=r2.json()
            if d2.get("status")=="success":
                t2=mk_table("Extra","Value")
                extras=[("ISP",d2.get("isp","N/A")),("ASN",d2.get("as","N/A")),
                        ("Mobile",str(d2.get("mobile","N/A"))),("Proxy/VPN",str(d2.get("proxy","N/A"))),
                        ("Hosting",str(d2.get("hosting","N/A")))]
                for f,v in extras: t2.add_row(f,str(v)); results[f]=str(v)
                console.print(t2)
        except: pass
        console.print(f"\n[bold red][ PORT SCAN ][/bold red]\n")
        ports={21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",110:"POP3",
               143:"IMAP",443:"HTTPS",445:"SMB",1433:"MSSQL",3306:"MySQL",3389:"RDP",
               5432:"PostgreSQL",5900:"VNC",6379:"Redis",8080:"HTTP-Alt",8443:"HTTPS-Alt",
               9200:"Elasticsearch",27017:"MongoDB"}
        pt=Table(show_header=True,header_style="bold red")
        pt.add_column("Port",style="white",width=8); pt.add_column("Service",style="white",width=15)
        pt.add_column("Status",width=12); pt.add_column("Banner",style="dim")
        open_ports=[]; lock=threading.Lock()
        def scan_port(port,service):
            try:
                s=socket.socket(socket.AF_INET,socket.SOCK_STREAM); s.settimeout(1)
                res=s.connect_ex((ip,port)); banner_txt=""
                if res==0:
                    try: s.send(b"HEAD / HTTP/1.0\r\n\r\n"); banner_txt=s.recv(64).decode(errors='ignore').strip()[:40]
                    except: pass
                s.close()
                with lock:
                    if res==0: open_ports.append(port); pt.add_row(str(port),service,"[bold green]OPEN[/bold green]",banner_txt)
                    else: pt.add_row(str(port),service,"[red]CLOSED[/red]","")
            except:
                with lock: pt.add_row(str(port),service,"[yellow]FILTERED[/yellow]","")
        with ThreadPoolExecutor(max_workers=22) as ex:
            for port,svc in ports.items(): ex.submit(scan_port,port,svc)
        console.print(pt)
        console.print(f"\n[green]✓ {len(open_ports)} open port(s): {open_ports}[/green]")
        # Auto open threat intel
        console.print(f"\n[bold red][ AUTO THREAT INTEL — OPENING BROWSER ][/bold red]")
        threat_urls=[
            f"https://www.shodan.io/host/{ip}",
            f"https://www.virustotal.com/gui/ip-address/{ip}",
            f"https://www.abuseipdb.com/check/{ip}",
        ]
        for url in threat_urls: console.print(f"  [green]→[/green] {url}")
        open_choice=input("\n  Auto-open threat intel in browser? (y/n) > ").strip().lower()
        if open_choice=='y':
            auto_browser(threat_urls)
            console.print(f"[green]✓ {len(threat_urls)} tabs opened[/green]")
        findings["IP Information"]=[(k,v) for k,v in results.items()]
        findings["Open Ports"]=[("Ports Found",str(open_ports))]
        findings["Threat Intel"]=[(u.split('/')[2],u) for u in threat_urls]
        save_result(target,"IP Intelligence",results)
        generate_pdf("IP Intelligence",target,findings)
    except Exception as e: console.print(f"[red]✗ Error: {e}[/red]")

# ══════════════════════════════════════════════════════════════════
#  MODULE 2 — USERNAME HUNT
# ══════════════════════════════════════════════════════════════════
def username_hunt(username):
    console.print(f"\n[bold red][ USERNAME HUNT ][/bold red] Target: [white]{username}[/white]\n")

    # Load from DB if available, else use built-in list
    platforms={}
    if os.path.exists("databases/platforms.db"):
        conn=sqlite3.connect("databases/platforms.db"); c=conn.cursor()
        c.execute("SELECT name,url_pattern FROM platforms")
        rows=c.fetchall(); conn.close()
        for name,pattern in rows:
            platforms[name]=pattern.replace("{}",username)
        console.print(f"[green]✓ Loaded {len(platforms)} platforms from database[/green]\n")
    else:
        platforms={
            "Instagram":f"https://www.instagram.com/{username}","Twitter/X":f"https://twitter.com/{username}",
            "TikTok":f"https://www.tiktok.com/@{username}","Facebook":f"https://www.facebook.com/{username}",
            "LinkedIn":f"https://www.linkedin.com/in/{username}","Pinterest":f"https://www.pinterest.com/{username}",
            "GitHub":f"https://github.com/{username}","GitLab":f"https://gitlab.com/{username}",
            "Reddit":f"https://www.reddit.com/user/{username}","Medium":f"https://medium.com/@{username}",
            "HackerOne":f"https://hackerone.com/{username}","TryHackMe":f"https://tryhackme.com/p/{username}",
            "HackTheBox":f"https://app.hackthebox.com/profile/{username}","Steam":f"https://steamcommunity.com/id/{username}",
            "Twitch":f"https://www.twitch.tv/{username}","YouTube":f"https://www.youtube.com/@{username}",
            "Patreon":f"https://www.patreon.com/{username}","Fiverr":f"https://www.fiverr.com/{username}",
            "Behance":f"https://www.behance.net/{username}","Soundcloud":f"https://soundcloud.com/{username}",
            "Keybase":f"https://keybase.io/{username}","Pastebin":f"https://pastebin.com/u/{username}",
            "Dev.to":f"https://dev.to/{username}","Kaggle":f"https://www.kaggle.com/{username}",
            "Replit":f"https://replit.com/@{username}","Linktree":f"https://linktr.ee/{username}",
            "About.me":f"https://about.me/{username}","Ko-fi":f"https://ko-fi.com/{username}",
            "Goodreads":f"https://www.goodreads.com/{username}","Letterboxd":f"https://letterboxd.com/{username}",
            "Chess.com":f"https://www.chess.com/member/{username}","Lichess":f"https://lichess.org/@/{username}",
            "Dribbble":f"https://dribbble.com/{username}","ArtStation":f"https://www.artstation.com/{username}",
            "Spotify":f"https://open.spotify.com/user/{username}","LastFm":f"https://www.last.fm/user/{username}",
            "Cashapp":f"https://cash.app/${username}","Venmo":f"https://venmo.com/{username}",
            "ProductHunt":f"https://www.producthunt.com/@{username}","AngelList":f"https://angel.co/u/{username}",
            "Imgur":f"https://imgur.com/user/{username}","Strava":f"https://www.strava.com/athletes/{username}",
            "Duolingo":f"https://www.duolingo.com/profile/{username}","Wattpad":f"https://www.wattpad.com/user/{username}",
            "Ask.fm":f"https://ask.fm/{username}","Tumblr":f"https://{username}.tumblr.com",
            "Substack":f"https://{username}.substack.com","Bandcamp":f"https://{username}.bandcamp.com",
            "HackerNews":f"https://news.ycombinator.com/user?id={username}","Quora":f"https://www.quora.com/profile/{username}",
        }

    found=[]; not_found=[]; lock=threading.Lock()
    t=Table(show_header=True,header_style="bold red")
    t.add_column("Platform",style="white",width=18); t.add_column("Status",width=14); t.add_column("URL",style="dim")

    def check(name,url):
        try:
            r=requests.get(url,headers=HEADERS,timeout=7,allow_redirects=True)
            with lock:
                if r.status_code==200: found.append((name,url)); t.add_row(name,"[bold green]  FOUND  [/bold green]",url)
                else: not_found.append(name); t.add_row(name,"[red]NOT FOUND[/red]",url)
        except:
            with lock: t.add_row(name,"[yellow] TIMEOUT [/yellow]",url)

    console.print(f"[dim]Hunting across {len(platforms)} platforms...[/dim]\n")
    with ThreadPoolExecutor(max_workers=25) as ex:
        futs={ex.submit(check,n,u):n for n,u in platforms.items()}
        for f in as_completed(futs): pass

    console.print(t)
    console.print(f"\n[green]✓ Found on {len(found)} platforms[/green]")

    if found:
        console.print(f"\n[bold red][ CONFIRMED PROFILES ][/bold red]")
        for name,url in found: console.print(f"  [green]→[/green] [white]{name}:[/white] {url}")
        # Auto open all found profiles
        open_choice=input("\n  Auto-open all found profiles in browser? (y/n) > ").strip().lower()
        if open_choice=='y':
            auto_browser([u for _,u in found])
            console.print(f"[green]✓ {len(found)} profile tabs opened[/green]")

    findings={"Found Profiles":[(n,u) for n,u in found],
              "Stats":[("Searched",str(len(platforms))),("Found",str(len(found))),("Not Found",str(len(not_found)))]}
    save_result(username,"Username Hunt",{"found":[f[0] for f in found]})
    generate_pdf("Username Hunt",username,findings)

# ══════════════════════════════════════════════════════════════════
#  MODULE 3 — EMAIL OSINT
# ══════════════════════════════════════════════════════════════════
def email_osint(email):
    console.print(f"\n[bold red][ EMAIL OSINT ][/bold red] Target: [white]{email}[/white]\n")
    results={}; findings={}
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',email):
        console.print("[red]✗ Invalid email[/red]"); return
    console.print("[green]✓ Valid email format[/green]")
    domain=email.split('@')[1]; username=email.split('@')[0]
    console.print(f"[green]✓ Username: [white]{username}[/white]  |  Domain: [white]{domain}[/white][/green]\n")
    t=mk_table("Check","Result")

    # Gravatar
    email_hash=hashlib.md5(email.lower().encode()).hexdigest()
    try:
        r=requests.get(f"https://www.gravatar.com/avatar/{email_hash}?d=404",timeout=8)
        found=r.status_code==200
        t.add_row("Gravatar","[green]FOUND[/green]" if found else "[red]NOT FOUND[/red]")
        results['gravatar']=found
        if found: results['gravatar_url']=f"https://www.gravatar.com/avatar/{email_hash}"
    except: t.add_row("Gravatar","[yellow]TIMEOUT[/yellow]")

    # Domain check
    try:
        domain_ip=socket.gethostbyname(domain)
        t.add_row("Domain Resolves",f"[green]YES → {domain_ip}[/green]"); results['domain_ip']=domain_ip
    except: t.add_row("Domain Resolves","[red]NO[/red]")

    # SMTP direct verification
    smtp_verified=False
    for port in [25,587,465]:
        try:
            import smtplib
            s=socket.socket(socket.AF_INET,socket.SOCK_STREAM); s.settimeout(5)
            if s.connect_ex((domain,port))==0:
                t.add_row(f"SMTP Port {port}","[green]OPEN[/green]")
                results[f'smtp_{port}']=True
                # Try RCPT TO verification
                try:
                    smtp=smtplib.SMTP(timeout=8); smtp.connect(domain,port)
                    smtp.helo("phantomtrace.verify")
                    smtp.mail("verify@phantomtrace.verify")
                    code,msg=smtp.rcpt(email)
                    if code==250:
                        t.add_row("Mailbox Exists","[bold green]VERIFIED ✓[/bold green]")
                        smtp_verified=True
                    elif code==550:
                        t.add_row("Mailbox Exists","[red]DOES NOT EXIST[/red]")
                    else:
                        t.add_row("Mailbox Exists",f"[yellow]UNKNOWN (code {code})[/yellow]")
                    smtp.quit()
                except: t.add_row("SMTP Verify","[yellow]Server blocks verification[/yellow]")
                s.close(); break
            s.close()
        except: pass

    # Disposable check
    if os.path.exists("databases/disposable.db"):
        conn=sqlite3.connect("databases/disposable.db"); c=conn.cursor()
        c.execute("SELECT * FROM disposable WHERE domain=?",(domain,))
        if c.fetchone():
            t.add_row("Disposable Email","[bold red]YES — TEMP MAIL DETECTED[/bold red]")
            results['disposable']=True
        else:
            t.add_row("Disposable Email","[green]NOT DISPOSABLE[/green]")
        conn.close()

    # Platform checks
    platforms={"GitHub":f"https://github.com/{username}","Twitter/X":f"https://twitter.com/{username}",
        "Instagram":f"https://www.instagram.com/{username}","Reddit":f"https://www.reddit.com/user/{username}",
        "TikTok":f"https://www.tiktok.com/@{username}","LinkedIn":f"https://www.linkedin.com/in/{username}",
        "Medium":f"https://medium.com/@{username}","Dev.to":f"https://dev.to/{username}",
        "GitLab":f"https://gitlab.com/{username}","HackerOne":f"https://hackerone.com/{username}",
        "YouTube":f"https://www.youtube.com/@{username}","Steam":f"https://steamcommunity.com/id/{username}",
        "Twitch":f"https://www.twitch.tv/{username}","Pastebin":f"https://pastebin.com/u/{username}",
        "Pinterest":f"https://www.pinterest.com/{username}","Keybase":f"https://keybase.io/{username}"}
    found_plats=[]; lock=threading.Lock()
    def check_plat(name,url):
        try:
            r=requests.get(url,headers=HEADERS,timeout=6)
            with lock:
                if r.status_code==200: found_plats.append((name,url)); t.add_row(f"@{username} on {name}","[green]FOUND[/green]")
                else: t.add_row(f"@{username} on {name}","[red]NOT FOUND[/red]")
        except:
            with lock: t.add_row(f"@{username} on {name}","[yellow]TIMEOUT[/yellow]")
    with ThreadPoolExecutor(max_workers=16) as ex:
        for name,url in platforms.items(): ex.submit(check_plat,name,url)

    # HIBP
    try:
        r=requests.get(f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}",
                      headers={**HEADERS,"hibp-api-key":"FREE"},timeout=8)
        if r.status_code==200: t.add_row("Data Breaches",f"[bold red]IN {len(r.json())} BREACH(ES)![/bold red]")
        elif r.status_code==404: t.add_row("Data Breaches","[green]CLEAN[/green]")
        else: t.add_row("Data Breaches","[yellow]Check haveibeenpwned.com[/yellow]")
    except: t.add_row("Data Breaches","[yellow]Check haveibeenpwned.com[/yellow]")

    console.print(t)

    # Auto dorks + browser
    console.print(f"\n[bold red][ AUTO GOOGLE DORKS ][/bold red]")
    dorks=[(f'"{email}"',"Direct"),(f'"{email}" site:pastebin.com',"Pastebin"),
           (f'"{email}" password',"Leaks"),(f'"{username}" "{domain}"',"Username+Domain"),
           (f'"{email}" site:linkedin.com',"LinkedIn"),(f'"{email}" filetype:pdf',"PDFs")]
    dork_urls=[]
    for dork,purpose in dorks:
        enc=urllib.parse.quote(dork); url=f"https://google.com/search?q={enc}"
        console.print(f"  [green]→[/green] [dim]{purpose}:[/dim] {url}"); dork_urls.append(url)

    open_choice=input("\n  Auto-open all dorks in browser? (y/n) > ").strip().lower()
    if open_choice=='y':
        auto_browser(dork_urls)
        console.print(f"[green]✓ {len(dork_urls)} dork tabs opened[/green]")

    # Auto domain IP
    console.print(f"\n[bold red][ AUTO DOMAIN IP LOOKUP ][/bold red]")
    try:
        d_ip=socket.gethostbyname(domain)
        r2=requests.get(f"https://ipinfo.io/{d_ip}/json",timeout=8); d2=r2.json()
        console.print(f"  [green]→ IP:[/green] {d_ip}  [green]ISP:[/green] {d2.get('org','N/A')}  [green]Country:[/green] {d2.get('country','N/A')}")
        # Auto open gravatar if found
        if results.get('gravatar'):
            console.print(f"\n[bold red][ AUTO OPENING GRAVATAR ][/bold red]")
            webbrowser.open(f"https://www.gravatar.com/{email_hash}",new=2)
            console.print(f"[green]✓ Gravatar profile opened[/green]")
    except: pass

    findings={"Email Analysis":[("Email",email),("Username",username),("Domain",domain),
              ("Disposable",str(results.get('disposable','No'))),("SMTP Verified",str(smtp_verified))],
              "Found Platforms":[(n,u) for n,u in found_plats],
              "Links":[("HIBP",f"https://haveibeenpwned.com/account/{email}"),
                       ("Gravatar",f"https://www.gravatar.com/avatar/{email_hash}"),
                       ("Google",f"https://google.com/search?q=%22{urllib.parse.quote(email)}%22")]}
    save_result(email,"Email OSINT",results)
    generate_pdf("Email OSINT",email,findings)

# ══════════════════════════════════════════════════════════════════
#  MODULE 4 — PHONE OSINT (ULTRA)
# ══════════════════════════════════════════════════════════════════
def phone_osint(phone):
    console.print(f"\n[bold red][ PHONE OSINT ][/bold red] Target: [white]{phone}[/white]\n")
    results={}; findings={}
    clean=re.sub(r'[\s\-\(\)\+]','',phone)
    console.print(f"[green]✓ Cleaned: +{clean}[/green]\n")
    t=mk_table("Check","Result")

    # Carrier lookup from our DB
    carrier="Unknown"; country="Unknown"; region="Unknown"; number_type="Unknown"
    if os.path.exists("databases/phone_prefixes.db"):
        conn=sqlite3.connect("databases/phone_prefixes.db"); c=conn.cursor()
        for plen in [6,5,4,3,2,1]:
            prefix=clean[:plen]
            c.execute("SELECT * FROM prefixes WHERE prefix=? ORDER BY LENGTH(prefix) DESC LIMIT 1",(prefix,))
            row=c.fetchone()
            if row:
                country=row[2]; carrier=row[4]; region=row[5]; number_type=row[6]
                t.add_row("Country",f"[green]{country}[/green]"); results['country']=country
                t.add_row("Carrier",f"[bold green]{carrier}[/bold green]"); results['carrier']=carrier
                t.add_row("Region/Circle",f"[green]{region}[/green]"); results['region']=region
                t.add_row("Number Type",f"[green]{number_type}[/green]"); results['type']=number_type
                break
        conn.close()
    else:
        # Fallback country detection
        cc_map={"91":"India","1":"USA/Canada","44":"UK","49":"Germany","61":"Australia",
                "86":"China","7":"Russia","33":"France","39":"Italy","81":"Japan","82":"South Korea"}
        for code,c_name in cc_map.items():
            if clean.startswith(code): country=c_name; t.add_row("Country",f"[green]{country}[/green]"); break

    t.add_row("Number Length",f"[white]{len(clean)} digits[/white]")
    t.add_row("Format E.164",f"[white]+{clean}[/white]")

    # WhatsApp check
    try:
        wa_r=requests.get(f"https://wa.me/{clean}",headers=HEADERS,timeout=8,allow_redirects=True)
        if wa_r.status_code==200 and "send" in wa_r.url:
            t.add_row("WhatsApp","[green]ACCOUNT EXISTS[/green]")
            results['whatsapp']="Active"
        else:
            t.add_row("WhatsApp",f"[green]https://wa.me/{clean}[/green]")
    except: t.add_row("WhatsApp",f"[green]https://wa.me/{clean}[/green]")

    t.add_row("Telegram",f"[green]https://t.me/+{clean}[/green]")
    t.add_row("Truecaller",f"[green]https://www.truecaller.com/search/in/{clean}[/green]")

    console.print(t)

    # IP Hunt from phone
    console.print(f"\n[bold red][ IP INTELLIGENCE FROM PHONE ][/bold red]")
    ip_results=get_ip_from_phone(phone)

    # Auto Google dorks
    console.print(f"\n[bold red][ AUTO GOOGLE DORKS ][/bold red]")
    dorks=[(f'"{phone}"',"Direct"),(f'"{clean}"',"Clean format"),
           (f'"{phone}" name',"Find owner"),(f'"{phone}" site:truecaller.com',"Truecaller"),
           (f'"{phone}" email',"Linked email"),(f'"{phone}" site:linkedin.com',"LinkedIn"),
           (f'"{phone}" address',"Address"),(f'"{phone}" whatsapp',"WhatsApp")]
    dork_urls=[]
    for dork,purpose in dorks:
        enc=urllib.parse.quote(dork); url=f"https://google.com/search?q={enc}"
        console.print(f"  [green]→[/green] [dim]{purpose}:[/dim] {url}"); dork_urls.append(url)

    # Auto browser
    console.print(f"\n[bold red][ AUTO BROWSER ][/bold red]")
    auto_urls=[
        f"https://www.truecaller.com/search/in/{clean}",
        f"https://wa.me/{clean}",
        f"https://t.me/+{clean}",
    ]
    console.print(f"[dim]Auto-opening Truecaller, WhatsApp, Telegram...[/dim]")
    auto_browser(auto_urls)
    console.print(f"[green]✓ {len(auto_urls)} tabs opened automatically[/green]")

    open_dorks=input("\n  Also open all Google dorks in browser? (y/n) > ").strip().lower()
    if open_dorks=='y':
        auto_browser(dork_urls)
        console.print(f"[green]✓ {len(dork_urls)} dork tabs opened[/green]")

    findings={"Phone Analysis":[("Number",phone),("Cleaned",f"+{clean}"),("Country",country),
              ("Carrier",carrier),("Region",region),("Type",number_type)],
              "Auto Links":[("WhatsApp",f"https://wa.me/{clean}"),("Telegram",f"https://t.me/+{clean}"),
                            ("Truecaller",f"https://www.truecaller.com/search/in/{clean}")]}
    save_result(phone,"Phone OSINT",results)
    generate_pdf("Phone OSINT",phone,findings)

# ══════════════════════════════════════════════════════════════════
#  MODULE 5 — DOMAIN RECON
# ══════════════════════════════════════════════════════════════════
def domain_recon(domain):
    console.print(f"\n[bold red][ DOMAIN RECON ][/bold red] Target: [white]{domain}[/white]\n")
    findings={}; results={}
    try:
        ip=socket.gethostbyname(domain)
        console.print(f"[green]✓ Resolves: {ip}[/green]\n"); results['ip']=ip
    except: console.print(f"[red]✗ Cannot resolve[/red]"); return
    console.print(f"[bold red][ SECURITY HEADERS ][/bold red]")
    sec_headers=["Strict-Transport-Security","Content-Security-Policy","X-Frame-Options",
                 "X-Content-Type-Options","X-XSS-Protection","Referrer-Policy",
                 "Permissions-Policy","Server","X-Powered-By"]
    ht=mk_table("Header","Status"); hf=[]
    try:
        import urllib3; urllib3.disable_warnings()
        r=requests.get(f"https://{domain}",timeout=10,headers=HEADERS,verify=False)
        for h in sec_headers:
            val=r.headers.get(h)
            if h in ["Server","X-Powered-By"]:
                status=f"EXPOSED: {val}" if val else "HIDDEN"
                ht.add_row(h,f"[yellow]{status}[/yellow]")
            else:
                status="PRESENT" if val else "MISSING"
                ht.add_row(h,f"[green]{status}[/green]" if val else f"[red]{status}[/red]")
            hf.append((h,status))
    except:
        try:
            r=requests.get(f"http://{domain}",timeout=10,headers=HEADERS)
            for h in sec_headers:
                val=r.headers.get(h); status="PRESENT" if val else "MISSING"
                ht.add_row(h,f"[green]{status}[/green]" if val else f"[red]{status}[/red]"); hf.append((h,status))
        except: pass
    console.print(ht); findings["Security Headers"]=hf
    console.print(f"\n[bold red][ SSL CERTIFICATE ][/bold red]")
    try:
        ctx=ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(),server_hostname=domain) as s:
            s.settimeout(8); s.connect((domain,443)); cert=s.getpeercert()
        subject=dict(x[0] for x in cert.get('subject',[])); issuer=dict(x[0] for x in cert.get('issuer',[]))
        sf=[("Common Name",subject.get('commonName','N/A')),("Issuer",issuer.get('organizationName','N/A')),("Valid Until",cert.get('notAfter','N/A'))]
        st2=mk_table()
        for k,v in sf: st2.add_row(k,str(v))
        console.print(st2); findings["SSL Certificate"]=sf
    except Exception as e: console.print(f"[red]✗ SSL: {e}[/red]")
    console.print(f"\n[bold red][ SUBDOMAIN ENUMERATION ][/bold red]")
    # Load wordlist from file if available
    if os.path.exists("databases/subdomains.txt"):
        with open("databases/subdomains.txt") as f: subs=[l.strip() for l in f if l.strip()]
        console.print(f"[green]✓ Loaded {len(subs)} subdomains from wordlist[/green]")
    else:
        subs=["www","mail","ftp","admin","api","dev","staging","test","portal","vpn","remote",
              "cdn","blog","shop","app","m","mobile","webmail","smtp","ns1","ns2","mx","cloud",
              "server","login","secure","dashboard","beta","old","new","static","assets","media",
              "git","jenkins","jira","wiki","docs","help","support","status","db","backup"]
    subt=Table(show_header=True,header_style="bold red")
    subt.add_column("Subdomain",style="white",width=35); subt.add_column("IP",style="green"); subt.add_column("Status",width=12)
    found_subs=[]; lock=threading.Lock()
    def check_sub(sub):
        full=f"{sub}.{domain}"
        try:
            ip2=socket.gethostbyname(full)
            with lock: found_subs.append((full,ip2)); subt.add_row(full,ip2,"[bold green]FOUND[/bold green]")
        except:
            with lock: subt.add_row(full,"-","[red]NOT FOUND[/red]")
    with ThreadPoolExecutor(max_workers=25) as ex:
        for sub in subs[:50]: ex.submit(check_sub,sub)  # scan first 50 quickly
    console.print(subt); console.print(f"\n[green]✓ {len(found_subs)} subdomain(s)[/green]")
    findings["Subdomains"]=[(s,i) for s,i in found_subs]
    try:
        wb=requests.get(f"http://archive.org/wayback/available?url={domain}",timeout=8).json()
        snap=wb.get("archived_snapshots",{}).get("closest",{})
        if snap.get("available"):
            console.print(f"\n[green]✓ Wayback: {snap.get('timestamp')} → {snap.get('url')}[/green]")
            findings["Wayback"]=[("Snapshot",snap.get('timestamp','')),("URL",snap.get('url',''))]
    except: pass
    # Auto open threat intel
    threat_urls=[f"https://www.virustotal.com/gui/domain/{domain}",f"https://crt.sh/?q={domain}"]
    open_choice=input("\n  Auto-open VirusTotal + crt.sh? (y/n) > ").strip().lower()
    if open_choice=='y': auto_browser(threat_urls); console.print(f"[green]✓ Tabs opened[/green]")
    findings["Threat Intel"]=[(u.split('/')[2],u) for u in threat_urls]
    save_result(domain,"Domain Recon",results)
    generate_pdf("Domain Recon",domain,findings)

# ══════════════════════════════════════════════════════════════════
#  MODULE 6 — PHOTO OSINT (AUTO BROWSER)
# ══════════════════════════════════════════════════════════════════
def photo_osint(image_path):
    image_path=image_path.strip('"').strip("'")
    console.print(f"\n[bold red][ PHOTO OSINT ][/bold red] File: [white]{image_path}[/white]\n")
    if not os.path.exists(image_path):
        console.print(f"[red]✗ File not found[/red]"); return
    findings={}; results={}
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS,GPSTAGS
    except:
        os.system("py -m pip install Pillow -q")
        from PIL import Image
        from PIL.ExifTags import TAGS,GPSTAGS
    t=mk_table()
    try:
        img=Image.open(image_path)
        basic=[("File Name",os.path.basename(image_path)),("Format",str(img.format)),
               ("Mode",str(img.mode)),("Dimensions",f"{img.size[0]} x {img.size[1]} px"),
               ("File Size",f"{os.path.getsize(image_path)/1024:.1f} KB"),
               ("Megapixels",f"{(img.size[0]*img.size[1])/1000000:.2f} MP")]
        for k,v in basic: t.add_row(k,str(v)); results[k]=str(v)
        with open(image_path,'rb') as f: md5=hashlib.md5(f.read()).hexdigest()
        t.add_row("MD5 Hash",md5); results['md5']=md5
        exif_data=img._getexif(); gps_info={}; exif_findings=[]; maps_url=None
        if exif_data:
            console.print("[green]✓ EXIF data found![/green]")
            for tag_id,value in exif_data.items():
                tag=TAGS.get(tag_id,tag_id)
                if tag=="GPSInfo":
                    for gps_id in value:
                        gps_tag=GPSTAGS.get(gps_id,gps_id); gps_info[gps_tag]=value[gps_id]
                elif tag in ["DateTime","DateTimeOriginal","Make","Model","Software","Artist",
                             "Copyright","LensModel","Flash","ISOSpeedRatings","FocalLength"]:
                    t.add_row(str(tag),str(value)[:60]); exif_findings.append((str(tag),str(value)[:60]))
            if gps_info:
                console.print("\n[bold red][ GPS COORDINATES FOUND! ][/bold red]")
                try:
                    def dms(d,ref):
                        dd=float(d[0])+float(d[1])/60+float(d[2])/3600
                        if ref in ['S','W']: dd=-dd
                        return dd
                    lat=dms(gps_info['GPSLatitude'],gps_info['GPSLatitudeRef'])
                    lon=dms(gps_info['GPSLongitude'],gps_info['GPSLongitudeRef'])
                    maps_url=f"https://maps.google.com/?q={lat},{lon}"
                    t.add_row("GPS Lat",f"[bold green]{lat:.6f}[/bold green]")
                    t.add_row("GPS Lon",f"[bold green]{lon:.6f}[/bold green]")
                    t.add_row("Google Maps",f"[bold green]{maps_url}[/bold green]")
                    exif_findings+=[(("GPS Lat",str(lat))),("GPS Lon",str(lon)),("Maps",maps_url)]
                    console.print(f"  [green]→ {maps_url}[/green]")
                    # AUTO OPEN GPS IN MAPS
                    console.print(f"\n[bold red][ AUTO OPENING GPS LOCATION IN MAPS ][/bold red]")
                    webbrowser.open(maps_url,new=2)
                    console.print(f"[green]✓ Google Maps opened with GPS coordinates![/green]")
                except: pass
            else: t.add_row("GPS","[red]NOT PRESENT (stripped by app)[/red]")
        else: t.add_row("EXIF","[yellow]NOT PRESENT[/yellow]")
        console.print(t)

        # AUTO REVERSE IMAGE SEARCH — opens browser automatically
        console.print(f"\n[bold red][ AUTO REVERSE IMAGE SEARCH ][/bold red]")
        console.print(f"[dim]Opening all reverse image search engines automatically...[/dim]")

        # Copy file path to clipboard automatically
        try:
            abs_path=os.path.abspath(image_path)
            subprocess.run(['clip'],input=abs_path.encode(),check=True,capture_output=True)
            console.print(f"[green]✓ Image path copied to clipboard — just paste into each tab![/green]")
        except:
            console.print(f"[dim]Path: {os.path.abspath(image_path)}[/dim]")

        reverse_urls=[
            "https://lens.google.com",
            "https://yandex.com/images",
            "https://tineye.com",
            "https://www.bing.com/visualsearch",
            "https://pimeyes.com",
            "https://facecheck.id",
        ]

        for url in reverse_urls:
            console.print(f"  [green]→[/green] {url}")

        auto_browser(reverse_urls)
        console.print(f"\n[green]✓ {len(reverse_urls)} reverse image search tabs opened![/green]")
        console.print(f"[yellow]→ Image path is in your clipboard — just paste (Ctrl+V) in each tab[/yellow]")

        console.print(f"\n[bold red]MD5:[/bold red] {md5}")
        console.print(f"[dim]Search MD5 for duplicate detection:[/dim] https://google.com/search?q={md5}")
        webbrowser.open(f"https://google.com/search?q={md5}",new=2)

        findings={"Basic Info":basic+[("MD5",md5)],"EXIF Data":exif_findings if exif_findings else [("EXIF","Not present")],
                  "Reverse Search":[(u.split('/')[2],u) for u in reverse_urls]}
    except Exception as e: console.print(f"[red]✗ {e}[/red]")
    save_result(image_path,"Photo OSINT",results)
    generate_pdf("Photo OSINT",os.path.basename(image_path),findings)

# ══════════════════════════════════════════════════════════════════
#  MODULE 7 — PERSON SEARCH
# ══════════════════════════════════════════════════════════════════
def person_search(name,location=""):
    console.print(f"\n[bold red][ PERSON SEARCH ][/bold red] Target: [white]{name}[/white]\n")
    findings={}
    dorks=[(f'"{name}"',"General"),(f'"{name}" site:linkedin.com',"LinkedIn"),
           (f'"{name}" site:facebook.com',"Facebook"),(f'"{name}" site:twitter.com',"Twitter"),
           (f'"{name}" email',"Email"),(f'"{name}" phone',"Phone"),
           (f'"{name}" address',"Address"),(f'"{name}" filetype:pdf',"PDF docs"),
           (f'"{name}" resume OR cv',"Resume"),(f'"{name}" password OR leaked',"Leaks"),
           (f'"{name}" "{location}"' if location else f'"{name}" india',"Location"),
           (f'"{name}" site:github.com',"GitHub")]
    dork_findings=[]; dork_urls=[]
    for dork,purpose in dorks:
        enc=urllib.parse.quote(dork); url=f"https://google.com/search?q={enc}"
        console.print(f"  [green]→[/green] [dim]{purpose}:[/dim] {url}")
        dork_findings.append((purpose,url)); dork_urls.append(url)
    findings["Google Dorks"]=dork_findings
    parts=name.lower().split()
    if len(parts)>=2:
        first,last=parts[0],parts[-1]
        variations=[f"{first}{last}",f"{first}.{last}",f"{first}_{last}",f"{last}{first}",
                    f"{first[0]}{last}",f"{first}{last[0]}",f"{first}",f"{last}",f"{first}{last}123"]
        console.print(f"\n[bold red][ USERNAME VARIATIONS ][/bold red]")
        var_f=[]
        for v in variations:
            console.print(f"  [green]→[/green] {v}"); var_f.append((v,f"https://google.com/search?q=%22{v}%22"))
        findings["Username Variations"]=var_f
    enc_name=urllib.parse.quote(name)
    findings["OSINT Tools"]=[("Pipl",f"https://pipl.com/search/?q={enc_name}"),
        ("Spokeo",f"https://www.spokeo.com/{enc_name}"),
        ("Whitepages",f"https://www.whitepages.com/name/{enc_name}")]
    open_choice=input("\n  Auto-open all dorks in browser? (y/n) > ").strip().lower()
    if open_choice=='y':
        auto_browser(dork_urls); console.print(f"[green]✓ {len(dork_urls)} tabs opened[/green]")
    save_result(name,"Person Search",{"name":name})
    generate_pdf("Person Search",name,findings)

# ══════════════════════════════════════════════════════════════════
#  MODULE 8 — DEEP SEARCH
# ══════════════════════════════════════════════════════════════════
def deep_search(query):
    console.print(f"\n[bold red][ DEEP SEARCH ][/bold red] Query: [white]{query}[/white]\n")
    console.print(f"[dim]Auto-detecting and running all relevant modules...[/dim]\n")
    if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',query):
        console.print(f"[green]✓ EMAIL detected — running Email + Username + Domain[/green]"); console.print(Rule(style="red"))
        email_osint(query)
        username=query.split('@')[0]; domain=query.split('@')[1]
        console.print(Rule(style="red")); console.print(f"[bold red]Auto → Username Hunt: {username}[/bold red]")
        username_hunt(username)
        console.print(Rule(style="red")); console.print(f"[bold red]Auto → Domain Recon: {domain}[/bold red]")
        domain_recon(domain)
    elif re.match(r'^\+?[\d\s\-\(\)]{7,15}$',query):
        console.print(f"[green]✓ PHONE detected[/green]"); console.print(Rule(style="red"))
        phone_osint(query)
    elif re.match(r'^(\d{1,3}\.){3}\d{1,3}$',query):
        console.print(f"[green]✓ IP detected[/green]"); console.print(Rule(style="red"))
        ip_intel(query)
    elif re.match(r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z]{2,})+$',query):
        console.print(f"[green]✓ DOMAIN detected[/green]"); console.print(Rule(style="red"))
        ip_intel(query); console.print(Rule(style="red")); domain_recon(query)
    else:
        console.print(f"[green]✓ USERNAME/NAME detected[/green]"); console.print(Rule(style="red"))
        username_hunt(query); console.print(Rule(style="red")); person_search(query)

# ══════════════════════════════════════════════════════════════════
#  MAIN MENU
# ══════════════════════════════════════════════════════════════════
def main():
    banner(); init_db(); init_credits_db()          
    while True:
        console.print(Panel(
            "[bold red][1][/bold red] IP Intelligence       [dim]— Geo, ports, ISP + auto Maps[/dim]\n"
            "[bold red][2][/bold red] Username Hunt         [dim]— 200+ platforms + auto browser[/dim]\n"
            "[bold red][3][/bold red] Email OSINT           [dim]— SMTP verify, breach, auto dorks[/dim]\n"
            "[bold red][4][/bold red] Phone OSINT           [dim]— Carrier DB + IP hunt + auto tabs[/dim]\n"
            "[bold red][5][/bold red] Domain Recon          [dim]— Headers, SSL, subdomains[/dim]\n"
            "[bold red][6][/bold red] Photo OSINT           [dim]— EXIF, GPS auto Maps, auto search[/dim]\n"
            "[bold red][7][/bold red] Person Search         [dim]— Auto dorks + browser[/dim]\n"
            "[bold red][8][/bold red] Deep Search           [dim]— ONE input → ALL modules auto[/dim]\n"
            "[bold red][9][/bold red] Scan History\n"
            "[bold red][10][/bold red] GhostSnare           [dim]— IP Capture + Device Intel[/dim]\n"
            "[bold red][11][/bold red] Credits & Payment\n"
            "[bold red][0][/bold red] Exit",
            title="[bold red]  PHANTOMTRACE v4.0  —  THE BEAST  |  by Shanx  [/bold red]",
            border_style="red",padding=(1,4)
        ))
        choice=input("\n  PhantomTrace > ").strip()
        if   choice=="1":
            t=input("  IP or Domain > ").strip()
            if check_and_spend(2,"IP Intelligence"): ip_intel(t)
        elif choice=="2":
            u=input("  Username > ").strip()
            if check_and_spend(1,"Username Hunt"): username_hunt(u)
        elif choice=="3":
            e=input("  Email > ").strip()
            if check_and_spend(2,"Email OSINT"): email_osint(e)
        elif choice=="4":
            p=input("  Phone > ").strip()
            if check_and_spend(3,"Phone OSINT"): phone_osint(p)
        elif choice=="5":
            d=input("  Domain > ").strip()
            if check_and_spend(2,"Domain Recon"): domain_recon(d)
        elif choice=="6":
            f=input("  Image path > ").strip()
            if check_and_spend(5,"Photo OSINT"): photo_osint(f)
        elif choice=="7":
            n=input("  Full Name > ").strip()
            l=input("  Location (Enter to skip) > ").strip()
            if check_and_spend(1,"Person Search"): person_search(n,l)
        elif choice=="8":
            q=input("  Enter anything > ").strip()
            if check_and_spend(3,"Deep Search"): deep_search(q)
        elif choice=="9": view_history()
        elif choice=="10":
            if check_and_spend(5,"GhostSnare"):
               from ghostsnare import ghostsnare_menu
               ghostsnare_menu()
        elif choice=="11": show_credits_info()
        elif choice=="0": console.print("\n[bold red]Leave no trace.[/bold red]\n"); break
        else: console.print("[red]Invalid. Choose 0-9.[/red]")
        input("\n  [ Press Enter to continue ]")

if __name__=="__main__":
    main()
