% Motor declarativo. 
:- module(motor, [evaluar/3, tabla/4, analizar/2, comparar/3, argumento/3,
                  leer_formula/2, letras/2, asignacion/2, etiqueta/2]).
:- use_module(library(lists)).

:- use_module(conectivos).

evaluar(P,A,V) :- atom(P), memberchk(P-V,A).
evaluar(no(P),A,V) :- evaluar(P,A,X), neg(X,V).
evaluar(y(P,Q),A,V) :- evaluar(P,A,X), evaluar(Q,A,Y), conj(X,Y,V).
evaluar(o(P,Q),A,V) :- evaluar(P,A,X), evaluar(Q,A,Y), disy(X,Y,V).
evaluar(si(P,Q),A,V) :- evaluar(P,A,X), evaluar(Q,A,Y), cond(X,Y,V).
evaluar(sii(P,Q),A,V) :- evaluar(P,A,X), evaluar(Q,A,Y), bic(X,Y,V).

% Las letras conservan el orden de primera aparicion, como A,G,C en guia 02.
atomicas(P,[P]) :- atom(P).
atomicas(T,L) :- compound(T), T=..[_|Args], maplist(atomicas,Args,Ls), append(Ls,L).
letras(Fs,L) :- maplist(atomicas,Fs,Ls), append(Ls,Todos), list_to_set(Todos,L),
    length(L,N), (N=<5 -> true ; throw(error_texto('Maximo cinco letras distintas en total.'))).
asignacion([],[]).
asignacion([P|Ps],[P-V|A]) :- member(V,[v,f]), asignacion(Ps,A).
subformulas(P,[]) :- atom(P).
subformulas(T,L) :- compound(T), T=..[_|Args], maplist(subformulas,Args,Ls),
    append(Ls,Prev), append(Prev,[T],L).
valor(A,F,V) :- evaluar(F,A,V).
fila(L,Cols,Valores) :- asignacion(L,A), maplist(valor(A),Cols,Valores).
tabla(Fs,L,Cols,Filas) :- letras(Fs,L), maplist(subformulas,Fs,Ss), append(Ss,S),
    append(L,S,Todas), list_to_set(Todas,Cols), findall(V,fila(L,Cols,V),Filas).

clasificar(Vs,tautologia) :- forall(member(V,Vs),V=v), !.
clasificar(Vs,contradiccion) :- forall(member(V,Vs),V=f), !.
clasificar(_,contingencia).
datos_tabla(Fs,D) :- tabla(Fs,L,C,R), maplist(etiqueta,L,Ln), maplist(etiqueta,C,H),
    maplist(etiqueta,Fs,Nombres), maplist(indice(C),Fs,Indices),
    D=_{letras:Ln,columnas:H,filas:R,formulas:Nombres,principales:Indices}.
indice(C,F,I) :- nth0(I,C,F).
analizar(F,D) :- datos_tabla([F],T), letras([F],L),
    findall(V,(asignacion(L,A),evaluar(F,A,V)),Vs), clasificar(Vs,Clase),
    findall(I,(nth1(I,Vs,v)),Verdaderas), term_string(F,Termino),
    D=T.put(_{clasificacion:Clase,verdaderas:Verdaderas,termino:Termino}).
comparar(F,G,D) :- datos_tabla([F,G],T), letras([F,G],L),
    (once((asignacion(L,A),evaluar(F,A,X),evaluar(G,A,Y),X\=Y)) ->
      testigo(L,A,W), D=T.put(_{equivalentes:false,testigo:W})
    ; D=T.put(_{equivalentes:true,testigo: null})).
todas_v([], _).
todas_v([F|Fs],A) :- evaluar(F,A,v), todas_v(Fs,A).
argumento(Ps,C,D) :- append(Ps,[C],Fs), datos_tabla(Fs,T), letras(Fs,L),
    (once((asignacion(L,A),todas_v(Ps,A),evaluar(C,A,f))) ->
      testigo(L,A,W), D=T.put(_{valido:false,testigo:W})
    ; D=T.put(_{valido:true,testigo: null})).
testigo(L,A,W) :- maplist(etiqueta,L,Names), findall(V,member(_-V,A),Vs),
    findall(B,asignacion(L,B),Todas), nth1(N,Todas,A),
    W=_{fila:N,letras:Names,valores:Vs}.

% Lectura segura: DCG sobre caracteres. Nunca se ejecuta el texto del usuario.
% Mayor a menor: no, y, o, si, sii. Flechas asociadas a la derecha.
leer_formula(Texto,F) :- string_codes(Texto,C0), exclude(espacio,C0,C),
    (C=[] -> throw(error_texto('Escriba una formula.')) ; true),
    length(C,N), (N=<300 -> true ; throw(error_texto('Formula demasiado larga (maximo 300 caracteres).'))),
    validar_caracteres(C), balance(C,0),
    (phrase(equiv(F),C) -> true ; throw(error_texto('Formula incompleta: revise operandos, conectivos y parentesis.'))).
espacio(C) :- code_type(C,space).
permitido(C) :- between(65,90,C); memberchk(C,[172,8743,8744,8594,8596,40,41]).
validar_caracteres([]).
validar_caracteres([C|Cs]) :- (permitido(C) -> validar_caracteres(Cs)
    ; throw(error_texto('Use letras A-Z en mayuscula, los cinco simbolos y parentesis.'))).
balance([],0) :- !.
balance([],_) :- throw(error_texto('Falta cerrar un parentesis.')).
balance([40|Cs],N) :- !, M is N+1, balance(Cs,M).
balance([41|Cs],N) :- !, (N>0 -> M is N-1, balance(Cs,M)
    ; throw(error_texto('Hay un parentesis de cierre sin apertura.'))).
balance([_|Cs],N) :- balance(Cs,N).
equiv(F) --> implica(A), resto_equiv(A,F).
resto_equiv(A,sii(A,B)) --> [8596], !, equiv(B).
resto_equiv(A,A) --> [].
implica(F) --> disj(A), resto_implica(A,F).
resto_implica(A,si(A,B)) --> [8594], !, implica(B).
resto_implica(A,A) --> [].
disj(F) --> conjunt(A), resto_disj(A,F).
resto_disj(A,F) --> [8744], !, conjunt(B), resto_disj(o(A,B),F).
resto_disj(A,A) --> [].
conjunt(F) --> unaria(A), resto_conj(A,F).
resto_conj(A,F) --> [8743], !, unaria(B), resto_conj(y(A,B),F).
resto_conj(A,A) --> [].
unaria(no(F)) --> [172], !, unaria(F).
unaria(F) --> [40], !, equiv(F), [41].
unaria(P) --> [C], {between(65,90,C), Low is C+32, char_code(P,Low)}.

simbolo(y,8743). simbolo(o,8744). simbolo(si,8594). simbolo(sii,8596).
etiqueta(P,S) :- atom(P), string_upper(P,S).
etiqueta(no(F),S) :- etiqueta(F,A), char_code(N,172), format(string(S),'~w~s',[N,A]).
etiqueta(T,S) :- T=..[Op,F,G], simbolo(Op,C), char_code(Sim,C),
    etiqueta(F,A), etiqueta(G,B), format(string(S),'(~s ~w ~s)',[A,Sim,B]).
