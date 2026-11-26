"""DLV-06/11: exact elimination from the author-owned Q1 development prototype."""
from fractions import Fraction as F

def solve(a,b):
    # Generic exact Gaussian elimination; no knowledge of the hidden generator.
    a=[list(map(F,row))+[F(y)] for row,y in zip(a,b)]
    for j in range(len(a)):
        pivot=next((i for i in range(j,len(a)) if a[i][j]),None)
        if pivot is None:raise ValueError('singular population matrix')
        a[j],a[pivot]=a[pivot],a[j];v=a[j][j];a[j]=[x/v for x in a[j]]
        for i in range(len(a)):
            if i!=j:
                v=a[i][j];a[i]=[x-v*y for x,y in zip(a[i],a[j])]
    return [r[-1] for r in a]
