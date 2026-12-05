
import csv
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from servicio import consultar, ejecutar_casos, exportar_csv

def main():
    resultados = ejecutar_casos()
    for caso in resultados:
        print(('OK ' if caso['ok'] else 'FALLO ') + caso['id'] + ' ' + caso['detalle'])
    assert all(caso['ok'] for caso in resultados)
    tabla = consultar({'operacion': 'tabla', 'formula': 'P ∧ (Q ∨ (R ∧ (S ∨ T)))'})
    assert len(tabla['letras']) == 5 and len(tabla['filas']) == 32
    for columna in range(5):
        bloque = 2 ** (4 - columna)
        esperado = (['v'] * bloque + ['f'] * bloque) * (16 // bloque)
        assert [fila[columna] for fila in tabla['filas']] == esperado
    for formula in ['', '(P ∧ Q', 'P ∧∧ Q', 'p', 'P Q', 'P)', 'halt', 'P ∧ Q ∧ R ∧ S ∧ T ∧ U']:
        try: consultar({'operacion': 'tabla', 'formula': formula})
        except ValueError: continue
        raise AssertionError('No rechazo: ' + formula)
    casos = [
        ({'operacion': 'equivalencia', 'formula': 'P', 'otra': 'P ∧ (Q ∨ ¬Q)'}, {'equivalentes': True}, 4),
        ({'operacion': 'equivalencia', 'formula': 'P → Q', 'otra': 'Q → P'}, {'testigo': {'fila': 2, 'letras': ['P', 'Q'], 'valores': ['v', 'f']}}, 4),
        ({'operacion': 'argumento', 'premisas': ['P → Q', 'Q'], 'conclusion': 'P'}, {'testigo': {'fila': 3, 'letras': ['P', 'Q'], 'valores': ['f', 'v']}}, 4),
    ]
    for entrada, esperado, filas in casos:
        datos = consultar(entrada)
        assert len(datos['filas']) == filas
        for clave, valor in esperado.items():
            assert datos[clave] == valor, 'Resultado incorrecto: ' + str(entrada)
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as carpeta:
        archivo = Path(carpeta) / 'tabla.csv'
        exportar_csv(archivo, datos)
        with archivo.open(encoding='utf-8-sig', newline='') as f: filas = list(csv.reader(f))
        assert len(filas) == 5 and filas[0][0] == 'Fila' and filas[3][1:3] == ['F', 'V']
    print(f'{len(resultados)}/{len(resultados)} casos y comprobaciones adicionales correctos.')

if __name__ == '__main__': main()
