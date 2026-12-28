#!/usr/bin/env python3
"""Biten sezonun verisini index.html'den sezon/<sezon>.js dosyasına kopyalar.

Kullanım (depo kökünde): python3 araclar/sezon_arsivle.py
index.html'i değiştirmez. Yeni sezona geçerken ayrıca:
  1. SZL listesinin başına yeni sezon eklenir ("2027-2028").
  2. index.html'deki güncel sezon sabitleri (|| işaretinden sonrası) yeni sezonun verisiyle değiştirilir.
  3. Biten sezonun maçları H2H listesine özet ve z alanıyla ("2026-2027|B12") eklenir.
"""
import re, sys, pathlib
ADLAR = 'PL D KD ST SNT SN KM KT TB EK CZ MD AYR AYRT YON VEN MVK TS FRM FM FJ SZN ELM ELP'.split()

def deger(s, i):
    """i konumundaki [ ya da { ile başlayan değeri, dizge ve yorumları atlayarak döndürür."""
    j, d = i, 0
    while True:
        c = s[j]
        if c in '"\'`':
            q = c; j += 1
            while s[j] != q:
                j += 2 if s[j] == '\\' else 1
        elif s.startswith('//', j):
            j = s.index('\n', j)
        elif s.startswith('/*', j):
            j = s.index('*/', j) + 1
        elif c in '[{(':
            d += 1
        elif c in ']})':
            d -= 1
            if d == 0:
                return s[i:j + 1]
        j += 1

s = pathlib.Path('index.html').read_text(encoding='utf-8')
sezon = re.search(r'const SZL=\["([^"]+)"', s).group(1)
par = []
for n in ADLAR:
    m = re.findall(r'SZE\.%s\|\|' % n, s)
    if len(m) != 1:
        sys.exit(f'{n} bulunamadı ya da birden çok')
    par.append(f'{n}:{deger(s, s.index(f"SZE.{n}||") + len(n) + 6)}')
hedef = pathlib.Path('sezon') / f'{sezon}.js'
hedef.parent.mkdir(exist_ok=True)
hedef.write_text('// ' + sezon + ' sezonu (araclar/sezon_arsivle.py üretti)\nwindow.SEZON=(()=>{const C="Çiçekspor";return {\n' + ',\n'.join(par) + '}})();\n', encoding='utf-8')
print(hedef, hedef.stat().st_size, 'bayt')
