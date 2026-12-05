:- module(conectivos, [neg/2, conj/3, disy/3, cond/3, bic/3]).

% Hechos: tablas de los cinco conectivos.
neg(v,f). neg(f,v).
conj(v,v,v). conj(v,f,f). conj(f,v,f). conj(f,f,f).
disy(v,v,v). disy(v,f,v). disy(f,v,v). disy(f,f,f).
cond(v,v,v). cond(v,f,f). cond(f,v,v). cond(f,f,v).
bic(v,v,v). bic(v,f,f). bic(f,v,f). bic(f,f,v).
