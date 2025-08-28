import sys
import time
import re
import math

TOTAL_DURATION   = 13.0
INTER_LINE_PAUSE = 0.12
GLOBAL_SPEED     = 1.25
FLUSH_EVERY      = 4

try:
    import colorama
    colorama.just_fix_windows_console()
except Exception:
    pass

# --- Renkler ---
RESET   = "\033[0m"
FG_MAIN = "\033[95m"   
FG_SIDE = "\033[96m"   

_vowel_re = re.compile(r"[aeiouyAEIOUYıİöÖüÜâêîôû]+")

def approx_syllables(s: str) -> int:
    groups = _vowel_re.findall(s)
    return max(1, len(groups))

def is_space(ch: str) -> bool:
    return ch.isspace()

def is_punct(ch: str) -> bool:
    return ch in ",.;:!?…—-()[]{}'\""

def per_char_factors(line: str):
    factors = []
    L = max(1, len(line))
    for i, ch in enumerate(line):
        k = 1.0
        if is_space(ch):
            k *= 0.45
        elif is_punct(ch):
            k *= 0.30
        t = i / (L - 1) if L > 1 else 0.5
        easing = 0.85 + 0.30 * (1 - math.cos(math.pi * t))
        k *= easing
        factors.append(k)
    return factors

def color_for_char(ch: str, inside_paren: bool) -> str:
    return FG_SIDE if inside_paren else FG_MAIN

def printLyrics():
    lines = [
        "I like when your face is beat (uh-huh)",
        "But I like when your makeup off (alright)",
        "Tight dress enticin' me (uh-huh)",
        "But I wanna see you take it off (alright)",
        "You sent me a text, I didn't respond, my bad, I just made this song (uh-huh)",
        "I know why you're not in the mood, you ain't gotta say what's wrong",
    ]

    n = len(lines)
    total_pause_time = INTER_LINE_PAUSE * (n - 1) if n > 1 else 0.0
    remaining_time = max(0.0, TOTAL_DURATION - total_pause_time)
    syllables_per_line = [approx_syllables(s) for s in lines]
    total_syllables = sum(syllables_per_line) or n

    for i, line in enumerate(lines):
        line_time = remaining_time * (syllables_per_line[i] / total_syllables)
        factors = per_char_factors(line)
        sum_factors = sum(factors) or 1.0
        base_delay = (line_time / sum_factors) / GLOBAL_SPEED if sum_factors > 0 else 0.0

        since_flush = 0
        inside_paren = False
        current_color = None

        for ch, k in zip(line, factors):
            if ch == "(":
                inside_paren = True
            elif ch == ")":
                desired = color_for_char(ch, True)
                if desired != current_color:
                    print(desired, end="")
                    current_color = desired
                print(ch, end="")
                since_flush += 1
                time.sleep(base_delay * k)
                inside_paren = False
                continue

            desired = color_for_char(ch, inside_paren)
            if desired != current_color:
                print(desired, end="")
                current_color = desired

            print(ch, end="")
            since_flush += 1
            if since_flush >= FLUSH_EVERY:
                sys.stdout.flush()
                since_flush = 0
            time.sleep(base_delay * k)

        if current_color:
            print(RESET, end="")
        print()
        sys.stdout.flush()

        if i < n - 1:
            time.sleep(INTER_LINE_PAUSE)

if __name__ == "__main__":
    printLyrics()
