:- use_module(motor).
:- use_module(conectivos).
:- use_module(library(plunit)).

:- begin_tests(avance).

test(negacion) :- findall(X-Y,neg(X,Y),[v-f,f-v]).
test(conjuncion) :- findall(V,(member(A,[v,f]),member(B,[v,f]),conj(A,B,V)),[v,f,f,f]).
test(disyuncion) :- findall(V,(member(A,[v,f]),member(B,[v,f]),disy(A,B,V)),[v,v,v,f]).
test(condicional) :- findall(V,(member(A,[v,f]),member(B,[v,f]),cond(A,B,V)),[v,f,v,v]).
test(bicondicional) :- findall(V,(member(A,[v,f]),member(B,[v,f]),bic(A,B,V)),[v,f,f,v]).
test(evaluacion_recursiva) :- once(evaluar(y(o(p,q),no(p)),[p-f,q-v],v)).
test(letras_distintas) :- once(letras([y(o(p,q),p)],[p,q])).
test(orden_guia_02) :-
    findall(A,asignacion([p,q,r],A),[
        [p-v,q-v,r-v],[p-v,q-v,r-f],
        [p-v,q-f,r-v],[p-v,q-f,r-f],
        [p-f,q-v,r-v],[p-f,q-v,r-f],
        [p-f,q-f,r-v],[p-f,q-f,r-f]]).
test(tabla_completa) :-
    once(tabla([y(o(p,q),no(p))],[p,q],
        [p,q,o(p,q),no(p),y(o(p,q),no(p))],[
        [v,v,v,f,f],[v,f,v,f,f],[f,v,v,v,v],[f,f,f,v,f]])).
test(hasta_cinco_letras) :-
    once(tabla([y(p,y(q,y(r,y(s,t))))],L,_,Filas)),
    length(L,5), length(Filas,32).
test(maximo_cinco,[throws(error_texto(_))]) :-
    letras([y(p,y(q,y(r,y(s,y(t,u)))))],_).

:- end_tests(avance).
