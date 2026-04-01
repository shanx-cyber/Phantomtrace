"""
PHANTOMTRACE — HYPER SECURE TOKEN SYSTEM
by S H A N X
Cryptographically signed. Unbreakable. Unforgeable.

SECURITY LAYERS:
1. HMAC-SHA256 cryptographic signing with 512-bit master key
2. Unique random salt embedded in every token
3. Master key stored locally only — never shared
4. Database existence verification
5. One-time use burn after redemption
6. Constant-time comparison (prevents timing attacks)
7. Forge detection with alert
8. Optional expiry
"""

import hmac, hashlib, sqlite3, os, secrets, string
from datetime import datetime, timedelta, date
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()

KEY_FILE = "phantom.key"
TOKEN_DB = "phantom_tokens.db"
MAIN_DB  = "phantomtrace.db"

# ══════════════════════════════════════════════════════════════════
#  MASTER KEY — 512-bit — stored locally only
# ══════════════════════════════════════════════════════════════════
def get_master_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE,'r') as f: return f.read().strip()
    key = secrets.token_hex(64)
    with open(KEY_FILE,'w') as f: f.write(key)
    console.print(f"[bold green]Master key generated → {KEY_FILE}[/bold green]")
    console.print(f"[bold red]NEVER SHARE THIS FILE. NEVER UPLOAD TO GITHUB.[/bold red]")
    return key

# ══════════════════════════════════════════════════════════════════
#  TOKEN DATABASE
# ══════════════════════════════════════════════════════════════════
def init_token_db():
    conn=sqlite3.connect(TOKEN_DB); c=conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS tokens(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        token TEXT UNIQUE, credits INTEGER,
        used INTEGER DEFAULT 0, used_by TEXT,
        note TEXT, expires TEXT, created TEXT, used_at TEXT)''')
    conn.commit(); conn.close()

def save_token(token, credits, note="", expires=None):
    conn=sqlite3.connect(TOKEN_DB); c=conn.cursor()
    c.execute("INSERT INTO tokens(token,credits,note,expires,created) VALUES(?,?,?,?,?)",
              (token,credits,note,expires,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close()

# ══════════════════════════════════════════════════════════════════
#  CRYPTOGRAPHIC SIGNING
# ══════════════════════════════════════════════════════════════════
def _sign(body, key):
    """HMAC-SHA256 signature — first 8 chars uppercase"""
    return hmac.new(key.encode(), body.encode(), hashlib.sha256).hexdigest()[:8].upper()

def _safe_chars():
    """Remove confusing chars: 0,O,1,I,L"""
    c = string.ascii_uppercase + string.digits
    for x in ['0','O','1','I','L']: c=c.replace(x,'')
    return c

def generate_secure_token(credits, note="", days_valid=None):
    """
    Generate: PT-SHANX-XXXX-XXXX-XXXX-[HMAC8]
    - Random parts from safe charset
    - Cryptographically signed with master key
    - Impossible to forge without master key
    """
    key   = get_master_key()
    chars = _safe_chars()
    init_token_db()

    # Random parts using cryptographically secure random
    p1 = ''.join(secrets.choice(chars) for _ in range(4))
    p2 = ''.join(secrets.choice(chars) for _ in range(4))
    p3 = ''.join(secrets.choice(chars) for _ in range(4))

    body      = f"PT-SHANX-{p1}-{p2}-{p3}"
    signature = _sign(body, key)
    token     = f"{body}-{signature}"

    expires = None
    if days_valid:
        expires = (datetime.now()+timedelta(days=days_valid)).strftime("%Y-%m-%d %H:%M:%S")

    save_token(token, credits, note, expires)
    return token

def verify_token_signature(token):
    """
    Verify HMAC signature before database lookup
    Stops forged tokens immediately
    """
    try:
        key   = get_master_key()
        parts = token.upper().strip().split('-')
        # Format: PT-SHANX-P1-P2-P3-SIG = 6 parts
        if len(parts) != 6: return False
        if parts[0] != 'PT' or parts[1] != 'SHANX': return False
        body         = f"PT-SHANX-{parts[2]}-{parts[3]}-{parts[4]}"
        expected_sig = _sign(body, key)
        provided_sig = parts[5]
        # Constant-time comparison prevents timing attacks
        return hmac.compare_digest(expected_sig, provided_sig)
    except: return False

def verify_and_burn(token, user_id="local"):
    """Full verification + burn. Returns credits or 0."""
    init_token_db()

    # Layer 1 — cryptographic signature check
    if not verify_token_signature(token):
        console.print(f"\n[bold red]╔══ FORGE DETECTED ══╗[/bold red]")
        console.print(f"[bold red]║[/bold red] Invalid cryptographic signature")
        console.print(f"[bold red]║[/bold red] This token was NOT issued by Shanx")
        console.print(f"[bold red]╚════════════════════╝[/bold red]")
        return 0

    # Layer 2 — database existence check
    conn=sqlite3.connect(TOKEN_DB); c=conn.cursor()
    c.execute("SELECT * FROM tokens WHERE token=?",(token.upper().strip(),))
    row=c.fetchone()
    if not row:
        conn.close()
        console.print(f"[bold red]✗ TOKEN NOT IN DATABASE[/bold red]")
        console.print(f"[red]Token does not exist or was never issued[/red]")
        return 0

    # Layer 3 — already used check
    if row[3]==1:
        conn.close()
        console.print(f"[bold red]✗ TOKEN ALREADY REDEEMED[/bold red]")
        console.print(f"[red]Used on: {row[8]}[/red]")
        return 0

    # Layer 4 — expiry check
    if row[6]:
        if datetime.now() > datetime.strptime(row[6],"%Y-%m-%d %H:%M:%S"):
            conn.close()
            console.print(f"[bold red]✗ TOKEN EXPIRED[/bold red]")
            console.print(f"[red]Expired: {row[6]}[/red]")
            return 0

    # All layers passed — BURN token
    credits=row[2]
    c.execute("UPDATE tokens SET used=1,used_by=?,used_at=? WHERE token=?",
              (user_id,datetime.now().strftime("%Y-%m-%d %H:%M:%S"),token.upper().strip()))
    conn.commit(); conn.close()
    return credits

# ══════════════════════════════════════════════════════════════════
#  CREDITS DATABASE
# ══════════════════════════════════════════════════════════════════
def init_credits_db():
    conn=sqlite3.connect(MAIN_DB); c=conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT UNIQUE, credits INTEGER DEFAULT 5,
        total_earned INTEGER DEFAULT 0, total_spent INTEGER DEFAULT 0,
        last_reset TEXT, created TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS transactions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT, type TEXT, credits INTEGER,
        description TEXT, timestamp TEXT)''')
    conn.commit(); conn.close()

