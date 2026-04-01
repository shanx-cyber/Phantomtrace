"""
PhantomTrace — Email Intelligence Engine
Direct SMTP verification + disposable detection — NO API
by Shanx
"""

import socket
import sqlite3
import os
import re
import smtplib

DB_PATH = "databases/disposable.db"

# ══════════════════════════════════════════════════════════════════
#  BUILD DISPOSABLE EMAIL DATABASE
# ══════════════════════════════════════════════════════════════════
def build_disposable_db():
    os.makedirs("databases", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS disposable (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        domain TEXT UNIQUE,
        type TEXT
    )''')
    conn.commit()

    disposable_domains = [
        # Temp mail services
        ("mailinator.com","temp"),("guerrillamail.com","temp"),("tempmail.com","temp"),
        ("throwaway.email","temp"),("sharklasers.com","temp"),("guerrillamailblock.com","temp"),
        ("grr.la","temp"),("guerrillamail.info","temp"),("guerrillamail.biz","temp"),
        ("guerrillamail.de","temp"),("guerrillamail.net","temp"),("guerrillamail.org","temp"),
        ("spam4.me","temp"),("yopmail.com","temp"),("yopmail.fr","temp"),
        ("cool.fr.nf","temp"),("jetable.fr.nf","temp"),("nospam.ze.tc","temp"),
        ("nomail.xl.cx","temp"),("mega.zik.dj","temp"),("speed.1s.fr","temp"),
        ("courriel.fr.nf","temp"),("moncourrier.fr.nf","temp"),("monemail.fr.nf","temp"),
        ("monmail.fr.nf","temp"),("10minutemail.com","temp"),("10minutemail.net","temp"),
        ("10minutemail.org","temp"),("10minutemail.co.uk","temp"),("10minutemail.de","temp"),
        ("trashmail.com","temp"),("trashmail.me","temp"),("trashmail.at","temp"),
        ("trashmail.io","temp"),("trashmail.net","temp"),("trashmail.org","temp"),
        ("fakeinbox.com","temp"),("mailnull.com","temp"),("maildrop.cc","temp"),
        ("mailnesia.com","temp"),("mailscrap.com","temp"),("mailsiphon.com","temp"),
        ("mailslapping.com","temp"),("mailzilla.org","temp"),("meltmail.com","temp"),
        ("momentaryemail.com","temp"),("mt2014.com","temp"),("mx0.wwwnew.eu","temp"),
        ("mytrashmail.com","temp"),("nobulk.com","temp"),("noclickemail.com","temp"),
        ("nogmailspam.info","temp"),("nomail.pw","temp"),("nomail.xl.cx","temp"),
        ("nomail2me.com","temp"),("nospamfor.us","temp"),("nospammail.net","temp"),
        ("notmailinator.com","temp"),("nwldx.com","temp"),("objectmail.com","temp"),
        ("obobbo.com","temp"),("odnorazovoe.ru","temp"),("oneoffmail.com","temp"),
        ("onewaymail.com","temp"),("online.ms","temp"),("otherinbox.com","temp"),
        ("owlpic.com","temp"),("pancakemail.com","temp"),("pookmail.com","temp"),
        ("proxymail.eu","temp"),("putthisinyourspamdatabase.com","temp"),
        ("qq.com","temp"),("rtrtr.com","temp"),("s0ny.net","temp"),
        ("safe-mail.net","temp"),("saynotospams.com","temp"),("selfdestructingmail.com","temp"),
        ("sendspamhere.com","temp"),("sharklasers.com","temp"),("shiftmail.com","temp"),
        ("shortmail.net","temp"),("sibmail.com","temp"),("sneakemail.com","temp"),
        ("snkmail.com","temp"),("sofort-mail.de","temp"),("sogetthis.com","temp"),
        ("soodonims.com","temp"),("spam.la","temp"),("spam.su","temp"),
        ("spamavert.com","temp"),("spambob.com","temp"),("spambob.net","temp"),
        ("spambob.org","temp"),("spambox.info","temp"),("spambox.irishspringrealty.com","temp"),
        ("spambox.us","temp"),("spamcannon.com","temp"),("spamcannon.net","temp"),
        ("spamcero.com","temp"),("spamcon.org","temp"),("spamcorptastic.com","temp"),
        ("spamcowboy.com","temp"),("spamcowboy.net","temp"),("spamcowboy.org","temp"),
        ("spamday.com","temp"),("spamdecoy.net","temp"),("spamex.com","temp"),
        ("spamfree24.org","temp"),("spamgoes.in","temp"),("spamgourmet.com","temp"),
        ("spamgourmet.net","temp"),("spamgourmet.org","temp"),("spamherelots.com","temp"),
        ("spamherelots.net","temp"),("spamherelots.org","temp"),("spamhole.com","temp"),
        ("spamify.com","temp"),("spaminator.de","temp"),("spamkill.info","temp"),
        ("spaml.com","temp"),("spaml.de","temp"),("spammotel.com","temp"),
        ("spamoff.de","temp"),("spamslicer.com","temp"),("spamspot.com","temp"),
        ("spamthis.co.uk","temp"),("spamthisplease.com","temp"),("spamtrail.com","temp"),
        ("spamtrap.ro","temp"),("spamtroll.net","temp"),("spamwaste.com","temp"),
        ("spamzy.com","temp"),("spoofmail.de","temp"),("squizzy.net","temp"),
        ("stuffmail.de","temp"),("super-auswahl.de","temp"),("supergreatmail.com","temp"),
        ("suremail.info","temp"),("sweetpotato.nl","temp"),("swift-mail.com","temp"),
        ("tempe-mail.com","temp"),("tempemail.biz","temp"),("tempemail.co.za","temp"),
        ("tempemail.com","temp"),("tempemail.net","temp"),("tempinbox.co.uk","temp"),
        ("tempinbox.com","temp"),("tempmail.eu","temp"),("tempmail.it","temp"),
        ("tempmail.net","temp"),("tempmail.us","temp"),("tempr.email","temp"),
        ("tempsky.com","temp"),("tepm.fr","temp"),("thankyou2010.com","temp"),
        ("thisisnotmyrealemail.com","temp"),("throam.com","temp"),("throwam.com","temp"),
        ("throwam.com","temp"),("tilien.com","temp"),("tmailinator.com","temp"),
        ("toomail.biz","temp"),("topranklist.de","temp"),("tradermail.info","temp"),
        ("trash-mail.at","temp"),("trash-mail.com","temp"),("trash-mail.de","temp"),
        ("trash-mail.ga","temp"),("trash-mail.io","temp"),("trash-mail.net","temp"),
        ("trash-me.com","temp"),("trash2009.com","temp"),("trash2010.com","temp"),
        ("trash2011.com","temp"),("trashemail.de","temp"),("trashimail.de","temp"),
        ("trayna.com","temp"),("trbvm.com","temp"),("trillianpro.com","temp"),
        ("tryalert.com","temp"),("turual.com","temp"),("twinmail.de","temp"),
        ("tyldd.com","temp"),("uggsrock.com","temp"),("upliftnow.com","temp"),
        ("uplipht.com","temp"),("uroid.com","temp"),("username.e4ward.com","temp"),
        ("venompen.com","temp"),("veryrealemail.com","temp"),("vidchart.com","temp"),
        ("viditag.com","temp"),("viewcastmedia.com","temp"),("viewcastmedia.net","temp"),
        ("viewcastmedia.org","temp"),("vomoto.com","temp"),("vubby.com","temp"),
        ("walala.org","temp"),("wasteland.raptors.dk","temp"),("webemail.me","temp"),
        ("webm4il.info","temp"),("wegwerfemail.de","temp"),("wegwerfmail.de","temp"),
        ("wegwerfmail.net","temp"),("wegwerfmail.org","temp"),("wetrainbayarea.com","temp"),
        ("wetrainbayarea.org","temp"),("whyspam.me","temp"),("wickmail.net","temp"),
        ("wilemail.com","temp"),("willhackforfood.biz","temp"),("willselfdestruct.com","temp"),
        ("winemaven.info","temp"),("wronghead.com","temp"),("wuzupmail.net","temp"),
        ("www.e4ward.com","temp"),("www.gishpuppy.com","temp"),("www.mailinator.com","temp"),
        ("wwwnew.eu","temp"),("xagloo.com","temp"),("xemaps.com","temp"),
        ("xents.com","temp"),("xmaily.com","temp"),("xoxy.net","temp"),
        ("xzsok.com","temp"),("yapped.net","temp"),("yeah.net","temp"),
        ("yep.it","temp"),("yogamaven.com","temp"),("yomail.info","temp"),
        ("yopmail.pp.ua","temp"),("youmailr.com","temp"),("ypmail.webarnak.fr.eu.org","temp"),
        ("yuurok.com","temp"),("z1p.biz","temp"),("za.com","temp"),
        ("zehnminuten.de","temp"),("zehnminutenmail.de","temp"),("zetmail.com","temp"),
        ("zippymail.info","temp"),("zoemail.net","temp"),("zoemail.org","temp"),
        ("zomg.info","temp"),("zuvio.com","temp"),("zwallet.com","temp"),
    ]

    c.executemany("INSERT OR IGNORE INTO disposable(domain,type) VALUES(?,?)", disposable_domains)
    conn.commit()
    count = c.execute("SELECT COUNT(*) FROM disposable").fetchone()[0]
    conn.close()
    print(f"✓ Disposable email database built: {count} domains")
    return count

# ══════════════════════════════════════════════════════════════════
#  SMTP VERIFICATION — FROM SCRATCH
# ══════════════════════════════════════════════════════════════════
def smtp_verify(email):
    """
    Verify email existence via direct SMTP handshake.
    No API. No external service. Pure socket connection.
    """
    results = {
        "email": email,
        "syntax_valid": False,
        "domain_exists": False,
        "mx_found": False,
        "smtp_connectable": False,
        "mailbox_exists": False,
        "is_disposable": False,
        "smtp_banner": "",
        "mx_server": "",
    }

    # Syntax check
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return results
    results["syntax_valid"] = True

    domain = email.split('@')[1]
    username = email.split('@')[0]

    # Check disposable
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM disposable WHERE domain=?", (domain,))
        if c.fetchone():
            results["is_disposable"] = True
        conn.close()

    # Domain resolution
    try:
        ip = socket.gethostbyname(domain)
        results["domain_exists"] = True
        results["domain_ip"] = ip
    except:
        return results

    # MX lookup via nslookup
    mx_ip = None
    try:
        import subprocess
        output = subprocess.check_output(
            f"nslookup -type=MX {domain}",
            shell=True, stderr=subprocess.DEVNULL, timeout=8
        ).decode()

        lines = output.split('\n')
        for line in lines:
            if 'mail exchanger' in line.lower() or 'MX preference' in line.lower():
                results["mx_found"] = True
                # Extract MX hostname
                parts = line.split()
                for part in parts:
                    if '.' in part and not part.startswith('MX') and not part[0].isdigit():
                        mx_host = part.rstrip('.')
                        try:
                            mx_ip = socket.gethostbyname(mx_host)
                            results["mx_server"] = mx_host
                            break
                        except:
                            pass
                break

        if not mx_ip:
            mx_ip = ip  # fallback to domain IP
            results["mx_found"] = True

    except:
        mx_ip = ip
        results["mx_found"] = True

    # SMTP connection
    for port in [25, 587, 465]:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(8)
            r = s.connect_ex((mx_ip, port))
            if r == 0:
                results["smtp_connectable"] = True
                results["smtp_port"] = port
                # Get banner
                try:
                    banner = s.recv(1024).decode(errors='ignore').strip()
                    results["smtp_banner"] = banner[:100]
                except:
                    pass
                s.close()

                # SMTP VRFY / RCPT TO verification
                try:
                    smtp = smtplib.SMTP(timeout=10)
                    smtp.connect(mx_ip, port)
                    smtp.helo("phantomtrace.local")

                    # Try VRFY (usually disabled but worth trying)
                    try:
                        code, msg = smtp.verify(email)
                        if code == 250:
                            results["mailbox_exists"] = True
                    except:
                        pass

                    # RCPT TO method (more reliable)
                    try:
                        smtp.mail("verify@phantomtrace.local")
                        code, msg = smtp.rcpt(email)
                        if code == 250:
                            results["mailbox_exists"] = True
                        elif code == 550:
                            results["mailbox_exists"] = False
                        else:
                            results["mailbox_exists"] = None  # Unknown
                    except:
                        results["mailbox_exists"] = None

                    smtp.quit()
                except:
                    results["mailbox_exists"] = None

                break
            s.close()
        except:
            pass

    return results


# ══════════════════════════════════════════════════════════════════
#  PHONE INTELLIGENCE — FROM SCRATCH
# ══════════════════════════════════════════════════════════════════
def phone_lookup(phone):
    """
    Full phone intelligence from our own database.
    No API. Pure local lookup.
    """
    import re
    clean = re.sub(r'[\s\-\(\)\+]', '', phone)

    results = {
        "original": phone,
        "cleaned": clean,
        "country": "Unknown",
        "country_code": "Unknown",
        "carrier": "Unknown",
        "region": "Unknown",
        "type": "Unknown",
        "length": len(clean),
        "valid": False,
    }

    if not os.path.exists(DB_PATH.replace("disposable", "phone_prefixes")):
        return results

    conn = sqlite3.connect("databases/phone_prefixes.db")
    c = conn.cursor()

    # Try longest prefix first (most specific)
    for prefix_len in [6, 5, 4, 3, 2, 1]:
        prefix = clean[:prefix_len]
        c.execute("SELECT * FROM prefixes WHERE prefix=? ORDER BY LENGTH(prefix) DESC LIMIT 1", (prefix,))
        row = c.fetchone()
        if row:
            results["country_code"] = row[1]
            results["country"]      = row[2]
            results["carrier"]      = row[4]
            results["region"]       = row[5]
            results["type"]         = row[6]
            results["valid"]        = True
            break

    conn.close()
    return results


if __name__ == "__main__":
    print("Building databases...")
    build_disposable_db()
    print("\nTesting SMTP verify...")
    r = smtp_verify("test@gmail.com")
    for k, v in r.items():
        print(f"  {k}: {v}")
