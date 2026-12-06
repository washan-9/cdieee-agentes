# Configuración experimental (para pegar en Metodología)

**TABLA — CONFIGURACIÓN EXPERIMENTAL**

| Parámetro | Valor |
|---|---|
| Modelo de lenguaje | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`) vía OpenRouter, API compatible con OpenAI |
| Temperatura | 0 (semilla del proveedor: 2026) |
| Presupuesto máximo por trayectoria | 30 llamadas al modelo (compartido entre roles) |
| Máx. tokens de salida por llamada | 4096 |
| Tiempo máximo por trayectoria | 900 s |
| Herramientas del agente | listar, leer y escribir archivos; ejecutar pruebas visibles; finalizar (el revisor no puede escribir) |
| Orquestador | implementación propia en Python (bucle con llamadas a herramientas, sin frameworks de agentes) |
| Entorno | Python 3.10.20, FastAPI 0.162.5, Pydantic 2.14.4, pytest 9.2.0, Radon 6.0.1, SonarQube Community 26.12, SciPy 1.15.3 |
| Repeticiones | 1 (avance) / 3 (versión final) |
| Orden de ejecución | aleatorizado con semilla fija (2026) |

## Reparto del presupuesto por arquitectura (B = 30)

| Arquitectura | Fases y tope de llamadas |
|---|---|
| A1 | implementador (30) |
| A2 | implementador (20) → autorrevisión en la misma conversación (lo que quede) |
| A3 | implementador (18) → revisor, contexto nuevo (5) → si rechaza, implementador con las observaciones (lo que quede) |
| A4 | implementador (15) → revisor, contexto nuevo (5) → si rechaza, corrector, contexto nuevo (lo que quede) |

## Frase sobre M3/M4

Las métricas M3 y M4 se reportan como la variación respecto de la versión base de cada proyecto (delta), calculada como la diferencia entre el valor de SonarQube del código final y el del código base congelado. Se optó por este enfoque, en lugar del periodo de "código nuevo" de SonarQube, porque cada trayectoria constituye un análisis aislado; el delta aproxima así la duplicación y la deuda técnica introducidas por el parche.
