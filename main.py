import re
import os

# ----------------- FUNCIONES AUXILIARES -----------------
def es_parametro_valido(token, linea, reporte):
    if re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', token) or re.match(r'^\d+$', token):
        return True
    else:
        reporte['errores_lexicos'] += 1
        print(f"Error léxico en la línea {linea}: Parámetro inválido '{token}'")
        return False

def es_asignacion(linea, reporte, num_linea):
    linea = linea.strip()
    if not linea.endswith(';'):
        linea += ';'

    partes = re.split(r'=', linea[:-1])
    if len(partes) != 2:
        reporte['errores_sintacticos'] += 1
        print(f"Error sintáctico en la línea {num_linea}: Asignación mal formada '{linea}'")
        return False

    izq, der = partes
    izq = izq.strip()
    der = der.strip()

    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', izq):
        reporte['errores_lexicos'] += 1
        print(f"Error léxico en la línea {num_linea}: Identificador inválido '{izq}'")
        return False

    if not re.match(r'^[a-zA-Z0-9_ +\-*/()]+$', der):
        reporte['errores_lexicos'] += 1
        print(f"Error léxico en la línea {num_linea}: Expresión inválida '{der}'")
        return False

    return True

def es_condicion_valida(condicion, reporte, num_linea):
    condicion = condicion.strip()
    partes = re.split(r'(?:\&\&|\|\|)', condicion)

    for parte in partes:
        parte = parte.strip()
        if not re.search(r'[<>!=]=?|==', parte):
            reporte['errores_sintacticos'] += 1
            print(f"Error sintáctico en la línea {num_linea}: Condición mal formada '{parte}'")
            return False
        if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*\s*[<>!=]=?\s*[a-zA-Z0-9_]+$', parte):
            reporte['errores_lexicos'] += 1
            print(f"Error léxico en la línea {num_linea}: Condición inválida '{parte}'")
            return False
    return True

# ----------------- LIMPIEZA DE CODIGO -----------------
def limpiar_codigo(codigo):
    """Elimina recursivamente bloques <if> y <do> dentro de <codigo>"""
    while True:
        nuevo_codigo = re.sub(r'<if>.*?</if>', '', codigo, flags=re.DOTALL)
        nuevo_codigo = re.sub(r'<do>.*?</do>', '', nuevo_codigo, flags=re.DOTALL)
        if nuevo_codigo == codigo:
            break
        codigo = nuevo_codigo
    return codigo

# ----------------- PARSER -----------------
def procesar_bloque(texto):
    reporte = {
        'funciones': 0,
        'parametros_validos': 0,
        'parametros_invalidos': 0,
        'asignaciones_validas': 0,
        'asignaciones_invalidas': 0,
        'if_validos': 0,
        'if_invalidos': 0,
        'do_validos': 0,
        'do_invalidos': 0,
        'condiciones_validas': 0,
        'condiciones_invalidas': 0,
        'errores_lexicos': 0,
        'errores_sintacticos': 0
    }

    funciones = re.findall(r'<funcion>(.*?)</funcion>', texto, re.DOTALL)
    reporte['funciones'] = len(funciones)
    num_linea = 1

    for f in funciones:
        # ----- PARÁMETROS -----
        parametros = re.findall(r'<parametros>(.*?)</parametros>', f, re.DOTALL)
        for p_block in parametros:
            for p in p_block.split(','):
                p = p.strip()
                if p:
                    if es_parametro_valido(p, num_linea, reporte):
                        reporte['parametros_validos'] += 1
                    else:
                        reporte['parametros_invalidos'] += 1

        # ----- CODIGO -----
        bloques_codigo = re.findall(r'<codigo>(.*?)</codigo>', f, re.DOTALL)
        for c_block in bloques_codigo:
            bloque_filtrado = limpiar_codigo(c_block)
            lineas = [l.strip() for l in bloque_filtrado.split(';') if l.strip()]
            for linea in lineas:
                # Contamos solo asignaciones fuera de bloques <if> y <do>
                if '=' in linea and not linea.startswith('<'):
                    if es_asignacion(linea+';', reporte, num_linea):
                        reporte['asignaciones_validas'] += 1
                    else:
                        reporte['asignaciones_invalidas'] += 1

        # ----- IF -----
        bloques_if = re.findall(r'<if>(.*?)</if>', f, re.DOTALL)
        for if_block in bloques_if:
            condiciones = re.findall(r'<condicion>(.*?)</condicion>', if_block, re.DOTALL)
            todo_valido = True
            for cond in condiciones:
                c = cond.strip()
                if es_condicion_valida(c, reporte, num_linea):
                    reporte['condiciones_validas'] += 1
                else:
                    reporte['condiciones_invalidas'] += 1
                    todo_valido = False
            if todo_valido:
                reporte['if_validos'] += 1
            else:
                reporte['if_invalidos'] += 1

        # ----- DO -----
        bloques_do = re.findall(r'<do>(.*?)</do>', f, re.DOTALL)
        for do_block in bloques_do:
            condicion = re.search(r'<condicion>(.*?)</condicion>', do_block, re.DOTALL)
            if condicion:
                c = condicion.group(1).strip()
                if es_condicion_valida(c, reporte, num_linea):
                    reporte['condiciones_validas'] += 1
                    reporte['do_validos'] += 1
                else:
                    reporte['condiciones_invalidas'] += 1
                    reporte['do_invalidos'] += 1
            else:
                reporte['do_invalidos'] += 1

        num_linea += 1

    return reporte

# ----------------- MAIN -----------------
if __name__ == "__main__":
    ruta = os.path.join(os.path.dirname(__file__), "entrada.txt")
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            texto = f.read()
    except FileNotFoundError:
        print(f"Error: El archivo {ruta} no se encontró.")
        exit(1)

    reporte = procesar_bloque(texto)

    # ----- IMPRIMIR REPORTE -----
    print("--- REPORTE DE VALIDACIÓN ---")
    print(f"Funciones: {reporte['funciones']}")
    print(f"Parámetros válidos: {reporte['parametros_validos']}")
    print(f"Parámetros inválidos: {reporte['parametros_invalidos']}")
    print(f"Asignaciones válidas: {reporte['asignaciones_validas']}")
    print(f"Asignaciones inválidas: {reporte['asignaciones_invalidas']}")
    print(f"If válidos: {reporte['if_validos']}")
    print(f"If inválidos: {reporte['if_invalidos']}")
    print(f"Do válidos: {reporte['do_validos']}")
    print(f"Do inválidos: {reporte['do_invalidos']}")
    print(f"Condiciones válidas: {reporte['condiciones_validas']}")
    print(f"Condiciones inválidas: {reporte['condiciones_invalidas']}")
    print(f"Errores léxicos: {reporte['errores_lexicos']}")
    print(f"Errores sintácticos: {reporte['errores_sintacticos']}")
    print("--------------------------------")