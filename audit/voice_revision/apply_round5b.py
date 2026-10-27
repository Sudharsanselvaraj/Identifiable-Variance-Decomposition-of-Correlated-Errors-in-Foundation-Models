p = 'paper/src/ieee_access_manuscript.tex'
s = open(p).read()
old = ("Root-level procedures widen the shared-root interval by 10--63\\% and every interval stays above 0.09; only the S2 same-month coefficient changes conclusion (Fig.~\\ref{fig:inference}f). "
       "The jackknife relies on 63 roots with two or more models, and its variance is concentrated in a few (Fig.~\\ref{fig:inference}e,g). "
       "Removing both largest roots raises the coefficient to 16.0 points (CI 12.8--19.1; Fig.~\\ref{fig:inference}a), so their influence falls on the width of the interval and the association remains. ")
new = ("Removing both largest roots raises the coefficient to 16.0 points (CI 12.8--19.1; Fig.~\\ref{fig:inference}a,e), so their influence falls on the width of the interval and the association remains. "
       "Root-level procedures widen the shared-root interval by 10--63\\% and every interval stays above 0.09; only the S2 same-month coefficient changes conclusion (Fig.~\\ref{fig:inference}f). "
       "The jackknife relies on 63 roots with two or more models, and its variance is concentrated in a few (Fig.~\\ref{fig:inference}g). ")
assert s.count(old) == 1
s = s.replace(old, new)
open(p, 'w').write(s)
print("ok")
