#!/usr/bin/env python3
"""
Generador Automático de Casos de Prueba a partir de Gramáticas Libres de Contexto
INFO1148 - Teoría de la Computación - Semestre II-2025
"""

import json
import random
import argparse
import time
from typing import Dict, List, Tuple, Any
import re

class GeneradorCasosPrueba:
    def __init__(self):
        self.gramatica = {}
        self.simbolo_inicial = 'E'
        self.terminales = set()
        self.no_terminales = set()
        self.metricas = {
            'tiempos_generacion': {},
            'total_cadenas': 0,
            'distribucion_categorias': {},
            'longitud_promedio': 0,
            'profundidad_maxima': 0,
            'contador_operadores': {},
            'niveles_mutacion': {}
        }
    
    def cargar_gramatica(self, archivo: str) -> bool:
        """
        Carga una gramática desde un archivo de texto
        Formato esperado:
        E -> E + T | E - T | T
        T -> T * F | T / F | F
        F -> ( E ) | num
        num -> [0-9]+
        """
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                lineas = f.readlines()
            
            self.gramatica = {}
            for linea in lineas:
                linea = linea.strip()
                if not linea or linea.startswith('#'):
                    continue
                
                if '->' in linea:
                    izquierda, derecha = linea.split('->', 1)
                    izquierda = izquierda.strip()
                    producciones = [p.strip() for p in derecha.split('|')]
                    
                    self.gramatica[izquierda] = producciones
                    self.no_terminales.add(izquierda)
                    
                    # Detectar terminales
                    for prod in producciones:
                        for simbolo in prod.split():
                            if (simbolo not in self.gramatica and 
                                not re.match(r'\[.*\]', simbolo) and
                                not simbolo.isupper()):
                                self.terminales.add(simbolo)
            
            # Establecer símbolo inicial (primera regla)
            if self.gramatica:
                self.simbolo_inicial = list(self.gramatica.keys())[0]
            
            print(f"Gramática cargada: {len(self.gramatica)} reglas")
            print(f"Símbolo inicial: {self.simbolo_inicial}")
            return True
            
        except Exception as e:
            print(f"Error cargando gramática: {e}")
            return False
    
    def es_terminal(self, simbolo: str) -> bool:
        """Determina si un símbolo es terminal"""
        return (simbolo not in self.gramatica and 
                not re.match(r'\[.*\]', simbolo))
    
    def expandir_regex(self, regex: str) -> str:
        """Expande una expresión regular a un terminal concreto"""
        if regex == '[0-9]+':
            return str(random.randint(0, 1000))
        elif regex == '[a-z]+':
            return ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', 
                                        k=random.randint(1, 5)))
        else:
            return regex
    
    def derivar_cadena(self, simbolo: str, profundidad: int = 0, 
                      profundidad_max: int = 5) -> str:
        """
        Deriva una cadena válida a partir de un símbolo
        """
        if profundidad > profundidad_max:
            # Forzar terminalización
            if simbolo in self.gramatica:
                producciones = self.gramatica[simbolo]
                # Buscar producción más corta o con terminales
                for prod in producciones:
                    if any(self.es_terminal(s) for s in prod.split()):
                        return self.procesar_produccion(prod, profundidad + 1, profundidad_max)
                return self.procesar_produccion(producciones[0], profundidad + 1, profundidad_max)
        
        if self.es_terminal(simbolo):
            if re.match(r'\[.*\]', simbolo):
                return self.expandir_regex(simbolo)
            return simbolo
        
        if simbolo in self.gramatica:
            producciones = self.gramatica[simbolo]
            produccion = random.choice(producciones)
            return self.procesar_produccion(produccion, profundidad + 1, profundidad_max)
        
        return simbolo
    
    def procesar_produccion(self, produccion: str, profundidad: int, 
                           profundidad_max: int) -> str:
        """Procesa una producción completa"""
        simbolos = produccion.split()
        resultado = []
        for simbolo in simbolos:
            resultado.append(self.derivar_cadena(simbolo, profundidad, profundidad_max))
        return ' '.join(resultado)
    
    def generar_casos_validos(self, cantidad: int, profundidad_max: int = 5) -> List[Dict]:
        """Genera casos de prueba válidos"""
        inicio = time.time()
        casos = []
        
        for i in range(cantidad):
            profundidad_actual = random.randint(1, profundidad_max)
            cadena = self.derivar_cadena(self.simbolo_inicial, 0, profundidad_actual)
            
            # Limpiar espacios múltiples
            cadena = re.sub(r'\s+', ' ', cadena).strip()
            
            caso = {
                'id': f"val_{i+1}",
                'cadena': cadena,
                'categoria': 'valida',
                'longitud': len(cadena),
                'profundidad': profundidad_actual,
                'operadores': self.contar_operadores(cadena)
            }
            casos.append(caso)
        
        tiempo = time.time() - inicio
        self.metricas['tiempos_generacion']['validos'] = tiempo
        self.metricas['distribucion_categorias']['validos'] = cantidad
        
        print(f"Generados {cantidad} casos válidos en {tiempo:.2f}s")
        return casos
    
    def generar_casos_invalidos(self, cantidad: int, 
                               nivel_mutacion: int = 1) -> List[Dict]:
        """Genera casos de prueba inválidos mediante mutación"""
        inicio = time.time()
        
        # Primero generar algunos casos válidos para mutar
        casos_base = self.generar_casos_validos(min(cantidad * 2, 20), 3)
        casos = []
        
        mutaciones = [
            self._mutar_eliminar_operador,
            self._mutar_parentesis_desbalanceados,
            self._mutar_operador_faltante,
            self._mutar_operando_faltante,
            self._mutar_caracter_extra,
            self._mutar_orden_invalido
        ]
        
        for i in range(cantidad):
            if casos_base:
                caso_base = random.choice(casos_base)
                cadena_valida = caso_base['cadena']
            else:
                cadena_valida = self.derivar_cadena(self.simbolo_inicial, 0, 3)
            
            # Aplicar mutación
            mutacion = random.choice(mutaciones)
            cadena_invalida, tipo_error = mutacion(cadena_valida)
            
            caso = {
                'id': f"inv_{i+1}",
                'cadena': cadena_invalida,
                'categoria': 'invalida',
                'tipo_error': tipo_error,
                'cadena_original': cadena_valida,
                'nivel_mutacion': nivel_mutacion
            }
            casos.append(caso)
            
            # Actualizar métricas de mutación
            if tipo_error not in self.metricas['niveles_mutacion']:
                self.metricas['niveles_mutacion'][tipo_error] = 0
            self.metricas['niveles_mutacion'][tipo_error] += 1
        
        tiempo = time.time() - inicio
        self.metricas['tiempos_generacion']['invalidos'] = tiempo
        self.metricas['distribucion_categorias']['invalidos'] = cantidad
        
        print(f"Generados {cantidad} casos inválidos en {tiempo:.2f}s")
        return casos
    
    def _mutar_eliminar_operador(self, cadena: str) -> Tuple[str, str]:
        """Elimina un operador aleatorio"""
        operadores = ['+', '-', '*', '/']
        for op in operadores:
            if op in cadena:
                nueva_cadena = cadena.replace(op, '', 1)
                return nueva_cadena, 'operador_eliminado'
        return cadena + ' @', 'caracter_invalido'  # Fallback
    
    def _mutar_parentesis_desbalanceados(self, cadena: str) -> Tuple[str, str]:
        """Crea paréntesis desbalanceados"""
        if '(' in cadena:
            return cadena.replace('(', '', 1), 'parentesis_desbalanceados'
        elif ')' in cadena:
            return cadena.replace(')', '', 1), 'parentesis_desbalanceados'
        else:
            return cadena + ')', 'parentesis_desbalanceados'
    
    def _mutar_operador_faltante(self, cadena: str) -> Tuple[str, str]:
        """Elimina un operador entre operandos"""
        partes = cadena.split()
        if len(partes) >= 3:
            for i in range(1, len(partes) - 1):
                if partes[i] in ['+', '-', '*', '/']:
                    nuevas_partes = partes[:i] + partes[i+1:]
                    return ' '.join(nuevas_partes), 'operador_faltante'
        return cadena + ' x', 'operando_extra'
    
    def _mutar_operando_faltante(self, cadena: str) -> Tuple[str, str]:
        """Elimina un operando"""
        partes = cadena.split()
        if len(partes) >= 2:
            # Buscar un número o identificador para eliminar
            for i, parte in enumerate(partes):
                if parte.replace('.', '').isdigit() or parte.isalpha():
                    nuevas_partes = partes[:i] + partes[i+1:]
                    return ' '.join(nuevas_partes), 'operando_faltante'
        return cadena, 'sin_cambios'
    
    def _mutar_caracter_extra(self, cadena: str) -> Tuple[str, str]:
        """Añade un carácter extra inválido"""
        caracteres_extra = ['@', '#', '$', '&', '?']
        pos = random.randint(0, len(cadena))
        nueva_cadena = cadena[:pos] + random.choice(caracteres_extra) + cadena[pos:]
        return nueva_cadena, 'caracter_extra'
    
    def _mutar_orden_invalido(self, cadena: str) -> Tuple[str, str]:
        """Cambia el orden de los operadores"""
        if '+' in cadena:
            return cadena.replace('+', '-', 1), 'orden_invalido'
        elif '*' in cadena:
            return cadena.replace('*', '/', 1), 'orden_invalido'
        return cadena + ' +', 'operador_extra'
    
    def generar_casos_extremos(self, cantidad: int, 
                              criterio: str = 'profundidad') -> List[Dict]:
        """Genera casos de prueba extremos"""
        inicio = time.time()
        casos = []
        
        for i in range(cantidad):
            if criterio == 'profundidad':
                cadena = self.derivar_cadena(self.simbolo_inicial, 0, 10)  # Alta profundidad
            elif criterio == 'longitud':
                # Forzar cadena larga
                cadena = self._generar_cadena_larga()
            elif criterio == 'complejidad':
                cadena = self._generar_cadena_compleja()
            else:
                cadena = self.derivar_cadena(self.simbolo_inicial, 0, 7)
            
            cadena = re.sub(r'\s+', ' ', cadena).strip()
            
            caso = {
                'id': f"ext_{i+1}",
                'cadena': cadena,
                'categoria': 'extremo',
                'criterio_extremo': criterio,
                'longitud': len(cadena),
                'profundidad': 8 if criterio == 'profundidad' else 5,
                'operadores': self.contar_operadores(cadena)
            }
            casos.append(caso)
        
        tiempo = time.time() - inicio
        self.metricas['tiempos_generacion']['extremos'] = tiempo
        self.metricas['distribucion_categorias']['extremos'] = cantidad
        
        print(f"Generados {cantidad} casos extremos en {tiempo:.2f}s")
        return casos
    
    def _generar_cadena_larga(self) -> str:
        """Genera una cadena especialmente larga"""
        # Forzar múltiples operaciones
        cadena = self.derivar_cadena(self.simbolo_inicial, 0, 3)
        for _ in range(3):
            cadena += " + " + self.derivar_cadena(self.simbolo_inicial, 0, 3)
        return cadena
    
    def _generar_cadena_compleja(self) -> str:
        """Genera una cadena con alta complejidad de operadores"""
        # Forzar uso de múltiples tipos de operadores y paréntesis
        cadena = "( " + self.derivar_cadena(self.simbolo_inicial, 0, 4) + " )"
        cadena += " * " + "( " + self.derivar_cadena(self.simbolo_inicial, 0, 4) + " )"
        cadena += " / " + self.derivar_cadena(self.simbolo_inicial, 0, 3)
        return cadena
    
    def contar_operadores(self, cadena: str) -> Dict[str, int]:
        """Cuenta los operadores en una cadena"""
        operadores = {'+': 0, '-': 0, '*': 0, '/': 0, '(': 0, ')': 0}
        for op in operadores:
            operadores[op] = cadena.count(op)
        
        # Actualizar métricas globales
        for op, count in operadores.items():
            if op not in self.metricas['contador_operadores']:
                self.metricas['contador_operadores'][op] = 0
            self.metricas['contador_operadores'][op] += count
        
        return operadores
    
    def calcular_metricas_finales(self, todos_casos: List[Dict]):
        """Calcula métricas finales del proceso"""
        self.metricas['total_cadenas'] = len(todos_casos)
        
        # Longitud promedio
        longitudes = [c['longitud'] for c in todos_casos if 'longitud' in c]
        if longitudes:
            self.metricas['longitud_promedio'] = sum(longitudes) / len(longitudes)
        
        # Profundidad máxima
        profundidades = [c['profundidad'] for c in todos_casos if 'profundidad' in c]
        if profundidades:
            self.metricas['profundidad_maxima'] = max(profundidades)
    
    def exportar_json(self, casos: List[Dict], archivo_salida: str):
        """Exporta los casos y métricas a formato JSON"""
        resultado = {
            'metadata': {
                'gramatica_cargada': len(self.gramatica) > 0,
                'simbolo_inicial': self.simbolo_inicial,
                'total_reglas': len(self.gramatica),
                'fecha_generacion': time.strftime('%Y-%m-%d %H:%M:%S')
            },
            'casos': casos,
            'metricas': self.metricas
        }
        
        with open(archivo_salida, 'w', encoding='utf-8') as f:
            json.dump(resultado, f, indent=2, ensure_ascii=False)
        
        print(f"Resultados exportados a {archivo_salida}")

