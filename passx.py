
import getpass
import math
import os
import secrets
import shutil
import string
import sys
import time 
try:
    import msvcrt 
except ImportError:
    msvcrt = None
AUTHOR = "CyberKid_69"
BIO = "https://guns.lol/cyberkid_69"
GITHUB = "https://github.com/cyberkid-69/PassX"
VERSION = "1.0"
TAGLINE = "Password Strength Checker & Generator"
CREDITS = [
    ("Made by", AUTHOR),
    ("Bio", BIO),
    ("GitHub", GITHUB),
]
ATTACK_SCENARIOS = [
    ("Website login (rate-limited)", 100),
    ("Stolen database, bcrypt hash", 5_000),
    ("Stolen database, fast SHA-256", 5_000_000_000),
]
 
SECONDS_PER_YEAR = 31_557_600
SYMBOLS = string.punctuation
 
COMMON_PASSWORDS = {
    "password", "123456", "12345678", "123456789", "qwerty", "abc123",
    "password1", "iloveyou", "admin", "welcome", "letmein", "monkey",
    "dragon", "football", "111111", "123123", "login", "passw0rd",
    "qwerty123", "1q2w3e4r", "000000", "sunshine", "princess",
}
 
STRENGTH_LEVELS = [(28, "Very weak"), (40, "Weak"), (60, "Fair"), (80, "Strong")]
 
def has_repeats(password, run=3):
    return any(
        len(set(password[i:i + run])) == 1
        for i in range(len(password) - run + 1)
    )
def has_sequence(password, run=3):
    p = password.lower()
    for i in range(len(p) - run + 1):
        chunk = p[i:i + run]
        if not all(c.isalnum() for c in chunk):
            continue
        steps = {ord(chunk[j + 1]) - ord(chunk[j]) for j in range(run - 1)}
        if steps == {1} or steps == {-1}:
            return True
    return False
RULES = [
    ("At least 12 characters", lambda p: len(p) >= 12),
    ("Has a lowercase letter (a-z)", lambda p: any(c.islower() for c in p)),
    ("Has an uppercase letter (A-Z)", lambda p: any(c.isupper() for c in p)),
    ("Has a number (0-9)", lambda p: any(c.isdigit() for c in p)),
    ("Has a symbol (!@#$...)", lambda p: any(c in SYMBOLS for c in p)),
    ("Not a commonly used password", lambda p: p.lower() not in COMMON_PASSWORDS),
    ("No 3+ repeated characters (aaa)", lambda p: not has_repeats(p)),
    ("No simple sequences (abc, 123)", lambda p: not has_sequence(p)),
]
def check_rules(password):
    return [(text, test(password)) for text, test in RULES]
def charset_size(password):
    size = 0
    if any(c.islower() for c in password):
        size += 26
    if any(c.isupper() for c in password):
        size += 26
    if any(c.isdigit() for c in password):
        size += 10
    if any(c in SYMBOLS for c in password):
        size += len(SYMBOLS)
    if any(not (c.isascii() and c.isalnum()) and c not in SYMBOLS
           for c in password):
        size += 32  
    return size
def entropy_bits(password):
    if not password:
        return 0.0
    per_char = math.log2(charset_size(password))
    bits, seen = 0.0, set()
    for c in password:
        bits += 1 if c in seen else per_char
        seen.add(c)
    bits = min(bits, len(seen) * per_char * 2)  
    if has_repeats(password):
        bits -= 8
    if has_sequence(password):
        bits -= 8
    return max(bits, 0.0)
def estimate_crack_seconds(password, guesses_per_second):
    if password.lower() in COMMON_PASSWORDS:
        return 0.0
    bits = entropy_bits(password)
    if bits > 1000:
        return math.inf
    return 2 ** (bits - 1) / guesses_per_second  
