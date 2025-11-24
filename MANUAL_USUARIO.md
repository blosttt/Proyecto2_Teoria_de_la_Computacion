# 📖 Manual de Usuario - Generador de Casos de Prueba

## ¿Qué hace este programa?

Genera automáticamente casos de prueba para expresiones matemáticas. Es como un profesor que crea ejercicios: algunos correctos, algunos con errores, y algunos muy complejos.

---

## 🚀 Cómo Empezar (Paso a Paso)

### 1️⃣ Abrir el Programa

**Opción A - Doble clic:**
- Busca el archivo `generador_casos_gui.py`
- Haz **doble clic** sobre él
- Se abrirá una ventana automáticamente

**Opción B - Si no funciona el doble clic:**
1. Presiona las teclas `Windows + R`
2. Escribe: `cmd` y presiona Enter
3. Escribe: `cd C:\ruta\donde\está\el\archivo`
4. Escribe: `python generador_casos_gui.py`
5. Presiona Enter

---

## 📋 Usar el Programa (3 Pasos Simples)

### PASO 1: Cargar una Gramática 📂

**¿Qué es una gramática?**
Es un archivo de texto con las reglas para crear expresiones matemáticas.

**¿Cómo hacerlo?**
1. Click en el botón verde **"📂 1. Cargar Gramática"**
2. Busca y selecciona el archivo `generador.txt`
3. Click en **"Abrir"**
4. Verás un ✓ verde que dice el nombre del archivo

**¿Qué pasa si no tengo `generador.txt`?**
Usa cualquier archivo `.txt` con este formato:
```
E -> E + T | T
T -> T * F | F
F -> num
num -> [0-9]+
```

---

### PASO 2: Configurar Cantidades ⚙️

Verás 4 cajas con números:

| Campo | ¿Qué significa? | Valor recomendado |
|-------|-----------------|-------------------|
| **Casos Válidos** | Expresiones correctas (ej: `5 + 3`) | 20 |
| **Casos Inválidos** | Expresiones con errores (ej: `5 +`) | 10 |
| **Casos Extremos** | Expresiones muy largas o complejas | 5 |
| **Profundidad Máx** | Qué tan complejas pueden ser | 5 |

**Puedes cambiar los números** escribiendo directamente en las cajas.

---

### PASO 3: Generar y Ver Resultados ⚡

1. Click en el botón azul **"⚡ 2. GENERAR Y VER REPORTE"**
2. Espera unos segundos (verás mensajes de progreso)
3. Aparecerá un reporte completo con:
   - ✅ Cuántos casos se generaron
   - 📏 Longitudes promedio
   - 📊 Profundidades
   - ⚙️ Operadores usados
   - 📝 Ejemplos de casos generados

**Ejemplo de lo que verás:**
```
✓ 20 casos válidos generados
✓ 5 casos extremos generados
✓ 10 casos inválidos generados

Total de casos generados: 35
Distribución: válidos=20, extremos=5, inválidos=10

[VALIDA] 5 + 3 * 2
[INVALIDA] 10 +
[EXTREMO] ( ( 7 - 2 ) * 5 + 8 ) / 3
```

---

### PASO 4: Guardar Resultados 💾

1. Click en el botón naranja **"💾 3. Exportar a JSON"**
2. Escribe un nombre para el archivo (ej: `mis_casos.json`)
3. Click en **"Guardar"**
4. Verás un mensaje: **"Exportado: 35 casos"**

**¿Dónde está mi archivo?**
En la carpeta que elegiste al guardar. Ábrelo con Bloc de notas para ver todos los casos.

---

## ❓ Preguntas Frecuentes

### ❓ "El programa no abre"
**Solución:**
- Verifica que Python esté instalado (escribe `python --version` en cmd)
- Si no tienes Python, descárgalo de: https://www.python.org/downloads/

### ❓ "Dice 'Error al cargar gramática'"
**Solución:**
- Verifica que el archivo sea `.txt`
- Asegúrate que tenga el formato correcto con `->` y `|`

### ❓ "No genera casos"
**Solución:**
- Primero debes cargar una gramática (Paso 1)
- Verifica que los números sean positivos

### ❓ "¿Qué son los casos inválidos?"
Son expresiones con errores a propósito:
- Sin operador: `5 3` (falta el `+`)
- Paréntesis mal: `( 5 + 3`
- Caracteres raros: `5 @ 3`

### ❓ "¿Para qué sirve esto?"
Para probar calculadoras, compiladores o cualquier programa que trabaje con expresiones matemáticas.

---

## 🎯 Ejemplo Completo (De Inicio a Fin)

**Situación:** Quiero 10 casos válidos, 5 inválidos y 3 extremos.

1. ✅ **Abro** `generador_casos_gui.py` (doble clic)
2. ✅ **Cargo** `generador.txt` (botón verde)
3. ✅ **Cambio** los números:
   - Válidos: `10`
   - Inválidos: `5`
   - Extremos: `3`
4. ✅ **Click** en botón azul "GENERAR"
5. ✅ **Leo** el reporte en pantalla
6. ✅ **Click** en botón naranja "Exportar"
7. ✅ **Guardo** como `resultados.json`

**¡Listo!** Ahora tienes 18 casos de prueba guardados.

---

## 📊 ¿Qué Significan los Íconos?

| Ícono | Significado |
|-------|-------------|
| 📂 | Cargar archivo |
| ⚙️ | Configuración |
| ⚡ | Generar |
| 📊 | Reporte/Estadísticas |
| 💾 | Guardar |
| ✓ | Éxito |
| ❌ | Error |
| ⏳ | Procesando |

---

## 🆘 Soporte

**Si algo no funciona:**
1. Lee el mensaje de error (aparece en rojo)
2. Revisa esta guía
3. Cierra el programa y ábrelo de nuevo
4. Verifica que el archivo de gramática esté correcto

---

## ✨ Consejos Útiles

- 💡 **Empieza con números pequeños** (5-10 casos) para probar
- 💡 **La profundidad alta** (8-10) genera expresiones MUY largas
- 💡 **Guarda varios archivos** con diferentes configuraciones
- 💡 **Abre el JSON** con Bloc de notas para ver los detalles

---

**¡Eso es todo! Ahora eres un experto en usar el generador. 🎉**
