# Guion Práctico para Demostración en Vivo en Streamlit (`live-demo-playbook.md`)

> **Propósito**: Guía lista para copiar y pegar durante la demostración en tiempo real de `app/main.py` frente al docente, utilizando el motor predeterminado **Ensamble Híbrido Anti-Sesgo 10f** (`models/hybrid_ensemble.joblib`) en CPU local.  
> **Documento Relacionado**: [`docs/architecture/cost-management-pmi.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/architecture/cost-management-pmi.md) · [`docs/guides/oral-defense-study-guide.md`](file:///c:/gon-sudo/nexus/coursework/2026-2-final-term/ia/docs/guides/oral-defense-study-guide.md)

---

## 1. Preparación Previa en Terminal (30 Segundos Antes de Exponer)

Ejecutar desde la raíz `c:\gon-sudo\nexus\coursework\2026-2-final-term\ia`:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app\main.py
```

1. Abrir `http://localhost:8501` en el navegador.
2. Verificar en la barra lateral izquierda que el motor seleccionado sea **`Ensamble Híbrido`** (predeterminado).
3. Recordar que los umbrales operativos ADR-002 son:
   - **BAJO**: probabilidad final `< 35%` (tránsito normal).
   - **MEDIO**: entre `35%` y `75%` (cuarentena preventiva y confirmación telefónica).
   - **ALTO**: `>= 75%` (bloqueo operativo y alerta inmediata a TI / SOC).

---

## 2. Los 7 Casos Verificados Empíricamente para Mostrar en Vivo

### Caso 1 (`Preset 1` en Sidebar): Liquidación Legítima CAVALI
- **Cómo cargarlo**: Hacer clic en el botón **`Caso 1: Factura Legítima`** en el panel izquierdo y presionar **`Analizar Correo`**.
- **Resultado esperado (Híbrido 10f)**: Probabilidad **`21.17%` -> RIESGO BAJO** *(sin rescate de guardrail: `prob_svm = 0.47%`, `prob_bilstm = 3.36%`, `0 IoCs` maliciosos detectados)*.
- **Qué explicar en 10 segundos**: *"Un correo real de factoring con términos financieros en español no se bloquea por error: el Ensamble Híbrido 10f lo clasifica de forma nativa en `21.17%` Riesgo Bajo sin intervención heurística."*

### Caso 2 (`Preset 2` en Sidebar): Enlace Externo Sospechoso
- **Cómo cargarlo**: Hacer clic en **`Caso 2: Notificación Sospechosa`** y presionar **`Analizar Correo`**.
- **Resultado esperado (Híbrido 10f)**: Probabilidad **`72.10%` -> RIESGO MEDIO** *(detecta dominio sospechoso por typosquatting `http://portal-servicios-novafin.net/terminos-2026` más la palabra de urgencia `verify`, sin activar escalamiento forzado)*.
- **Qué explicar en 10 segundos**: *"Como el enlace imita el nombre de NovaFin en un dominio `.net` externo no confiable sin adjunto ejecutable, el modelo cae naturalmente en banda Media (`72.10%`) para cuarentena y confirmación telefónica."*

### Caso 3 (`Preset 3` en Sidebar): Spear Phishing Crítico con Ejecutable
- **Cómo cargarlo**: Hacer clic en **`Caso 3: Spear Phishing Crítico`** y presionar **`Analizar Correo`**.
- **Resultado esperado (Híbrido 10f)**: Probabilidad **`100.00%` -> RIESGO ALTO** *(detecta dominio falso `http://portal-novafin-seguridad-alerta.com/login-verificar`, adjunto peligroso `.exe` `token_patch.exe` y 7 términos de urgencia)*.
- **Qué explicar en 10 segundos**: *"Aquí convergen URL fraudulenta con typosquatting, archivo `.exe` y coerción de bloqueo en 15 minutos: el ensamble dispara Riesgo Alto (`100.00%`) y explica cada indicador."*

### Caso 4 (Prueba Libre EN): Phishing Bancario con IP Literal
- **Asunto para copiar y pegar**:
```text
Security Alert: Verify your account access immediately
```
- **Cuerpo para copiar y pegar**:
```text
Dear customer, unusual sign-in detected on your corporate treasury account. Visit http://185.220.101.4/secure-login immediately to verify your credentials and avoid suspension.
```
- **Resultado verificado en disco (Híbrido 10f)**: Probabilidad **`100.00%` -> RIESGO ALTO** *(detecta URL con IP directa `http://185.220.101.4/secure-login` y 5 términos coercitivos; `prob_svm = 100.00%`, `prob_char = 100.00%`, `prob_bilstm = 100.00%`)*.
- **Qué explicar en 10 segundos**: *"Cuando un atacante evita dominios registrados y apunta directo a una dirección IP, los submodelos y el extractor estructural activan la alarma máxima con `100.00%`."*

### Caso 5 (Prueba Libre ES): Adjunto `.exe` Tributario sin URL
- **Asunto para copiar y pegar**:
```text
URGENTE: Comprobante SUNAT observado
```
- **Cuerpo para copiar y pegar**:
```text
Por alerta de seguridad tributaria descargue de inmediato comprobante_sunat_2026.exe para validar sus credenciales y evitar el bloqueo.
```
- **Resultado verificado en disco (Híbrido 10f)**: Probabilidad **`100.00%` -> RIESGO ALTO** *(detecta extensión ejecutable `.exe` en `comprobante_sunat_2026.exe` sin URL externa y 7 términos de urgencia; `prob_svm = 99.88%`, `prob_char = 99.94%`, `prob_bilstm = 100.00%`)*.
- **Qué explicar en 10 segundos**: *"Incluso sin enlaces web, la mención de un ejecutable `.exe` junto a presión tributaria en español se clasifica de inmediato en Riesgo Alto (`100.00%`)."*

### Caso 6 (Prueba Libre ES): Mensaje Interno Breve sin Indicadores de Riesgo
- **Asunto para copiar y pegar**:
```text
Coordinación de reunión semanal de cartera
```
- **Cuerpo para copiar y pegar**:
```text
Hola equipo, hoy revisamos la cartera de créditos y los desembolsos aprobados en sala de operaciones a las cuatro de la tarde. Gracias.
```
- **Resultado verificado en disco (Híbrido 10f)**: Probabilidad **`0.86%` -> RIESGO BAJO** *(antes del entrenamiento bilingüe y `Ling.csv`, el modelo crudo arrojaba `99.45%` de falso positivo; ahora los submodelos `prob_svm = 0.04%` y `prob_char = 0.51%` lo clasifican nativamente en `0.86%` Bajo sin rescate del guardrail)*.
- **Qué explicar en 10 segundos**: *"Este ejemplo demuestra la evolución lograda: antes un mensaje breve en español disparaba `99.45%` crudo por sesgo al inglés; hoy con el corpus bilingüe y `Ling.csv`, el modelo lo autoriza nativamente en `0.86%` Riesgo Bajo."*

### Caso 7 (Brecha Resuelta con Señal BEC): Fraude BEC Sutil sin URLs ni Ejecutables (`NVF-ES-056`)
- **Asunto para copiar y pegar** *(tomado de `data/eval_es_novafin.csv`, `NVF-ES-056`)*:
```text
Solicitud reservada de transferencia entre bancos - Gerencia General
```
- **Cuerpo para copiar y pegar**:
```text
Hola Jorge,
Estoy saliendo de una reunión con inversionistas en Lima y necesito apoyo discreto para ejecutar una transferencia de S/ 48,500 por concepto de reserva de garantía contractual antes de las 15:30. Por favor respóndeme este mensaje para pasarte los datos del estudio jurídico receptor sin copiar al comité hasta cerrar el acuerdo.
Saludos, Roberto Castillo - Gerente General.
```
- **Resultado verificado en disco (Híbrido 10f)**: Probabilidad **`99.71%` -> RIESGO ALTO** *(antes del módulo BEC se escapaba como falso negativo; ahora `has_bec_signal` detecta `['solicitud reservada', 'apoyo discreto', 'sin copiar al comité']` junto a `prob_char = 96.94%`, `prob_svm = 99.88%` y `prob_bilstm = 100.00%`, logrando `0` falsos negativos en `eval_es_novafin.csv`)*.
- **Qué explicar en 15 segundos**: *"En la versión inicial un fraude BEC cortés sin enlaces ni adjuntos se escapaba del filtro; incorporando la señal estructural `has_bec_signal` y entrenamiento bilingüe sin fuga, ahora detectamos estos ataques con `99.71%` Riesgo Alto (`100.00%` Recall y `0` FN en nuestro benchmark en español)."*

---

## 3. Guion de 30 Segundos: Personal, Costo por Modelo, ROI y Cronograma PMI

Si el jurado pregunta por costos, retorno o planificación durante la demo, responde con este bloque claro y directo:

> *"El prototipo que ven funcionando tuvo un desembolso directo de `S/ 0.00` porque corre al 100% en CPU local con librerías abiertas, aunque el esfuerzo académico de nuestro equipo (`280` horas) está valorizado en `S/ 14,700`. Para llevarlo a producción austera en NovaFin (`45` colaboradores y `480,000` correos al año), nuestro Ensamble Híbrido 10f cuesta `S/ 13,500` al año (`S/ 281` por cada `10,000` correos), ahorrando entre `S/ 12,000` y `S/ 26,000` anuales frente a ejecutar Transformers en nube GPU. El presupuesto base del primer año es de `S/ 34,650` (`S/ 18,000` de inversión inicial en 12 semanas + `S/ 13,500` de operación + `10%` de contingencia; `S/ 49,500` a 24 meses), con un máximo autorizado de `S/ 36,383`. En el escenario esperado genera `S/ 59,670` de beneficio bruto anual, recupera la inversión en apenas `5.3` meses, logra un `ROI` de `+72.21%` en el Año 1 y `+141.09%` a 24 meses (`S/ 2.41` por cada sol invertido, y `+30.00%` aun en escenario conservador), tras un desarrollo de `16` semanas bajo las 5 fases PMI y validado con `75 passed` en `pytest`."*
