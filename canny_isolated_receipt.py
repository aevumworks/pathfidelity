"""Exact isolated-pixel Canny strong-edge witness for even signed gradients."""
def parameters(dx,dy,threshold,l2):
    if any(type(v) is not int or not -32768<=v<=32767 or v%2 for v in (dx,dy)):
        raise ValueError("even signed 16-bit gradients required")
    if type(l2) is not bool or type(threshold) is not int or threshold%2 or not 0<=threshold<=(32766 if l2 else 65534):
        raise ValueError("even supported threshold required")
def expected(dx,dy,threshold,l2):
    parameters(dx,dy,threshold,l2)
    return dx*dx+dy*dy>threshold*threshold if l2 else abs(dx)+abs(dy)>threshold
def scaled(dx,dy,threshold,l2):
    parameters(dx,dy,threshold,l2)
    # Exact division: no rounding of derivative or threshold; both L1 and L2
    # strict comparisons are homogeneous under the positive factor 1/2.
    return dx//2,dy//2,threshold//2
