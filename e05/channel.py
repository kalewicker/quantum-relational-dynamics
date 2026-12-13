"""Graph-basis dephasing averaged over all discrete measurement histories."""
import numpy as np
from scipy.fft import rfft, irfft


def convolution(a,b):
    # Time convolution with ordered matrix multiplication. Zero padding avoids wrap.
    n = len(a)+len(b)-1
    x = rfft(a,n+1,axis=0)
    y = rfft(b,n+1,axis=0)
    return irfft(x@y,n+1,axis=0)[:n]


def dephased(kernel, dt, gamma):
    """Endpoint populations for Strang splitting with exact dephasing substeps.

    With row-start matrices and no measurement at the endpoints, the first
    interior measurement gives D_n=A_n+p sum_{j=1}^{n-1} A_j D_{n-j},
    A_j=exp(-gamma*dt*(j-1))*K_j. The constant coefficient is zero in
    both series. Double the solved prefix using (I-p A)^-1=I+p D.
    """
    if dt<=0 or gamma<0 or not np.isfinite([dt,gamma]).all():
        raise ValueError("invalid channel parameters")
    if gamma==0:
        return kernel.copy()
    p = -np.expm1(-gamma*dt)
    a = np.zeros_like(kernel,dtype=float)
    a[1:] = kernel[1:]*np.exp(-gamma*dt*np.arange(len(kernel)-1))[:,None,None]
    d = np.zeros_like(a)
    m = 1
    while m<len(d):
        k = min(m,len(d)-m)
        tail = a[m:m+k].copy()
        tail += p*convolution(a[:m+k],d[:m])[m:m+k]
        d[m:m+k] = tail + p*convolution(d[:k],tail)[:k]
        m *= 2
    d[0] = kernel[0]
    return d


def extrapolate(levels):
    """Cancel even powers of the splitting step, coarse to fine."""
    row = list(levels)
    for order in range(1,len(row)):
        row = [b+(b-a)/(4**order-1) for a,b in zip(row,row[1:])]
    return row[0]