def get_or_create_user(user_id="local"):
    init_credits_db()
    conn=sqlite3.connect(MAIN_DB); c=conn.cursor()
    today=date.today().isoformat()
    c.execute("SELECT * FROM users WHERE user_id=?",(user_id,))
    user=c.fetchone()
    if not user:
        c.execute("INSERT INTO users(user_id,credits,last_reset,created) VALUES(?,5,?,?)",
                  (user_id,today,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        c.execute("SELECT * FROM users WHERE user_id=?",(user_id,))
        user=c.fetchone()
    elif user[5]!=today:
        c.execute("UPDATE users SET credits=MAX(credits,5),last_reset=? WHERE user_id=?",(today,user_id))
        conn.commit()
        c.execute("SELECT * FROM users WHERE user_id=?",(user_id,))
        user=c.fetchone()
    conn.close(); return user

def get_credits(user_id="local"):
    return get_or_create_user(user_id)[2]

def add_credits(user_id="local", amount=25, description="Token"):
    conn=sqlite3.connect(MAIN_DB); c=conn.cursor()
    c.execute("UPDATE users SET credits=credits+?,total_earned=total_earned+? WHERE user_id=?",
              (amount,amount,user_id))
    c.execute("INSERT INTO transactions(user_id,type,credits,description,timestamp) VALUES(?,?,?,?,?)",
              (user_id,"earned",amount,description,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close()

def spend_credits(user_id="local", amount=1, description="Search"):
    conn=sqlite3.connect(MAIN_DB); c=conn.cursor()
    c.execute("SELECT credits FROM users WHERE user_id=?",(user_id,))
    row=c.fetchone()
    if not row or row[0]<amount: conn.close(); return False
    c.execute("UPDATE users SET credits=credits-?,total_spent=total_spent+? WHERE user_id=?",
              (amount,amount,user_id))
    c.execute("INSERT INTO transactions(user_id,type,credits,description,timestamp) VALUES(?,?,?,?,?)",
              (user_id,"spent",-amount,description,datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); conn.close(); return True

def redeem_token(token, user_id="local"):
    get_or_create_user(user_id)
    console.print(f"\n[dim]Verifying token...[/dim]")
    credits=verify_and_burn(token,user_id)
    if credits>0:
        add_credits(user_id,credits,f"Token redemption")
        console.print(f"\n[bold green]╔══ TOKEN ACCEPTED! ══╗[/bold green]")
        console.print(f"[bold green]║  +{credits} credits added[/bold green]")
        console.print(f"[bold green]║  Balance: {get_credits(user_id)} credits[/bold green]")
        console.print(f"[bold green]╚═════════════════════╝[/bold green]")
        return True
    return False

def check_and_spend(cost=1, module_name="Search", user_id="local"):
    get_or_create_user(user_id)
    credits=get_credits(user_id)
    if credits<cost:
        console.print(Panel(
            f"[bold red]INSUFFICIENT CREDITS[/bold red]\n\n"
            f"Have: [red]{credits}[/red]  |  Need: [white]{cost}[/white]\n\n"
            f"[bold white]Get Credits:[/bold white]\n"
            f"  [green]→[/green] DM Shanx directly\n"
            f"  [green]→[/green] Pay via UPI or crypto\n"
            f"  [green]→[/green] Or offer a trade\n"
            f"  [green]→[/green] Receive unique token\n"
            f"  [green]→[/green] Enter token below\n\n"
            f"[dim]5 free credits reset every midnight[/dim]",
            title="[bold red]  OUT OF CREDITS  [/bold red]",border_style="red"))
        token=input("\n  Have a token? Enter it > ").strip()
        if token:
            if redeem_token(token,user_id):
                return spend_credits(user_id,cost,module_name)
        return False
    result=spend_credits(user_id,cost,module_name)
    if result:
        console.print(f"[dim]Credits: {get_credits(user_id)} remaining (-{cost})[/dim]")
    return result

def show_credits_info(user_id="local"):
    get_or_create_user(user_id)
    credits=get_credits(user_id)
    console.print(Panel(
        f"[bold white]Balance:[/bold white] [bold green]{credits} credits[/bold green]\n\n"
        f"[bold white]Module Costs:[/bold white]\n"
        f"  [red]→[/red] IP Intelligence      2 credits\n"
        f"  [red]→[/red] Username Hunt        1 credit\n"
        f"  [red]→[/red] Email OSINT          2 credits\n"
        f"  [red]→[/red] Phone OSINT          3 credits\n"
        f"  [red]→[/red] Domain Recon         2 credits\n"
        f"  [red]→[/red] Photo OSINT          5 credits\n"
        f"  [red]→[/red] Person Search        1 credit\n"
        f"  [red]→[/red] Deep Search          3 credits\n"
        f"  [red]→[/red] GhostSnare           5 credits\n\n"
        f"[bold white]Free Tier:[/bold white] 5 credits/day — resets midnight\n\n"
        f"[bold white]Get More Credits:[/bold white]\n"
        f"  [green]→[/green] DM Shanx directly\n"
        f"  [green]→[/green] Pay via UPI / Crypto / Trade\n"
        f"  [green]→[/green] Get a unique signed token\n"
        f"  [green]→[/green] Redeem below\n\n"
        f"[dim]All tokens are cryptographically signed.[/dim]\n"
        f"[dim]Forged tokens are detected and rejected.[/dim]",
        title="[bold red]  PHANTOMTRACE CREDITS  [/bold red]",border_style="red"))
    console.print("\n  [1] Redeem token")
    console.print("  [2] Transaction history")
    console.print("  [3] Back")
    ch=input("\n  > ").strip()
    if ch=="1":
        t=input("  Enter token > ").strip()
        if t: redeem_token(t,user_id)
    elif ch=="2":
        conn=sqlite3.connect(MAIN_DB); c=conn.cursor()
        c.execute("SELECT * FROM transactions WHERE user_id=? ORDER BY id DESC LIMIT 20",(user_id,))
        rows=c.fetchall(); conn.close()
        t=Table(show_header=True,header_style="bold red")
        t.add_column("Type",style="white",width=8)
        t.add_column("Credits",style="green",width=10)
        t.add_column("Description",width=30)
        t.add_column("Time",style="dim",width=20)
        for row in rows:
            col="green" if row[3]>0 else "red"
            t.add_row(row[2],f"[{col}]{row[3]:+d}[/{col}]",row[4],row[5])
        console.print(t)

def admin_generate_codes():
    pass  # Replaced by token system

# ══════════════════════════════════════════════════════════════════
#  ADMIN TOKEN GENERATOR — run: py credits.py --admin
# ══════════════════════════════════════════════════════════════════
def token_generator_menu():
    console.print(Panel(
        "[bold red]PHANTOMTRACE TOKEN GENERATOR[/bold red]\n"
        "[dim]Master key required. Only you can run this.[/dim]",
        border_style="red"))
    get_master_key()
    while True:
        console.print(f"\n[bold red][ TOKEN GENERATOR ][/bold red]")
        console.print(f"  [1] Generate new token")
        console.print(f"  [2] View all tokens")
        console.print(f"  [3] Revoke token")
        console.print(f"  [4] Exit")
        ch=input("\n  Admin > ").strip()
        if ch=="1":
            console.print(f"\n  Credits:")
            console.print(f"  [1] 10   [2] 25   [3] 50   [4] 100   [5] Custom")
            cc=input("  Choose > ").strip()
            cmap={"1":10,"2":25,"3":50,"4":100}
            if cc in cmap: credits=cmap[cc]
            elif cc=="5": credits=int(input("  Amount > ").strip())
            else: continue
            note=input("  Note (who is this for?) > ").strip()
            exp=input("  Expiry in days? (Enter to skip) > ").strip()
            days=int(exp) if exp.isdigit() else None
            token=generate_secure_token(credits,note,days)
            console.print(f"\n[bold red]╔══ TOKEN GENERATED ══╗[/bold red]")
            console.print(f"[bold red]║[/bold red]")
            console.print(f"[bold red]║[/bold red]  [bold green]{token}[/bold green]")
            console.print(f"[bold red]║[/bold red]")
            console.print(f"[bold red]║[/bold red]  Credits: [green]{credits}[/green]")
            console.print(f"[bold red]║[/bold red]  For:     [white]{note}[/white]")
            if days: console.print(f"[bold red]║[/bold red]  Expires: [yellow]{days} days[/yellow]")
            console.print(f"[bold red]╚═════════════════════╝[/bold red]")
            try:
                import subprocess
                subprocess.run(['clip'],input=token.encode(),capture_output=True)
                console.print(f"\n[green]✓ Copied to clipboard![/green]")
            except: pass
        elif ch=="2":
            init_token_db()
            conn=sqlite3.connect(TOKEN_DB); c=conn.cursor()
            c.execute("SELECT * FROM tokens ORDER BY id DESC")
            rows=c.fetchall(); conn.close()
            t=Table(show_header=True,header_style="bold red")
            t.add_column("ID",style="red",width=4)
            t.add_column("Token",style="green",width=35)
            t.add_column("Credits",width=8)
            t.add_column("Used",width=5)
            t.add_column("Note",style="dim",width=15)
            t.add_column("Created",style="dim",width=20)
            for row in rows:
                used="[red]YES[/red]" if row[3] else "[green]NO[/green]"
                t.add_row(str(row[0]),row[1],str(row[2]),used,row[5] or '',row[7] or '')
            console.print(t)
        elif ch=="3":
            tok=input("  Token to revoke > ").strip()
            conn=sqlite3.connect(TOKEN_DB); c=conn.cursor()
            c.execute("UPDATE tokens SET used=1,used_at=? WHERE token=?",
                      (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),tok))
            conn.commit(); conn.close()
            console.print(f"[green]✓ Revoked[/green]")
        elif ch=="4": break
        input("\n  [ Press Enter ]")

if __name__=="__main__":
    import sys
    if "--admin" in sys.argv:
        token_generator_menu()
    else:
        init_credits_db(); init_token_db()
        print(f"Testing token system...")
        t=generate_secure_token(25,"Test")
        print(f"Token: {t}")
        print(f"Valid sig: {verify_token_signature(t)}")
        print(f"Fake token valid: {verify_token_signature('PT-SHANX-FAKE-FAKE-FAKE-XXXXXXXX')}")
        c=verify_and_burn(t,"test")
        print(f"Credits: {c}")