def format_duration(seconds):
    if math.isinf(seconds):
        return "longer than the age of the universe"
    if seconds < 1:
        return "instantly"
 
    years = seconds / SECONDS_PER_YEAR
    if years >= 13.8e9:
        return "longer than the age of the universe"
    if years >= 1e9:
        return f"{years / 1e9:.1f} billion years"
    if years >= 1e6:
        return f"{years / 1e6:.1f} million years"
    if years >= 1000:
        return f"{years:,.0f} years"
    if years >= 1:
        return f"{years:.1f} years"
 
    for name, size in (("day", 86400), ("hour", 3600),
                       ("minute", 60), ("second", 1)):
        if seconds >= size:
            n = round(seconds / size)
            return f"{n} {name}{'' if n == 1 else 's'}"
    return "instantly"
def rate_strength(password):
    if password.lower() in COMMON_PASSWORDS:
        return "Very weak"
    bits = entropy_bits(password)
    for limit, name in STRENGTH_LEVELS:
        if bits < limit:
            return name
    return "Very strong"
def analyze(password):
    crack_times = []
    for label, speed in ATTACK_SCENARIOS:
        seconds = estimate_crack_seconds(password, speed)
        crack_times.append((label, seconds, format_duration(seconds)))
    return {
        "rules": check_rules(password),
        "strength": rate_strength(password),
        "entropy_bits": entropy_bits(password),
        "crack_times": crack_times,
    }
def generate_password(length=16, use_symbols=True):
    length = min(max(length, 8), 128)
    pools = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if use_symbols:
        pools.append(SYMBOLS)
    alphabet = "".join(pools)
 
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(length))
        has_every_type = all(any(c in pool for c in pw) for pool in pools)
        if has_every_type and not has_repeats(pw) and not has_sequence(pw):
            return pw
USE_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
ANIMATE = sys.stdout.isatty()
 
if os.name == "nt":
    os.system("")  
 
RESET = "\033[0m"
BOLD = "\033[1m"
 
def fg(n):
    return f"\033[38;5;{n}m"
 
GREEN, RED, YELLOW, ORANGE = fg(46), fg(196), fg(220), fg(208)
CYAN, BLUE, MAGENTA = fg(51), fg(39), fg(201)
WHITE, GREY = fg(255), fg(245)
 
STRENGTH_COLORS = {
    "Very weak": RED, "Weak": ORANGE, "Fair": YELLOW,
    "Strong": GREEN, "Very strong": CYAN,
}
 
def paint(text, color, bold=False):
    if not USE_COLOR:
        return str(text)
    return f"{BOLD if bold else ''}{color}{text}{RESET}"
 
def live_terminal():
    return ANIMATE and sys.stdin.isatty()
 
def clear_screen():
    if ANIMATE:
        print("\033[H\033[2J\033[3J", end="", flush=True)
    else:
        print()
  
def work(message, seconds=0.9):
    if not ANIMATE:
        print(f"  [*] {message} ... done")
        return
    frames = "|/-\\"
    end, i = time.time() + seconds, 0
    while time.time() < end:
        spin = paint(f"[{frames[i % 4]}]", CYAN, True)
        print(f"\r\033[K  {spin} {message} ...", end="", flush=True)
        time.sleep(0.1)
        i += 1
    print(f"\r\033[K  {paint('[+]', GREEN, True)} {message} ... "
          f"{paint('done', GREEN)}", end="", flush=True)
    time.sleep(0.25)
    print("\r\033[K", end="", flush=True)
 
def read_key():
    if not sys.stdin.isatty(): 
        line = sys.stdin.readline()
        if line == "":
            raise EOFError
        return line.strip()[:1] or "\n"
 
    if msvcrt:
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"): 
            msvcrt.getwch()
            return ""
        if ch == "\x03":
            raise KeyboardInterrupt
    else:
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
        if ch == "":
            raise EOFError
    return "\n" if ch == "\r" else ch 
def read_choice(valid):
    while True:
        key = read_key().lower()
        if key in valid:
            return key 
def after_action():
    print(f"\n  Press {paint('any key', GREEN, True)} to return to the menu, "
          f"or {paint('Q', RED, True)} to quit ", end="", flush=True)
    key = read_key().lower()
    print()
    return key == "q"
ART = r"""
 ____                   __  __
|  _ \   __ _  ___  ___ \ \/ /
| |_) | / _` |/ __|/ __| \  /
|  __/ | (_| |\__ \\__ \ /  \
|_|     \__,_||___/|___//_/\_\
""".strip("\n").split("\n")
 
