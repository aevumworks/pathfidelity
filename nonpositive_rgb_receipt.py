"""Check an explicitly approved nonpositive-to-black display projection."""
import math


def review(reference, observed):
    """Only finite reference components <=0 are in scope.

    Positive channel mapping, tone mapping, alpha and color management are
    intentionally not assessed by this bounded RGB8 receipt.
    """
    if type(reference) is not list or type(observed) is not list or len(reference)!=len(observed) or not 1<=len(reference)<=1_000_000 or len(reference)%3:
        raise ValueError("matched bounded RGB component vectors required")
    checked=0;different=[]
    for i,(a,b) in enumerate(zip(reference,observed)):
        if type(a) not in (float,int) or not math.isfinite(a) or type(b) is not int or not 0<=b<=255:
            raise ValueError("finite real reference and RGB8 observed required")
        if a<=0:
            checked+=1
            if b!=0:
                different.append(i)
    return {"checked_components":checked,"different_components":different,
            "matches":bool(checked) and not different}
