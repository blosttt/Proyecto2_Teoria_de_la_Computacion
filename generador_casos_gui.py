import sys
import json
import random
import time
import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import Dict, List, Tuple, Any

# Aumentar límite de recursión para casos extremos
sys.setrecursionlimit(5000)

class GeneradorCasosPrueba:
    """Generador de casos de prueba desde gramáticas"""
    
    def __init__(self):
        self.gramatica = {}
        self.simbolo_inicial = 'E'
        self.terminales = set()
        self.no_terminales = set()
        self.operadores = ['+', '-', '*', '/', '(', ')']
        self.reiniciar_metricas()

    def reiniciar_metricas(self):
        """Reinicia todas las métricas según especificaciones del proyecto"""
        self.metricas = {
            'tiempos_generacion': {},
            'total_cadenas': 0,
            'distribucion_categorias': {},
            'longitud_promedio': 0,
            'longitud_minima': 0,
            'longitud_maxima': 0,
            'profundidad_maxima': 0,
            'profundidad_promedio': 0,
            'profundidad_minima': 0,
            'contador_operadores': {op: 0 for op in self.operadores},
            'tipos_mutacion': {},
            'criterios_extremos': {}
        }

    def cargar_gramatica(self, archivo: str) -> bool:
        """Carga gramática desde archivo"""
        try:
            with open(archivo, 'r', encoding='utf-8') as f:
                lineas = f.readlines()
            
            self.gramatica = {}
            self.no_terminales = set()
            
            for linea in lineas:
                linea = linea.strip()
                if not linea or linea.startswith('#'):
                    continue
                
                if '->' in linea:
                    izq, der = linea.split('->', 1)
                    izq = izq.strip()
                    producciones = [p.strip() for p in der.split('|')]
                    self.gramatica[izq] = producciones
                    self.no_terminales.add(izq)
            
            if self.gramatica:
                self.simbolo_inicial = list(self.gramatica.keys())[0]
                return True
            return False
            
        except Exception as e:
            print(f"Error al cargar gramática: {e}")
            return False

    def es_terminal(self, simbolo: str) -> bool:
        """Verifica si un símbolo es terminal"""
        if re.match(r'\[.*\]', simbolo):
            return True
        return simbolo not in self.gramatica

    def expandir_regex(self, regex: str) -> str:
        """Expande expresiones regulares a valores concretos"""
        if regex == '[0-9]+':
            return str(random.randint(0, 100))
        return regex

    def derivar_cadena(self, simbolo: str, profundidad: int = 0, 
                      profundidad_max: int = 5) -> Tuple[str, int]:
        """Deriva una cadena desde un símbolo"""
        
        # Caso terminal
        if self.es_terminal(simbolo):
            texto = self.expandir_regex(simbolo) if '[' in simbolo else simbolo
            return texto, 0
        
        # Control de profundidad
        if profundidad >= profundidad_max:
            if simbolo in self.gramatica:
                producciones = self.gramatica[simbolo]
                # Elegir producción más simple
                mejor = min(producciones, key=lambda p: sum(1 for s in p.split() if s in self.gramatica))
                simbolos = mejor.split()
                resultado = []
                for s in simbolos:
                    if self.es_terminal(s):
                        resultado.append(self.expandir_regex(s) if '[' in s else s)
                    else:
                        resultado.append(str(random.randint(1, 50)))
                return ' '.join(resultado), profundidad_max
            return str(random.randint(1, 50)), profundidad_max
        
        # Derivación normal
        if simbolo in self.gramatica:
            producciones = self.gramatica[simbolo]
            
            # Preferir producciones no recursivas si estamos profundos
            if profundidad > profundidad_max // 2:
                no_recursivas = [p for p in producciones if simbolo not in p]
                if no_recursivas:
                    produccion = random.choice(no_recursivas)
                else:
                    produccion = random.choice(producciones)
            else:
                produccion = random.choice(producciones)
            
            simbolos = produccion.split()
            resultado = []
            max_prof = 0
            
            for s in simbolos:
                texto, prof = self.derivar_cadena(s, profundidad + 1, profundidad_max)
                resultado.append(texto)
                max_prof = max(max_prof, prof)
            
            return ' '.join(resultado), max_prof + 1
        
        return simbolo, 0

    def generar_casos_validos(self, cantidad: int, profundidad_max: int) -> List[Dict]:
        """Genera casos válidos"""
        casos = []
        inicio = time.time()
        
        for i in range(cantidad):
            try:
                prof_obj = random.randint(1, profundidad_max)
                cadena, prof = self.derivar_cadena(self.simbolo_inicial, 0, prof_obj)
                cadena = re.sub(r'\s+', ' ', cadena).strip()
                
                if cadena:
                    casos.append({
                        'id': f"val_{i+1}",
                        'cadena': cadena,
                        'categoria': 'valida',
                        'longitud': len(cadena),
                        'profundidad': prof,
                        'operadores': self.contar_operadores(cadena)
                    })
            except:
                continue
        
        tiempo = time.time() - inicio
        self.metricas['tiempos_generacion']['validos'] = tiempo
        self.metricas['distribucion_categorias']['validos'] = len(casos)
        
        return casos

    def generar_casos_invalidos(self, cantidad: int, casos_base: List[Dict]) -> List[Dict]:
        """Genera casos inválidos mediante 6 estrategias de mutación según el proyecto"""
        casos = []
        inicio = time.time()
        
        # 6 estrategias de mutación requeridas
        def mutar_eliminar_operador(s):
            """Elimina un operador aritmético"""
            for op in ['+', '-', '*', '/']:
                if op in s:
                    return (s.replace(op, '', 1), 'operador_eliminado')
            return (s + ' @', 'caracter_invalido')
        
        def mutar_parentesis_desbalanceado(s):
            """Crea paréntesis desbalanceados"""
            if '(' in s:
                return (s.replace('(', '', 1), 'parentesis_desbalanceado')
            elif ')' in s:
                return (s.replace(')', '', 1), 'parentesis_desbalanceado')
            return (s + ')', 'parentesis_desbalanceado')
        
        def mutar_operador_faltante(s):
            """Elimina operador entre operandos"""
            partes = s.split()
            if len(partes) >= 3:
                for i in range(1, len(partes) - 1):
                    if partes[i] in ['+', '-', '*', '/']:
                        return (' '.join(partes[:i] + partes[i+1:]), 'operador_faltante')
            return (s + ' 5 5', 'operandos_consecutivos')
        
        def mutar_operando_faltante(s):
            """Elimina un operando"""
            partes = s.split()
            if len(partes) >= 2:
                for i, parte in enumerate(partes):
                    if parte.replace('.', '').isdigit():
                        return (' '.join(partes[:i] + partes[i+1:]), 'operando_faltante')
            return (s.replace(s.split()[0], '', 1) if s.split() else s, 'operando_faltante')
        
        def mutar_caracter_invalido(s):
            """Inserta carácter inválido"""
            caracteres = ['@', '#', '$', '&', '?', '!', '^']
            pos = random.randint(0, len(s))
            return (s[:pos] + random.choice(caracteres) + s[pos:], 'caracter_invalido')
        
        def mutar_orden_incorrecto(s):
            """Altera el orden de operadores o tokens"""
            partes = s.split()
            if len(partes) >= 3:
                # Intercambiar operador con operando
                for i in range(len(partes) - 1):
                    if partes[i] in ['+', '-', '*', '/'] and i + 1 < len(partes):
                        partes[i], partes[i+1] = partes[i+1], partes[i]
                        return (' '.join(partes), 'orden_incorrecto')
            return (s + ' + *', 'operadores_consecutivos')
        
        mutaciones = [
            mutar_eliminar_operador,
            mutar_parentesis_desbalanceado,
            mutar_operador_faltante,
            mutar_operando_faltante,
            mutar_caracter_invalido,
            mutar_orden_incorrecto
        ]
        
        for i in range(cantidad):
            try:
                if casos_base:
                    base = random.choice(casos_base)['cadena']
                else:
                    base = "1 + 1"
                
                func_mutacion = random.choice(mutaciones)
                cadena_mutada, tipo = func_mutacion(base)
                
                casos.append({
                    'id': f"inv_{i+1}",
                    'cadena': cadena_mutada,
                    'categoria': 'invalida',
                    'tipo_error': tipo,
                    'cadena_original': base,
                    'longitud': len(cadena_mutada)
                })
                
                # Actualizar métrica de tipos de mutación
                if tipo not in self.metricas['tipos_mutacion']:
                    self.metricas['tipos_mutacion'][tipo] = 0
                self.metricas['tipos_mutacion'][tipo] += 1
                
            except Exception as e:
                print(f"Error en mutación {i}: {e}")
                continue
        
        tiempo = time.time() - inicio
        self.metricas['tiempos_generacion']['invalidos'] = tiempo
        self.metricas['distribucion_categorias']['invalidos'] = len(casos)
        
        return casos

    def generar_casos_extremos(self, cantidad: int) -> List[Dict]:
        """Genera casos extremos con 3 criterios diferentes según especificaciones"""
        casos = []
        inicio = time.time()
        
        # Distribuir casos entre los 3 criterios
        criterios = ['profundidad', 'longitud', 'complejidad']
        
        for i in range(cantidad):
            try:
                criterio = criterios[i % len(criterios)]
                
                if criterio == 'profundidad':
                    # Alta profundidad de derivación
                    prof_alta = min(10, sys.getrecursionlimit() // 500)
                    cadena, prof = self.derivar_cadena(self.simbolo_inicial, 0, prof_alta)
                    
                elif criterio == 'longitud':
                    # Cadena larga con múltiples operaciones
                    cadena, prof = self.derivar_cadena(self.simbolo_inicial, 0, 4)
                    for _ in range(3):
                        temp, _ = self.derivar_cadena(self.simbolo_inicial, 0, 3)
                        cadena += " + " + temp
                    
                else:  # complejidad
                    # Alta complejidad: múltiples operadores y paréntesis anidados
                    temp1, _ = self.derivar_cadena(self.simbolo_inicial, 0, 5)
                    temp2, _ = self.derivar_cadena(self.simbolo_inicial, 0, 5)
                    temp3, _ = self.derivar_cadena(self.simbolo_inicial, 0, 4)
                    cadena = f"( {temp1} ) * ( {temp2} ) / {temp3}"
                    prof = 6
                
                cadena = re.sub(r'\s+', ' ', cadena).strip()
                
                if cadena:
                    casos.append({
                        'id': f"ext_{i+1}",
                        'cadena': cadena,
                        'categoria': 'extremo',
                        'criterio_extremo': criterio,
                        'longitud': len(cadena),
                        'profundidad': prof,
                        'operadores': self.contar_operadores(cadena)
                    })
                    
                    # Actualizar métrica de criterios extremos
                    if criterio not in self.metricas['criterios_extremos']:
                        self.metricas['criterios_extremos'][criterio] = 0
                    self.metricas['criterios_extremos'][criterio] += 1
                    
            except Exception as e:
                print(f"Error generando extremo {i}: {e}")
                continue
        
        tiempo = time.time() - inicio
        self.metricas['tiempos_generacion']['extremos'] = tiempo
        self.metricas['distribucion_categorias']['extremos'] = len(casos)
        
        return casos

    def contar_operadores(self, cadena: str) -> Dict:
        """Cuenta operadores en una cadena"""
        conteo = {}
        for op in self.operadores:
            count = cadena.count(op)
            conteo[op] = count
            self.metricas['contador_operadores'][op] += count
        return conteo

    def calcular_metricas_finales(self, todos_casos: List[Dict]):
        """Calcula métricas finales completas según requisitos del proyecto"""
        self.metricas['total_cadenas'] = len(todos_casos)
        
        if todos_casos:
            # Longitudes
            longitudes = [c.get('longitud', 0) for c in todos_casos]
            if longitudes:
                self.metricas['longitud_promedio'] = sum(longitudes) / len(longitudes)
                self.metricas['longitud_minima'] = min(longitudes)
                self.metricas['longitud_maxima'] = max(longitudes)
            
            # Profundidades
            profundidades = [c.get('profundidad', 0) for c in todos_casos if 'profundidad' in c]
            if profundidades:
                self.metricas['profundidad_maxima'] = max(profundidades)
                self.metricas['profundidad_promedio'] = sum(profundidades) / len(profundidades)
                self.metricas['profundidad_minima'] = min(profundidades)


class InterfazGrafica:
    """Interfaz gráfica principal"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Generador de Casos de Prueba - INFO1148")
        self.root.geometry("850x700")
        self.root.resizable(True, True)
        
        self.generador = GeneradorCasosPrueba()
        self.resultados = []
        
        self.crear_widgets()

    def crear_widgets(self):
        """Crea todos los widgets de la interfaz"""
        
        # Frame superior - Carga de archivo
        frame_carga = tk.Frame(self.root, bg='#f0f0f0', pady=10)
        frame_carga.pack(fill='x', padx=10, pady=5)
        
        tk.Button(
            frame_carga,
            text="📂 1. Cargar Gramática",
            command=self.cargar_gramatica,
            bg='#4CAF50',
            fg='white',
            font=('Arial', 10, 'bold'),
            width=20
        ).pack(side='left', padx=5)
        
        self.lbl_estado = tk.Label(
            frame_carga,
            text="Sin gramática cargada",
            bg='#f0f0f0',
            fg='red',
            font=('Arial', 10)
        )
        self.lbl_estado.pack(side='left', padx=10)
        
        # Frame de configuración
        frame_config = tk.LabelFrame(
            self.root,
            text="⚙️ Configuración",
            font=('Arial', 10, 'bold'),
            padx=10,
            pady=10
        )
        frame_config.pack(fill='x', padx=10, pady=5)
        
        # Grid de configuración
        tk.Label(frame_config, text="Casos Válidos:", font=('Arial', 9)).grid(row=0, column=0, sticky='e', padx=5)
        self.ent_validos = tk.Entry(frame_config, width=10)
        self.ent_validos.insert(0, "20")
        self.ent_validos.grid(row=0, column=1, padx=5)
        
        tk.Label(frame_config, text="Casos Inválidos:", font=('Arial', 9)).grid(row=0, column=2, sticky='e', padx=5)
        self.ent_invalidos = tk.Entry(frame_config, width=10)
        self.ent_invalidos.insert(0, "10")
        self.ent_invalidos.grid(row=0, column=3, padx=5)
        
        tk.Label(frame_config, text="Casos Extremos:", font=('Arial', 9)).grid(row=1, column=0, sticky='e', padx=5)
        self.ent_extremos = tk.Entry(frame_config, width=10)
        self.ent_extremos.insert(0, "5")
        self.ent_extremos.grid(row=1, column=1, padx=5)
        
        tk.Label(frame_config, text="Profundidad Máx:", font=('Arial', 9)).grid(row=1, column=2, sticky='e', padx=5)
        self.ent_profundidad = tk.Entry(frame_config, width=10)
        self.ent_profundidad.insert(0, "5")
        self.ent_profundidad.grid(row=1, column=3, padx=5)
        
        # Botón de generación
        tk.Button(
            self.root,
            text="⚡ 2. GENERAR Y VER REPORTE",
            command=self.ejecutar_generacion,
            bg='#2196F3',
            fg='white',
            font=('Arial', 12, 'bold'),
            height=2
        ).pack(fill='x', padx=50, pady=10)
        
        # Área de resultados
        frame_resultados = tk.LabelFrame(
            self.root,
            text="📊 Resultados",
            font=('Arial', 10, 'bold'),
            padx=5,
            pady=5
        )
        frame_resultados.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.txt_resultados = scrolledtext.ScrolledText(
            frame_resultados,
            width=80,
            height=25,
            font=('Courier', 9),
            wrap=tk.WORD
        )
        self.txt_resultados.pack(fill='both', expand=True)
        
        # Botón de exportación
        tk.Button(
            self.root,
            text="💾 3. Exportar a JSON",
            command=self.exportar_json,
            bg='#FF9800',
            fg='white',
            font=('Arial', 10, 'bold')
        ).pack(fill='x', padx=50, pady=10)

    def cargar_gramatica(self):
        """Carga archivo de gramática"""
        archivo = filedialog.askopenfilename(
            title="Seleccionar archivo de gramática",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")]
        )
        
        if archivo:
            if self.generador.cargar_gramatica(archivo):
                nombre = archivo.split('/')[-1].split('\\')[-1]
                self.lbl_estado.config(text=f"✓ {nombre}", fg='green')
                messagebox.showinfo("Éxito", "Gramática cargada correctamente")
            else:
                messagebox.showerror("Error", "No se pudo cargar la gramática")

    def ejecutar_generacion(self):
        """Ejecuta la generación de casos"""
        
        # Validar que haya gramática
        if not self.generador.gramatica:
            messagebox.showwarning("Atención", "Primero debes cargar una gramática")
            return
        
        # Limpiar resultados anteriores
        self.txt_resultados.delete(1.0, tk.END)
        self.txt_resultados.insert(tk.END, "⏳ Generando casos de prueba...\n\n")
        self.root.update()
        
        try:
            # Leer configuración
            n_validos = int(self.ent_validos.get())
            n_invalidos = int(self.ent_invalidos.get())
            n_extremos = int(self.ent_extremos.get())
            profundidad = int(self.ent_profundidad.get())
            
            # Validar valores
            if n_validos < 0 or n_invalidos < 0 or n_extremos < 0 or profundidad < 1:
                messagebox.showerror("Error", "Los valores deben ser positivos")
                self.txt_resultados.delete(1.0, tk.END)
                return
            
        except ValueError:
            messagebox.showerror("Error", "Todos los campos deben ser números")
            self.txt_resultados.delete(1.0, tk.END)
            return
        
        # Reiniciar métricas
        self.generador.reiniciar_metricas()
        self.resultados = []
        
        try:
            # Generar casos válidos
            self.txt_resultados.insert(tk.END, f"Generando {n_validos} casos válidos...\n")
            self.root.update()
            validos = self.generador.generar_casos_validos(n_validos, profundidad)
            self.resultados.extend(validos)
            self.txt_resultados.insert(tk.END, f"✓ {len(validos)} casos válidos generados\n\n")
            self.root.update()
            
            # Generar casos extremos
            self.txt_resultados.insert(tk.END, f"Generando {n_extremos} casos extremos...\n")
            self.root.update()
            extremos = self.generador.generar_casos_extremos(n_extremos)
            self.resultados.extend(extremos)
            self.txt_resultados.insert(tk.END, f"✓ {len(extremos)} casos extremos generados\n\n")
            self.root.update()
            
            # Generar casos inválidos
            self.txt_resultados.insert(tk.END, f"Generando {n_invalidos} casos inválidos...\n")
            self.root.update()
            invalidos = self.generador.generar_casos_invalidos(n_invalidos, validos)
            self.resultados.extend(invalidos)
            self.txt_resultados.insert(tk.END, f"✓ {len(invalidos)} casos inválidos generados\n\n")
            self.root.update()
            
            # Calcular métricas
            self.generador.calcular_metricas_finales(self.resultados)
            
            # Mostrar reporte
            self.mostrar_reporte()
            
            messagebox.showinfo("Completado", f"Generación exitosa: {len(self.resultados)} casos totales")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error durante la generación:\n{str(e)}")
            self.txt_resultados.insert(tk.END, f"\n❌ ERROR: {str(e)}\n")

    def mostrar_reporte(self):
        """Muestra el reporte de métricas"""
        m = self.generador.metricas
        
        self.txt_resultados.insert(tk.END, "="*70 + "\n")
        self.txt_resultados.insert(tk.END, "📊 REPORTE DE MÉTRICAS\n")
        self.txt_resultados.insert(tk.END, "="*70 + "\n\n")
        
        self.txt_resultados.insert(tk.END, f"Total de casos generados: {m['total_cadenas']}\n")
        self.txt_resultados.insert(tk.END, f"Distribución por categoría: {m['distribucion_categorias']}\n\n")
        
        # Métricas de longitud
        self.txt_resultados.insert(tk.END, "📏 Longitudes:\n")
        self.txt_resultados.insert(tk.END, f"  Promedio: {m.get('longitud_promedio', 0):.2f} caracteres\n")
        self.txt_resultados.insert(tk.END, f"  Mínima: {m.get('longitud_minima', 0)} caracteres\n")
        self.txt_resultados.insert(tk.END, f"  Máxima: {m.get('longitud_maxima', 0)} caracteres\n\n")
        
        # Métricas de profundidad
        self.txt_resultados.insert(tk.END, "📊 Profundidades:\n")
        self.txt_resultados.insert(tk.END, f"  Máxima: {m.get('profundidad_maxima', 0)}\n")
        self.txt_resultados.insert(tk.END, f"  Promedio: {m.get('profundidad_promedio', 0):.2f}\n")
        self.txt_resultados.insert(tk.END, f"  Mínima: {m.get('profundidad_minima', 0)}\n\n")
        
        # Operadores
        self.txt_resultados.insert(tk.END, "⚙️ Operadores generados:\n")
        for op, count in m['contador_operadores'].items():
            if count > 0:
                self.txt_resultados.insert(tk.END, f"  {op}: {count}\n")
        
        # Tipos de mutación
        if m.get('tipos_mutacion'):
            self.txt_resultados.insert(tk.END, "\n🔄 Tipos de mutación aplicados:\n")
            for tipo, count in m['tipos_mutacion'].items():
                self.txt_resultados.insert(tk.END, f"  {tipo}: {count}\n")
        
        # Criterios extremos
        if m.get('criterios_extremos'):
            self.txt_resultados.insert(tk.END, "\n⚡ Criterios de casos extremos:\n")
            for criterio, count in m['criterios_extremos'].items():
                self.txt_resultados.insert(tk.END, f"  {criterio}: {count}\n")
        
        # Tiempos
        self.txt_resultados.insert(tk.END, f"\n⏱️ Tiempos de generación:\n")
        tiempo_total = sum(m['tiempos_generacion'].values())
        for tipo, tiempo in m['tiempos_generacion'].items():
            self.txt_resultados.insert(tk.END, f"  {tipo}: {tiempo:.4f}s\n")
        self.txt_resultados.insert(tk.END, f"  TOTAL: {tiempo_total:.4f}s\n")
        
        self.txt_resultados.insert(tk.END, "\n" + "="*70 + "\n")
        self.txt_resultados.insert(tk.END, "📝 EJEMPLOS DE CASOS GENERADOS\n")
        self.txt_resultados.insert(tk.END, "="*70 + "\n\n")
        
        for caso in self.resultados[:10]:
            cat = caso.get('categoria', 'desconocida')
            cadena = caso.get('cadena', '')
            self.txt_resultados.insert(tk.END, f"[{cat.upper()}] {cadena}\n")

    def exportar_json(self):
        """Exporta resultados a JSON"""
        if not self.resultados:
            messagebox.showwarning("Atención", "No hay resultados para exportar")
            return
        
        archivo = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Todos", "*.*")]
        )
        
        if archivo:
            try:
                datos = {
                    'metadata': {
                        'gramatica_cargada': True,
                        'simbolo_inicial': self.generador.simbolo_inicial,
                        'total_reglas': len(self.generador.gramatica),
                        'fecha_generacion': time.strftime('%Y-%m-%d %H:%M:%S')
                    },
                    'casos': self.resultados,
                    'metricas': self.generador.metricas
                }
                
                with open(archivo, 'w', encoding='utf-8') as f:
                    json.dump(datos, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("Éxito", f"Exportado: {len(self.resultados)} casos")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo exportar:\n{str(e)}")


def main():
    """Función principal"""
    try:
        root = tk.Tk()
        app = InterfazGrafica(root)
        root.mainloop()
    except Exception as e:
        print(f"Error fatal: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