DEFAULT_PALETTE = [51, 45, 39, 33, 27]
 
def box(rows, color=BLUE):
    width = max(len(r[0]) for r in rows if r)
    edge = "+" + "-" * (width + 2) + "+"
    lines = [paint(edge, color)]
    for r in rows:
        if r is None:
            lines.append(paint(edge, color))
            continue
        plain, painted = r
        pad = " " * (width - len(plain))
        lines.append(paint("|", color) + " " + painted + pad + " " +
                     paint("|", color))
    lines.append(paint(edge, color))
    return "\n".join("  " + line for line in lines)
def render_banner(palette=None):
    palette = palette or DEFAULT_PALETTE
    art = "\n".join(
        "  " + paint(line, fg(palette[i % len(palette)]), True)
        for i, line in enumerate(ART)
    )
    title_plain = f"{TAGLINE}   v{VERSION}"
    title = paint(TAGLINE, WHITE, True) + "   " + paint(f"v{VERSION}", MAGENTA)
    rows = [(title_plain, title), None]
    for label, value in CREDITS:
        plain = f"{label:<8}: {value}"
        painted = (paint(f"{label:<8}", GREY) + paint(": ", GREY) +
                   paint(value, CYAN))
        rows.append((plain, painted))
    return f"\n{art}\n\n{box(rows)}\n"
def print_banner():
    print(render_banner())
def header(title):
    print(paint(f"\n  >>> {title}", MAGENTA, True))
    print(paint("  " + "-" * 56, GREY))
def time_color(seconds):
    if seconds < 86400:
        return RED
    if seconds < 10 * SECONDS_PER_YEAR:
        return YELLOW
    return GREEN
def strength_bar(bits, rating):
    filled = round(min(bits, 100) / 100 * 24)
    return (paint("[", GREY) + paint("#" * filled, STRENGTH_COLORS[rating]) +
            paint("-" * (24 - filled), GREY) + paint("]", GREY))
def print_rules_info():
    print(paint("  Your password will be judged on these rules:", WHITE, True))
    for i, (text, _) in enumerate(RULES, 1):
        print(f"    {paint(str(i) + '.', CYAN)} {text}")
 
    print(paint("\n  Strength rating (estimated entropy in bits):", WHITE, True))
    levels, low = [], 0
    for limit, name in STRENGTH_LEVELS:
        levels.append((name, f"{low} - {limit - 1} bits"))
        low = limit
    levels.append(("Very strong", f"{low}+ bits"))
    for name, span in levels:
        print("    " + paint(name.ljust(12), STRENGTH_COLORS[name], True) +
              paint(span, GREY))
 
def print_report(password, reveal=True):
    result = analyze(password)
 
    print(paint("\n  Rule check", WHITE, True))
    for text, passed in result["rules"]:
        mark = paint("[+]", GREEN, True) if passed else paint("[x]", RED, True)
        print(f"    {mark} {text}")
 
    n = len(password)
    print(paint("\n  Password", WHITE, True))
    if reveal:
        print(f"    {paint(password, GREEN, True)}  "
              f"{paint(f'({n} characters)', GREY)}")
    else:
        print(f"    {paint('*' * n, GREY)}  "
              f"{paint(f'(hidden, {n} characters)', GREY)}")
 
    rating, bits = result["strength"], result["entropy_bits"]
    print(paint("\n  Strength", WHITE, True))
    print(f"    {strength_bar(bits, rating)}  "
          f"{paint(rating, STRENGTH_COLORS[rating], True)}"
          f"  {paint(f'({bits:.0f} bits)', GREY)}")
 
    print(paint("\n  Estimated time to crack", WHITE, True))
    for label, seconds, text in result["crack_times"]:
        print(f"    {paint(f'{label:<32}', GREY)}"
              f"{paint(text, time_color(seconds), True)}")
    print(paint("    Based on ONE gaming PC, not a data centre. Real attackers\n"
                "    also try common words first, so weak patterns fall faster.",
                GREY))
def ask_int(prompt, default):
    raw = input(prompt).strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        print(paint(f"  Not a number, using {default}.", YELLOW))
        return default
