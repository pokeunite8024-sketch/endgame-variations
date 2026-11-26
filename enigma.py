"""
Enigma I simulator: three rotors, reflector B, plugboard.  Python 3.8+

    from enigma import Enigma
    machine = Enigma(rotors=["I", "II", "III"], rings="AAA", positions="AAA", plugboard="")
    print(machine.encrypt("AAAAA"))        # BDZGO

* Rotors, ring settings and positions are always written LEFT to RIGHT.
* Encrypting and decrypting are the same operation: start a fresh machine in the
  same starting state and feed it the other text.
* Before every letter the rotors step: the right rotor always, the middle and
  left rotors according to the notches (including the real machine's
  "double step" quirk).
* The plugboard is a string of letter pairs, e.g. "AB CD EF".
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# rotor name -> (wiring, notch letter).  When a rotor shows its notch letter,
# the next key press also moves the rotor to its left.
ROTORS = {
    "I":   ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II":  ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV":  ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V":   ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
}
REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"

_FWD = {n: [ord(c) - 65 for c in w] for n, (w, _) in ROTORS.items()}
_BWD = {}
for _n, _f in _FWD.items():
    _inv = [0] * 26
    for _i, _v in enumerate(_f):
        _inv[_v] = _i
    _BWD[_n] = _inv
_NOTCH = {n: ord(k) - 65 for n, (_, k) in ROTORS.items()}
_REF = [ord(c) - 65 for c in REFLECTOR_B]


def parse_plugboard(pairs):
    """'AB CD' -> list that maps each letter index to its plugboard partner."""
    table = list(range(26))
    if isinstance(pairs, str):
        pairs = pairs.split()
    for pair in pairs:
        a, b = ord(pair[0].upper()) - 65, ord(pair[1].upper()) - 65
        table[a], table[b] = b, a
    return table


class Enigma:
    def __init__(self, rotors, rings="AAA", positions="AAA", plugboard=""):
        self.fwd = [_FWD[n] for n in rotors]
        self.bwd = [_BWD[n] for n in rotors]
        self.notch = [_NOTCH[n] for n in rotors]
        self.ring = [ord(c) - 65 for c in rings]
        self.pos = [ord(c) - 65 for c in positions]
        self.plug = plugboard if isinstance(plugboard, list) else parse_plugboard(plugboard)

    def _step(self):
        p = self.pos
        if p[1] == self.notch[1]:          # middle rotor on its notch: middle and left both move
            p[0] = (p[0] + 1) % 26
            p[1] = (p[1] + 1) % 26
        elif p[2] == self.notch[2]:        # right rotor on its notch: middle moves
            p[1] = (p[1] + 1) % 26
        p[2] = (p[2] + 1) % 26

    def _letter(self, x):
        x = self.plug[x]
        for i in (2, 1, 0):                # right -> left
            off = self.pos[i] - self.ring[i]
            x = (self.fwd[i][(x + off) % 26] - off) % 26
        x = _REF[x]
        for i in (0, 1, 2):                # left -> right
            off = self.pos[i] - self.ring[i]
            x = (self.bwd[i][(x + off) % 26] - off) % 26
        return self.plug[x]

    def encrypt(self, text):
        out = []
        for ch in text.upper():
            if ch not in ALPHABET:
                continue                   # spaces etc. are skipped
            self._step()
            out.append(chr(self._letter(ord(ch) - 65) + 65))
        return "".join(out)

    decrypt = encrypt


if __name__ == "__main__":
    # Self-test against well-known reference values.
    m = Enigma(["I", "II", "III"], "AAA", "AAA")
    assert m.encrypt("AAAAAAAAAA") == "BDZGOWCXLT", "basic vector failed"
    m = Enigma(["I", "II", "III"], "AAA", "ADU")       # double-step: ADU ADV AEW BFX BFY
    m.encrypt("AAAA")
    assert "".join(chr(p + 65) for p in m.pos) == "BFY", "double-step failed"
    print("self-test OK")
