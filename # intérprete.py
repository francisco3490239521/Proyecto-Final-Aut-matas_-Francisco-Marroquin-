import re
import os

# ----------------- LEXER -----------------
def lexer(texto):
    tokens = []
    patron_etiqueta = re.compile(r'</?[a-zA-Z]+>')
    patron_id = re.compile(r'[a-zA-Z_][a-zA-Z0-9_]*')
    patron_num = re.compile(r'\d+')
    patron_operador = re.compile(r'[+\-*/=><!]+')
    patron_delimitador = re.compile(r'[;,]')

    idx = 0
    while idx < len(texto):
        if texto[idx].isspace():
            idx += 1
            continue

        # Comentarios
        if texto[idx:idx+4] == '<!--':
            fin = texto.find('-->', idx)
            idx = len(texto) if fin == -1 else fin + 3
            continue

        for patron, tipo in [
            (patron_etiqueta, 'ETIQUETA'),
            (patron_id, 'IDENTIFICADOR'),
            (patron_num, 'NUMERO'),
            (patron_operador, 'OPERADOR'),
            (patron_delimitador, 'DELIMITADOR')
        ]:
            match = patron.match(texto[idx:])
            if match:
                tokens.append((tipo, match.group()))
                idx += len(match.group())
                break
        else:
            tokens.append(('INVALIDO', texto[idx]))
            idx += 1
    return tokens


# ----------------- FUNCIONES AUXILIARES -----------------
def es_parametro_valido(token):
    return token[0] == 'IDENTIFICADOR'


def es_asignacion(tokens):
    """Valida que sea del tipo: variable = expresion"""
    if len(tokens) < 3:
        return False
    if tokens[0][0] != 'IDENTIFICADOR':
        return False
    if tokens[1][0] != 'OPERADOR' or tokens[1][1] != '=':
        return False
    # Revisa que haya algo válido después del '='
    contenido = tokens[2:]
    if not any(t[0] in ['IDENTIFICADOR', 'NUMERO'] for t in contenido):
        return False
    if contenido[-1][0] == 'OPERADOR':
        return False
    return True


def es_condicion_valida(tokens):
    operadores = ['>', '<', '==', '!=', '>=', '<=']
    for i, (t, v) in enumerate(tokens):
        if t == 'OPERADOR' and v in operadores:
            # Debe tener algo a ambos lados
            if i > 0 and i + 1 < len(tokens):
                if tokens[i-1][0] in ['IDENTIFICADOR', 'NUMERO'] and tokens[i+1][0] in ['IDENTIFICADOR', 'NUMERO']:
                    return True
            return False
    return False


# ----------------- PARSER -----------------
def procesar_etiquetas(tokens):
    reporte = {
        'funciones': 0, 'parametros_validos': 0, 'parametros_invalidos': 0,
        'asignaciones_validas': 0, 'asignaciones_invalidas': 0,
        'if_validos': 0, 'if_invalidos': 0,
        'do_validos': 0, 'do_invalidos': 0,
        'condiciones_validas': 0, 'condiciones_invalidas': 0,
        'errores_sintacticos': 0, 'errores_lexicos': 0
    }

    pila = []
    idx = 0

    while idx < len(tokens):
        tipo, valor = tokens[idx]

        # Errores léxicos simples
        if tipo == 'INVALIDO':
            reporte['errores_lexicos'] += 1
            idx += 1
            continue

        if tipo == 'ETIQUETA':
            if valor.startswith('</'):
                tag_cierre = valor[2:-1]
                if pila and pila[-1] == tag_cierre:
                    pila.pop()
                else:
                    reporte['errores_sintacticos'] += 1
                idx += 1
                continue

            # Apertura de etiqueta
            tag = valor[1:-1]
            pila.append(tag)
            idx += 1

            contenido_tokens = []
            contenido_texto = ""
            while idx < len(tokens) and not (tokens[idx][0] == 'ETIQUETA' and tokens[idx][1] == f'</{tag}>'):
                contenido_tokens.append(tokens[idx])
                contenido_texto += tokens[idx][1] + " "
                idx += 1

            # Análisis del contenido
            if tag == 'funcion':
                reporte['funciones'] += 1

            elif tag == 'parametros':
                for t in contenido_tokens:
                    if es_parametro_valido(t):
                        reporte['parametros_validos'] += 1
                    elif t[0] != 'DELIMITADOR':
                        reporte['parametros_invalidos'] += 1

            elif tag == 'asignacion':
                tokens_asig = lexer(contenido_texto.strip())
                if es_asignacion(tokens_asig):
                    reporte['asignaciones_validas'] += 1
                else:
                    reporte['asignaciones_invalidas'] += 1

            elif tag == 'if':
                # Busca si existe cierre </if>
                tiene_cierre = any(t[1] == '</if>' for t in tokens[idx:])
                if not tiene_cierre:
                    reporte['if_invalidos'] += 1
                else:
                    reporte['if_validos'] += 1

            elif tag == 'do':
                tokens_cond = lexer(contenido_texto.strip())
                if es_condicion_valida(tokens_cond):
                    reporte['do_validos'] += 1
                else:
                    reporte['do_invalidos'] += 1

            elif tag == 'condicion':
                tokens_cond = lexer(contenido_texto.strip())
                if es_condicion_valida(tokens_cond):
                    reporte['condiciones_validas'] += 1
                else:
                    reporte['condiciones_invalidas'] += 1

            # Procesar recursivamente
            sub_reporte = procesar_etiquetas(contenido_tokens)
            for k in reporte:
                reporte[k] += sub_reporte[k]

            # Saltar cierre si existe
            if idx < len(tokens) and tokens[idx][0] == 'ETIQUETA' and tokens[idx][1] == f'</{tag}>':
                idx += 1

            # Cerrar etiqueta
            if pila and pila[-1] == tag:
                pila.pop()
        else:
            idx += 1

    # Si quedan etiquetas sin cerrar → error sintáctico
    if pila:
        reporte['errores_sintacticos'] += len(pila)

    return reporte


# ----------------- EJECUCIÓN -----------------
ruta = os.path.join(os.path.dirname(__file__), "entrada.txt")
with open(ruta, "r", encoding="utf-8") as f:
    texto = f.read()

tokens = lexer(texto)
reporte = procesar_etiquetas(tokens)

# ----------------- IMPRIMIR -----------------
print("--- REPORTE DE VALIDACIÓN ---")
for k, v in reporte.items():
    print(f"{k.replace('_', ' ').capitalize()}: {v}")
print("--------------------------------")