def rows_used(plain_text):
    """How many terminal rows a line of this length takes up."""
    cols = shutil.get_terminal_size((80, 24)).columns
    return max(1, -(-len(plain_text) // cols))
def confirm_password(password):
    shown = False
    n = len(password)
    live = live_terminal()
    rows = 0
    while True:
        text = password if shown else "*" * n
        eye = "(-) Hide" if shown else "(o) Show"
        plain1 = f"  Password: {text}  ({n} characters)"
        plain2 = f"  [S] {eye}   [R] Retype   [Enter] Check it "
        line1 = (f"  {paint('Password:', WHITE, True)} "
                 f"{paint(text, YELLOW if shown else GREY, True)}  "
                 f"{paint(f'({n} characters)', GREY)}")
        line2 = (f"  {paint('[S]', CYAN, True)} {eye}   "
                 f"{paint('[R]', MAGENTA, True)} Retype   "
                 f"{paint('[Enter]', GREEN, True)} Check it ")
 
        if live and rows: 
            up = f"\033[{rows - 1}A" if rows > 1 else ""
            print("\r" + up + "\033[J", end="")
        print()
        print(line1)
        print(line2, end="", flush=True)
        rows = 1 + rows_used(plain1) + rows_used(plain2)
 
        key = read_choice(("s", "r", "\n"))
        if key == "s":
            shown = not shown
            if not live:
                print()
            continue
 
        if live: 
            up = f"\033[{rows - 1}A" if rows > 1 else ""
            print("\r" + up + "\033[J", end="", flush=True)
        else:
            print()
        return key != "r", shown
 
 
def ask_password():
    while True:
        print()
        pw = getpass.getpass("  Enter your password (hidden): ")
        if live_terminal():  
            print("\033[2A\033[J", end="", flush=True)
        if not pw:
            print(paint("  Nothing entered.", RED))
            return None, False
        ok, shown = confirm_password(pw)
        if ok:
            return pw, shown
 
def check_password_flow():
    clear_screen()
    header("CHECK A PASSWORD")
    print_rules_info()
 
    password, shown = ask_password()
    if password is not None:
        print()
        work("Checking password against the rules", 0.9)
        work("Calculating entropy", 0.8)
        work("Estimating crack times", 1.1)
        clear_screen()
        header("PASSWORD REPORT")
        print_report(password, reveal=shown)
    return after_action() 
def generate_password_flow():
    clear_screen()
    header("GENERATE A PASSWORD")
 
    print()
    length = ask_int(f"  Length (8-128) {paint('[16]', GREY)}: ", 16)
    used = min(max(length, 8), 128)
    if used != length:
        print(paint(f"  Length must be 8-128, using {used}.", YELLOW))
    symbols = input("  Include symbols? (Y/n): ").strip().lower() != "n"
 
    print()
    work("Collecting secure randomness", 1.0)
    work("Mixing characters", 0.8)
    password = generate_password(used, symbols)
    work("Verifying against all rules", 1.1)
 
    clear_screen()
    header("YOUR NEW PASSWORD")
    print_report(password, reveal=True)
    return after_action()
def print_menu():
    def item(key, text, color):
        plain = f" [{key}]  {text}"
        painted = f" {paint(f'[{key}]', color, True)}  {text}"
        return (plain.ljust(34), painted + " " * (34 - len(plain)))
 
    rows = [
        item("1", "Check a password", CYAN),
        item("2", "Generate a password", GREEN),
        item("3", "Quit", RED),
    ]
    print(box(rows, MAGENTA))
    print(f"\n  Press {paint('1', CYAN, True)}, {paint('2', GREEN, True)} "
          f"or {paint('3', RED, True)} ", end="", flush=True)
def main():
    try:
        while True:
            clear_screen()
            print_banner()
            print_menu()
            choice = read_choice(("1", "2", "3", "q"))
            print()
            if choice == "1":
                if check_password_flow():
                    break
            elif choice == "2":
                if generate_password_flow():
                    break
            else:
                break
    except (KeyboardInterrupt, EOFError):
        print()
 
    clear_screen()
    print_banner()
    print(paint("  Stay safe out there. Use strong, unique passwords!\n",
                GREEN, True))
 
if __name__ == "__main__":
    main()