def main():
    parser = argparse.ArgumentParser(description='Generador de Casos de Prueba desde Gramática')
    parser.add_argument('-g', '--gramatica', required=True, help='Archivo de gramática .txt')
    parser.add_argument('-o', '--output', default='casos_prueba.json', help='Archivo de salida JSON')
    parser.add_argument('-v', '--validos', type=int, default=10, help='Número de casos válidos')
    parser.add_argument('-i', '--invalidos', type=int, default=5, help='Número de casos inválidos')
    parser.add_argument('-e', '--extremos', type=int, default=3, help='Número de casos extremos')
    parser.add_argument('-p', '--profundidad', type=int, default=5, help='Profundidad máxima')
    parser.add_argument('-t', '--tiempo', action='store_true', help='Mostrar métricas de tiempo')
    
    args = parser.parse_args()
    
    # Inicializar generador
    generador = GeneradorCasosPrueba()
    
    # Cargar gramática
    if not generador.cargar_gramatica(args.gramatica):
        return
    
    # Generar casos
    todos_casos = []
    
    if args.validos > 0:
        casos_validos = generador.generar_casos_validos(args.validos, args.profundidad)
        todos_casos.extend(casos_validos)
    
    if args.invalidos > 0:
        casos_invalidos = generador.generar_casos_invalidos(args.invalidos)
        todos_casos.extend(casos_invalidos)
    
    if args.extremos > 0:
        casos_extremos = generador.generar_casos_extremos(args.extremos, 'profundidad')
        todos_casos.extend(casos_extremos)
    
    # Calcular métricas finales
    generador.calcular_metricas_finales(todos_casos)
    
    # Exportar resultados
    generador.exportar_json(todos_casos, args.output)
    
    # Mostrar resumen
    print("\n" + "="*50)
    print("RESUMEN DE GENERACIÓN")
    print("="*50)
    print(f"Total casos generados: {generador.metricas['total_cadenas']}")
    print(f"Distribución: {generador.metricas['distribucion_categorias']}")
    print(f"Longitud promedio: {generador.metricas['longitud_promedio']:.1f}")
    print(f"Profundidad máxima: {generador.metricas['profundidad_maxima']}")
    print(f"Operadores generados: {generador.metricas['contador_operadores']}")
    
    if args.tiempo:
        print(f"Tiempos de generación: {generador.metricas['tiempos_generacion']}")

if __name__ == "__main__":
    main()