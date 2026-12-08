from pathlib import Path
import csv
import json
import os
import shutil
import subprocess
from datetime import datetime, timezone, timedelta

BOGOTA = timezone(timedelta(hours=-5))

BASE = Path(__file__).resolve().parent

def localizar_swipl():
    opciones = [os.environ.get('SWIPL'), shutil.which('swipl'),
                r'C:\Program Files\swipl\bin\swipl.exe',
                str(BASE / 'runtime' / 'swipl' / 'bin' / 'swipl.exe')]
    return next((str(p) for p in opciones if p and Path(p).is_file()), None)

def consultar(peticion):
    exe = localizar_swipl()
    if not exe:
        raise RuntimeError('Instale SWI-Prolog y seleccione swipl.exe con el boton Configurar Prolog.')
    try:
        resultado = subprocess.run([exe, '-q', '-f', 'none', '-s', str(BASE/'prolog'/'puente.pl')],
            input=json.dumps(peticion, ensure_ascii=False), encoding='utf-8',
            capture_output=True, timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    except subprocess.TimeoutExpired as e:
        raise RuntimeError('Prolog excedio el tiempo de respuesta. Revise la formula.') from e
    if resultado.returncode:
        raise RuntimeError('No se pudo ejecutar Prolog: '+resultado.stderr.strip())
    try:
        datos = json.loads(resultado.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError('Prolog no devolvio una respuesta JSON valida. '+resultado.stderr) from e
    if 'error' in datos:
        raise ValueError(datos['error'])
    return datos

def directorio_usuario():
    ruta = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'TablasVerdadGrupo1'
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta

def guardar_historial(peticion, resultado):
    registro = {
        'fecha': datetime.now(BOGOTA).isoformat(timespec='seconds'),
        'entrada': peticion,
        'resultado': resultado
    }
    with (directorio_usuario()/'historial.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(registro, ensure_ascii=False)+'\n')

def leer_historial():
    p = directorio_usuario()/'historial.jsonl'
    if not p.exists(): return []
    registros = []
    for linea in p.read_text(encoding='utf-8').splitlines():
        try: registros.append(json.loads(linea))
        except json.JSONDecodeError: continue
    return registros


def exportar_csv(ruta, datos):
    with Path(ruta).open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';', quoting=csv.QUOTE_MINIMAL)

        writer.writerow(['Fila'] + datos['columnas'])

        writer.writerows(
            [i] + [str(v).upper() for v in fila]
            for i, fila in enumerate(datos['filas'], 1)
        )


def ejecutar_casos():
    casos = json.loads((BASE/'tests'/'casos.json').read_text(encoding='utf-8'))
    resultados = []
    for caso in casos:
        try:
            actual = consultar(caso['entrada'])
            ok = all(actual.get(k)==v for k,v in caso['esperado'].items())
            detalle = 'Correcto' if ok else 'Resultado diferente: '+json.dumps(actual,ensure_ascii=False)
        except Exception as e:
            ok, detalle = False, str(e)
        resultados.append({'id':caso['id'],'fuente':caso['fuente'],'ok':ok,'detalle':detalle})
    return resultados
