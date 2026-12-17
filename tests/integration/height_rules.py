"""Design guides for canonical Latin letters. Preserve external marks and extensions."""
import string
import unicodedata


def guides(cp, limits, j_bottom=None):
    char = chr(cp)
    if 0xff21 <= cp <= 0xff5a:
        char = chr(cp - 0xfee0)
    decomposition = unicodedata.normalize('NFD', char)
    base = decomposition[0]
    if base not in string.ascii_letters + 'ıȷ' or not all(
            unicodedata.combining(c) for c in decomposition[1:]):
        if not unicodedata.name(char,'').startswith('LATIN ') or unicodedata.category(char) not in ('Lu','Ll','Lt'):
            return limits
        if char in 'ƏȾɆȺȻ':
            return 0,1460
        low,high=limits
        base=decomposition[0]
        if base.islower() and base not in 'ŉƞȵæœĸƨƶƹǝȝȣɂəŋƴǥʒɍ':
            return (0 if abs(low)<110 else low),high
    low, high = limits
    if char=='ǅ':  # D and z have separate guides. The caron keeps its original top.
        return 0, high
    if char=='ǰ':
        return j_bottom, high
    top = 1460 if base.isupper() or base.istitle() else 1020
    # Only classify the prior outline. New measurements must meet the exact target.
    return (0 if abs(low) < 110 else low, top if abs(high-top) < 110 else high)
