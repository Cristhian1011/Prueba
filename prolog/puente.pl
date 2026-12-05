:- use_module(library(http/json)).
:- use_module(motor).
:- initialization(main,main).
main :- set_stream(user_input,encoding(utf8)), set_stream(user_output,encoding(utf8)),
    catch((json_read_dict(user_input,Q), procesar(Q,R)),E,error_respuesta(E,R)),
    json_write_dict(user_output,R,[width(0)]), nl.
error_respuesta(error_texto(M),_{error:M}) :- !.
error_respuesta(E,_{error:M}) :- message_to_string(E,M).
procesar(Q,R) :- Q.operacion="tabla", !, leer_formula(Q.formula,F), analizar(F,R).
procesar(Q,R) :- Q.operacion="equivalencia", !,
    leer_formula(Q.formula,F), leer_formula(Q.otra,G), comparar(F,G,R).
procesar(Q,R) :- Q.operacion="argumento", !,
    (Q.premisas=[] -> throw(error_texto('Escriba al menos una premisa.')) ; true),
    maplist(leer_formula,Q.premisas,Ps), leer_formula(Q.conclusion,C), argumento(Ps,C,R).
procesar(_,_) :- throw(error_texto('Operacion desconocida.')).
