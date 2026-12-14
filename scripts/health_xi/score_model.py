"""Pure BCD arithmetic model; not a 6502 emulator or end-to-end execution."""
def bcd(n): return ((n//10)<<4) | n%10
def val(b): return 10*(b>>4)+(b&15)
def adc8(a,b,carry):
    n=val(a)+val(b)+carry
    return bcd(n%100),int(n>=100)

def award(n,amount):
    top=n//10000; hi=bcd(n//100%100); lo=bcd(n%100)
    if amount==100:
        hi,carry=adc8(hi,1,0)
    else:
        lo,carry=adc8(lo,0x50,0)
        hi,carry=adc8(hi,2,carry)
    if carry:
        if top>=9: hi=lo=0x99
        else: top+=1
    return top*10000+val(hi)*100+val(lo)

cases=0
for n in range(100000):
    for inc in (100,250):
        got=award(n,inc); want=min(99999,n+inc)
        assert got==want,(n,inc,got,want)
        cases+=1
print(f'{cases} valid BCD input and award pairs match saturating arithmetic; model only, no CPU execution')
