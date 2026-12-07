"""Genera el benchmark independiente en español para el dominio NovaFin (data/eval_es_novafin.csv).

Construye 60 correos realistas y balanceados (30 legítimos label=0, 30 phishing label=1)
contextualizados en NovaFin Soluciones Financieras S.A.C. (microcréditos y factoring
digital en Perú), incluyendo casos borde legítimos y casos borde sutiles de spear phishing.

Verifica programáticamente:
  - Esquema exacto: id, email_text, label, source, scenario
  - Balance exacto: 30 label=0 y 30 label=1
  - 0 valores nulos y 0 duplicados internos normalizados
  - 0 colisiones normalizadas contra data/train.csv, data/val.csv y data/test.csv
"""

import os
import re
import sys
from typing import Dict, List, Set, Tuple

import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_PATH = os.path.join(DATA_DIR, "eval_es_novafin.csv")
SOURCE_NAME = "novafin_es_eval"
EXPECTED_PER_CLASS = 30


def normalize_text(text: str) -> str:
    """Normaliza espacios y mayúsculas para verificar ausencia de colisiones."""
    return re.sub(r"\s+", " ", str(text).lower().strip())


def _build_legitimate_records() -> List[Dict[str, object]]:
    """Construye los 30 correos legítimos (label=0) en 5 escenarios operativos."""
    cavali_emails = [
        (
            "cavali_liquidacion_legitima",
            "Liquidación FACTRACK N° 2026-08412 - Factoring Negociable\n\n"
            "Estimado equipo de Operaciones de NovaFin Soluciones Financieras S.A.C.,\n"
            "Confirmamos el registro y abono de la factura negociable F001-004821 emitida por "
            "Textiles San Juan S.R.L. (RUC 20548912341) por S/ 28,450.00. El detalle de la "
            "anotación en cuenta se encuentra disponible en el portal oficial "
            "https://www.cavali.com.pe/factrack/operaciones.\n"
            "Atentamente, Mesa de Liquidaciones CAVALI S.A. ICLV.",
        ),
        (
            "cavali_liquidacion_legitima",
            "Constancia de Transferencia de Título Valor - Operación 992140\n\n"
            "Buen día,\nSe ha completado la cesión de derechos de la factura electrónica E001-918 "
            "a favor del fondo NovaFin Factoring I. Puede consultar el certificado de tenencia "
            "ingresando directamente con su usuario institucional en https://cavali.com.pe/servicios.\n"
            "Saludos cordiales, Centro de Atención al Participante CAVALI.",
        ),
        (
            "cavali_liquidacion_legitima",
            "Resumen Diario de Vencimientos CAVALI - Cartera Factoring\n\n"
            "Estimados analistas de tesorería,\nAdjuntamos la relación informativa de 14 facturas "
            "negociables con vencimiento programado para el viernes 20 de noviembre. Para conciliar "
            "los montos pagados por los aceptantes, revisen el módulo de reportes en "
            "https://www.cavali.com.pe/reportes-diarios.\nCordialmente, Operaciones CAVALI.",
        ),
        (
            "cavali_liquidacion_legitima",
            "Aviso de Conformidad de Adquirente - RUC 20601145892\n\n"
            "Le informamos que la empresa Agroindustrias del Norte E.I.R.L. otorgó conformidad "
            "irrevocable a la factura F003-001124 por USD 12,300.00 dentro del plazo legal de 8 días "
            "calendario. La constancia obra en https://cavali.com.pe/consultas.\n"
            "Atentamente, Plataforma FACTRACK.",
        ),
        (
            "cavali_liquidacion_legitima",
            "Programación de Mantenimiento Dominical Portal FACTRACK\n\n"
            "Estimado participante NovaFin,\nEl domingo de 02:00 a 04:00 horas se realizará una "
            "ventana de mantenimiento preventivo en la infraestructura de anotación en cuenta. "
            "No requiere realizar ninguna gestión adicional; el estado de servicios se publicará "
            "en https://www.cavali.com.pe/estado-servicio.\nGracias por su comprensión.",
        ),
        (
            "cavali_liquidacion_legitima",
            "Confirmación de Desembolso Compensado - Lote 114-NVF\n\n"
            "Estimado equipo de Riesgos y Tesorería,\nSe procesó la compensación interbancaria del "
            "lote 114-NVF correspondiente a 6 comprobantes negociados. El reporte XML de cierre "
            "permanece disponible en https://cavali.com.pe/descargas/lotes.\n"
            "Atentamente, Compensación Electrónica CAVALI.",
        ),
    ]

    sunat_emails = [
        (
            "sunat_comprobante_legitimo",
            "Notificación Buzón Electrónico SOL - RUC 20605519823\n\n"
            "Estimado contribuyente NovaFin Soluciones Financieras S.A.C.,\n"
            "Se ha depositado la constancia de presentación de la Declaración Jurada Mensual "
            "IGV-Renta (Formulario Virtual 621) periodo octubre 2026. Puede revisar el documento "
            "en SUNAT Operaciones en Línea: https://www.sunat.gob.pe/sol.html.\n"
            "Superintendencia Nacional de Aduanas y de Administración Tributaria.",
        ),
        (
            "sunat_comprobante_legitimo",
            "Constancia de Recepción CDR - Factura Electrónica F002-000741\n\n"
            "Estimado usuario,\nLa factura electrónica F002-000741 emitida por comisiones de "
            "estructuración de factoring ha sido validada sin observaciones. Consulte la validez "
            "del comprobante en https://ww1.sunat.gob.pe/ol-ti-itconsvalicpe/ConsValiCpe.htm.\n"
            "Atentamente, Sistema de Emisión Electrónica SUNAT.",
        ),
        (
            "sunat_comprobante_legitimo",
            "Recordatorio de Cronograma de Obligaciones Tributarias - Noviembre 2026\n\n"
            "Estimado contribuyente,\nDe acuerdo con el último dígito de su RUC (3), el vencimiento "
            "para la presentación de libros electrónicos SIRE corresponde al 18 de noviembre. "
            "Consulte la tabla oficial en https://orientacion.sunat.gob.pe/cronograma.\n"
            "Mensaje informativo automatizado de SUNAT.",
        ),
        (
            "sunat_comprobante_legitimo",
            "Validación de Guía de Remisión Electrónica - Operación Logística\n\n"
            "Se comunica al adquirente que el comprobante T001-003210 emitido por Transportes "
            "Los Andes S.A.C. figura en estado ACEPTADO en la plataforma oficial "
            "https://www.sunat.gob.pe/orientacion/guia-remision.\n"
            "Por favor no responda a esta notificación informativa.",
        ),
        (
            "sunat_comprobante_legitimo",
            "Constancia de Detracción SPOT N° 44819205 - Banco de la Nación\n\n"
            "Estimado departamento contable,\nSe registró el depósito de detracción por S/ 1,420.00 "
            "asociado al comprobante F001-009812. La consulta histórica de constancias está "
            "habilitada en https://www.sunat.gob.pe/cl-ti-itmenu/MenuInternet.htm.\n"
            "Atentamente, Mesa de Ayuda Tributaria.",
        ),
        (
            "sunat_comprobante_legitimo",
            "Actualización Normativa sobre Factura Negociable (Ley N° 29623)\n\n"
            "Estimados participantes del sistema financiero,\nPublicamos las precisiones técnicas "
            "del formato UBL 2.1 para el registro de fecha de pago en cuotas de factoring. "
            "Documentación oficial disponible en https://cpe.sunat.gob.pe/node/88.\n"
            "División de Normatividad Tributaria.",
        ),
    ]

    novafin_emails = [
        (
            "novafin_portal_interno_legitimo",
            "Restablecimiento de acceso al Portal de Analistas NovaFin\n\n"
            "Hola,\nRecibimos una solicitud de cambio de acceso desde tu sesión corporativa para el "
            "usuario jhuaman@novafin.com.pe. Si fuiste tú, completa el proceso en el portal "
            "interno https://intranet.novafin.com.pe/auth/reset durante los próximos 15 minutos.\n"
            "Si no reconoces este evento, comunícate con Mesa de Ayuda TI al anexo 104.",
        ),
        (
            "novafin_portal_interno_legitimo",
            "Convocatoria Comité de Créditos MYPE - Sesión Semanal\n\n"
            "Estimados ejecutivos comerciales y analistas de riesgo,\nLa revisión de expedientes de "
            "capital de trabajo mayores a S/ 50,000 se realizará hoy a las 16:00 en la Sala B y "
            "por enlace interno https://reuniones.novafin.com.pe/comite-riesgos.\n"
            "Gracias por subir las fichas técnicas antes de las 15:00.",
        ),
        (
            "novafin_portal_interno_legitimo",
            "Actualización de Tarifario de Factoring Digital Q4-2026\n\n"
            "Estimado equipo comercial,\nLes compartimos la actualización de tasas referenciales "
            "para deudores categoría A+ en Lima y Arequipa. El documento aprobado por Gerencia "
            "General está publicado en https://docs.novafin.com.pe/politicas/tarifario-q4.\n"
            "Saludos, Gerencia de Producto NovaFin.",
        ),
        (
            "novafin_portal_interno_legitimo",
            "Recordatorio de Capacitación en Prevención de Lavado de Activos (PLAFT)\n\n"
            "Estimados colaboradores,\nLa evaluación anual obligatoria ante la SBS estará "
            "habilitada hasta el viernes 27 de noviembre en nuestra aula virtual "
            "https://campus.novafin.com.pe/plaft-2026.\nAtentamente, Oficialía de Cumplimiento.",
        ),
        (
            "novafin_portal_interno_legitimo",
            "Resumen de Conciliación Bancaria - Cierre de Turno Tarde\n\n"
            "Hola equipo de Tesorería,\nCerramos la conciliación del día con 34 abonos aplicados "
            "en BCP e Interbank sin partidas pendientes. El tablero de control interno se actualizó "
            "en https://erp.novafin.com.pe/tesoreria/conciliacion.\nSaludos, Contabilidad NovaFin.",
        ),
        (
            "novafin_portal_interno_legitimo",
            "Alta de Nuevo Proveedor de Soporte TI en Sistema Interno\n\n"
            "Estimada área administrativa,\nSe aprobó la homologación de Servicios Cloud Andinos "
            "S.A.C. en el maestro de proveedores. Pueden visualizar su ficha en "
            "https://erp.novafin.com.pe/proveedores/ficha-412.\nAtentamente, Logística Interna.",
        ),
    ]

    mype_emails = [
        (
            "mype_cliente_informal_sin_ioc",
            "Consulta sobre renovación de línea de capital de trabajo\n\n"
            "Buenas tardes señorita Carla,\nLe escribo de Confecciones El Porvenir E.I.R.L. porque "
            "ya terminamos de pagar la cuota 11 de nuestro microcrédito y queremos saber si "
            "podemos ampliar la línea a 35,000 soles para la campaña navideña. Quedo atento a su "
            "llamada o visita en nuestro taller de La Victoria.\nMuchas gracias, Luis Mendoza.",
        ),
        (
            "mype_cliente_informal_sin_ioc",
            "Envío de boletas de venta y reporte POS de octubre\n\n"
            "Estimado asesor de NovaFin,\nTal como quedamos en la reunión de ayer, le comento que "
            "nuestro contador ya terminó de cerrar el balance de octubre de la ferretería. "
            "Mañana a las 10:00 a.m. paso por la oficina de San Isidro para entregar los documentos "
            "físicos firmados.\nSaludos cordiales, Rosa Quispe.",
        ),
        (
            "mype_cliente_informal_sin_ioc",
            "Solicitud de cronograma actualizado por pago adelantado\n\n"
            "Hola equipo de cobranzas,\nEl día lunes realicé la amortización anticipada de "
            "S/ 4,500 a mi préstamo MYPE N° 004192 desde ventanilla. Por favor podrían enviarme "
            "por este medio el nuevo calendario de cuotas para llevar mi control mensual.\n"
            "Gracias de antemano, Carlos Paredes - Distribuidora Santa Clara.",
        ),
        (
            "mype_cliente_informal_sin_ioc",
            "Confirmación de cita para evaluación en planta - Arequipa\n\n"
            "Buenas noches,\nConfirmo que el ingeniero de planta estará disponible el jueves a "
            "las 09:30 horas en el Parque Industrial de Río Seco para mostrar el inventario de "
            "maquinaria y conversar sobre el financiamiento de las órdenes de compra.\n"
            "Un saludo, Marco Villanueva - Metalmecánica Sur S.A.C.",
        ),
        (
            "mype_cliente_informal_sin_ioc",
            "Duda sobre comisión de factoring para cliente nuevo\n\n"
            "Estimados,\nNos recomendaron trabajar con NovaFin para adelantar facturas de nuestro "
            "cliente mayorista en Trujillo. Quisiera coordinar una llamada breve mañana por la "
            "tarde para conocer los requisitos mínimos y plazos de aprobación.\n"
            "Atentamente, Patricia Gómez - Empaques del Valle S.R.L.",
        ),
        (
            "mype_cliente_informal_sin_ioc",
            "Agradecimiento por desembolso recibido hoy\n\n"
            "Buenas tardes estimado asesor,\nSolo para confirmar que ya visualizamos el abono de "
            "la operación de descuento en nuestra cuenta empresarial y todo está conforme con la "
            "liquidación acordada. Muchas gracias por la rapidez en la atención.\n"
            "Cordialmente, Jorge Salazar - Gráfica Moderna E.I.R.L.",
        ),
    ]

    edge_legit_emails = [
        (
            "borde_legitimo_palabras_sensibles",
            "Urgente: envío de factura corregida para cierre contable de hoy\n\n"
            "Hola equipo de Contabilidad,\nPor favor revisen la factura F001-005112 que acabo de "
            "registrar en el módulo interno porque el IGV había quedado redondeado con un "
            "céntimo de diferencia. Necesitamos validarlo antes de las 18:00 para cerrar el mes "
            "sin observaciones.\nGracias, Andrea Flores - Administración NovaFin.",
        ),
        (
            "borde_legitimo_palabras_sensibles",
            "Alerta de vencimiento de póliza vehicular - Crédito N° 7781\n\n"
            "Estimada área de Garantías,\nEl seguro contra todo riesgo del camión asignado como "
            "garantía del cliente Transportes Pacífico expira en 5 días calendario. Por favor "
            "coordinar con el corredor para evitar penalidades contractuales según nuestro "
            "procedimiento interno.\nSaludos, Seguimiento de Cartera.",
        ),
        (
            "borde_legitimo_palabras_sensibles",
            "Verificar estado de cuenta recaudadora antes del corte\n\n"
            "Buen día Tesorería,\nFavor de verificar el saldo en nuestra cuenta corriente de BCP "
            "ingresando a https://www.bcp.com.pe para confirmar si ya ingresó la transferencia "
            "del deudor Corporación Lima por S/ 41,200.00. Avisar por Teams apenas figure.\n"
            "Atentamente, Gerencia Financiera.",
        ),
        (
            "borde_legitimo_palabras_sensibles",
            "Suspensión temporal de atención en ventanilla por inventario\n\n"
            "Estimados clientes y colaboradores,\nLes informamos que este sábado se suspenderá "
            "la atención presencial en nuestra sede Miraflores por inventario anual. Todos los "
            "canales digitales en https://www.novafin.com.pe seguirán operando con normalidad.\n"
            "Atentamente, Atención al Cliente NovaFin.",
        ),
        (
            "borde_legitimo_palabras_sensibles",
            "Cambio de contraseña trimestral obligatorio - Política ISO 27001\n\n"
            "Hola equipo,\nComo parte de la auditoría de seguridad de la información, recuerda "
            "renovar tu contraseña corporativa antes del domingo directamente desde tu sesión "
            "habitual de Microsoft en https://portal.office.com.\n"
            "Mesa de Seguridad Informática NovaFin.",
        ),
        (
            "borde_legitimo_palabras_sensibles",
            "Urgente: bloqueo de línea de crédito por exceso de endeudamiento\n\n"
            "Comité de Riesgos,\nSe recomienda mantener en observación y bloqueo preventivo la "
            "línea de sobregiro del cliente RUC 20499812031 hasta que presente sus estados "
            "financieros auditados del tercer trimestre en reunión presencial.\n"
            "Analista Senior de Riesgos.",
        ),
    ]

    combined = cavali_emails + sunat_emails + novafin_emails + mype_emails + edge_legit_emails
    return [
        {"email_text": text, "label": 0, "source": SOURCE_NAME, "scenario": scenario}
        for scenario, text in combined
    ]


def _build_phishing_records() -> List[Dict[str, object]]:
    """Construye los 30 correos de phishing/fraude (label=1) en 5 escenarios."""
    typosquatting_emails = [
        (
            "suplantacion_typosquatting_institucional",
            "URGENTE: Regularice factura negociable observada en CAVALI\n\n"
            "Estimado participante,\nSu operación de factoring F001-007821 presenta una "
            "discrepancia de firma digital y será rechazada hoy. Para evitar el bloqueo de su "
            "código participante, ingrese y valide sus credenciales en "
            "https://cavali-liquidaciones-pe.com/portal/login.\nMesa Técnica CAVALI.",
        ),
        (
            "suplantacion_typosquatting_institucional",
            "Notificación SUNAT: Multa pendiente por inconsistencia en Libro Electrónico\n\n"
            "Contribuyente NovaFin Soluciones Financieras S.A.C.,\nSe ha detectado una omisión "
            "grave en sus comprobantes de octubre sujeta a multa inmediata de 2 UIT. Descargue "
            "la resolución y registre su clave SOL en https://sunat-buzon-virtual-pe.com/sol.\n"
            "Unidad de Fiscalización Electrónica.",
        ),
        (
            "suplantacion_typosquatting_institucional",
            "Alerta de Seguridad BCP Telecrédito: Dispositivo no reconocido\n\n"
            "Estimado cliente empresarial,\nDetectamos un intento de transferencia no autorizada "
            "desde su cuenta recaudadora. Si no reconoce esta operación, cancele el movimiento "
            "validando su token digital en https://bcp-seguridad-empresas.com/verificar.\n"
            "Centro de Monitoreo Antifraude.",
        ),
        (
            "suplantacion_typosquatting_institucional",
            "Portal NovaFin: Su contraseña corporativa expira en 2 horas\n\n"
            "Estimado colaborador,\nPor migración obligatoria del servidor de correo, su cuenta "
            "será suspendida si no actualiza su contraseña de inmediato en el portal "
            "https://novafin-accesos-seguridad.com/webmail/auth.\nSoporte TI Corporativo.",
        ),
        (
            "suplantacion_typosquatting_institucional",
            "Interbank Empresas: Confirmación de transferencia retenida por cumplimiento\n\n"
            "Estimado tesorero,\nUna orden de pago por S/ 34,900.00 quedó retenida por falta de "
            "validación biométrica. Libere los fondos ingresando sus credenciales en "
            "https://interbank-empresas-token.com/liberar.\nDepartamento de Operaciones.",
        ),
        (
            "suplantacion_typosquatting_institucional",
            "BBVA Net Cash: Actualización obligatoria de certificado digital\n\n"
            "Estimado usuario autorizado,\nSu certificado de firma de lotes vence hoy a las 17:00. "
            "Evite la desactivación temporal de sus cuentas empresariales renovando en "
            "https://bbva-netcash-peru.com/renovacion/login.\nBanca Corporativa.",
        ),
    ]

    risky_link_emails = [
        (
            "enlace_tld_riesgo_o_ip_directa",
            "Aviso inmediato: Verificación de cuenta tesorería NovaFin\n\n"
            "Su sesión de banca empresarial ha sido restringida por actividad inusual. "
            "Complete el formulario de desbloqueo ingresando al servidor directo "
            "http://185.220.101.42/novafin/verificacion.html antes de las 14:00 horas.\n"
            "Seguridad Bancaria.",
        ),
        (
            "enlace_tld_riesgo_o_ip_directa",
            "Comprobante de Retención Electrónica disponible para descarga\n\n"
            "Estimado proveedor,\nSe ha emitido una nota de crédito tributaria por S/ 8,920.00 "
            "que requiere aceptación inmediata. Visualice el documento completo ingresando a "
            "https://portal-comprobantes-sunat.xyz/ver-documento?id=88412.\n"
            "Facturación Electrónica.",
        ),
        (
            "enlace_tld_riesgo_o_ip_directa",
            "Liquidación urgente de factura vencida - Evite penalidades\n\n"
            "Estimado cliente,\nSu operación de factoring mantiene un saldo vencido sujeto a "
            "penalidad diaria. Consulte el detalle actualizado y regularice el pago en "
            "https://pagos-factoring-lima.top/liquidacion/4091.\nÁrea de Cobranzas.",
        ),
        (
            "enlace_tld_riesgo_o_ip_directa",
            "Alerta de seguridad Microsoft 365: Correo en cuarentena\n\n"
            "Tiene 4 mensajes corporativos de gerencia retenidos por el filtro de correo. "
            "Revise y libere los mensajes pendientes antes de su eliminación automática en "
            "https://mail-quarantine-release.click/o365/inbox.\nAdministrador de Correo.",
        ),
        (
            "enlace_tld_riesgo_o_ip_directa",
            "Acceso al visor directo de expedientes crediticios SBS\n\n"
            "Por disposición normativa, debe validar su reporte de central de riesgos "
            "ingresando directamente a http://45.134.26.19:8080/sbs/consulta-ruc antes del "
            "cierre de jornada.\nOficina de Cumplimiento.",
        ),
        (
            "enlace_tld_riesgo_o_ip_directa",
            "Confirmación de abono pendiente en plataforma CAVALI\n\n"
            "Un aceptante registró un pago parcial sobre su cartera descontada. Para aceptar "
            "la conciliación y evitar el congelamiento del título, ingrese a "
            "https://cavali-factrack-verificacion.tk/aceptar.\nSoporte Operativo.",
        ),
    ]

    attachment_emails = [
        (
            "adjunto_ejecutable_o_comprimido",
            "Citación Electrónica SUNAT - Expediente Coactivo N° 009182-2026\n\n"
            "Estimado representante legal,\nSe le notifica el inicio de cobranza coactiva por "
            "omisión de retenciones. Descargue y ejecute el visor oficial de notificaciones "
            "adjunto Resolucion_Coactiva_SUNAT_2026.exe para visualizar los cargos.\n"
            "Intendencia Lima.",
        ),
        (
            "adjunto_ejecutable_o_comprimido",
            "Adjunto comprobantes de pago y retenciones - Octubre 2026\n\n"
            "Buenos días contabilidad,\nAdjuntamos el archivo comprimido "
            "Comprobantes_Factoring_Oct2026.zip con los XML y constancias de detracción "
            "correspondientes a las últimas 5 facturas. Favor descomprimir y confirmar.\n"
            "Atentamente, Administración.",
        ),
        (
            "adjunto_ejecutable_o_comprimido",
            "Actualizador obligatorio de Token Digital Telecrédito BCP\n\n"
            "Estimado operador financiero,\nPara continuar firmando transferencias masivas desde "
            "el lunes, ejecute el parche de seguridad Actualizador_Token_BCP_v4.exe disponible "
            "en https://soporte-bcp-pe.online/Actualizador_Token_BCP_v4.exe.\n"
            "Soporte Técnico Empresarial.",
        ),
        (
            "adjunto_ejecutable_o_comprimido",
            "Anexo de Adenda Contractual - Línea de Crédito Aprobada\n\n"
            "Estimado analista,\nEnviamos el formato editable con macros habilitadas "
            "Adenda_Garantia_NovaFin.docm para que habilite contenido y firme la liberación del "
            "desembolso urgente antes del mediodía.\nGerencia Comercial.",
        ),
        (
            "adjunto_ejecutable_o_comprimido",
            "Factura electrónica observada por el comprador - Revisar detalle\n\n"
            "Hola,\nNuestro sistema rechazó su comprobante por error de RUC. Puede abrir el "
            "detalle escaneado en Factura_Observada_2026.scr que adjuntamos en este mensaje "
            "para evitar retrasos en el pago.\nCuentas por Pagar.",
        ),
        (
            "adjunto_ejecutable_o_comprimido",
            "Instalador de Certificado Raíz CAVALI para firma XML\n\n"
            "Estimado participante,\nSu navegador requiere actualizar el certificado raíz para "
            "evitar errores en la firma de letras electrónicas. Descargue e instale "
            "Certificado_Cavali_Setup.bat desde https://cavali-soporte.site/Certificado_Cavali_Setup.bat.",
        ),
    ]

    coercive_emails = [
        (
            "cosecha_credenciales_urgencia_coercitiva",
            "AVISO FINAL: Suspensión inmediata de su cuenta bancaria corporativa\n\n"
            "Estimado usuario,\nSu cuenta recaudadora ha sido marcada para congelación permanente "
            "por falta de verificación KYC. Tiene menos de 60 minutos para validar sus "
            "credenciales y clave token en https://verificacion-kyc-banca.buzz/login o perderá "
            "el acceso a sus fondos.",
        ),
        (
            "cosecha_credenciales_urgencia_coercitiva",
            "Acción requerida inmediatamente: Penalidad por incumplimiento tributario\n\n"
            "Por disposición urgente de fiscalización, su RUC presenta bloqueo preventivo para "
            "emitir facturas electrónicas. Valide su usuario y contraseña SOL de inmediato en "
            "https://validacion-tributaria-pe.online/activar para levantar la suspensión.",
        ),
        (
            "cosecha_credenciales_urgencia_coercitiva",
            "Alerta crítica de seguridad: Su clave de acceso fue comprometida\n\n"
            "Detectamos 5 inicios de sesión fallidos desde el extranjero en su cuenta corporativa. "
            "Para evitar la desactivación inmediata, confirme su contraseña actual y código OTP "
            "en https://seguridad-corporativa-auth.site/confirmar.",
        ),
        (
            "cosecha_credenciales_urgencia_coercitiva",
            "Urgente: Bloqueo de desembolsos de factoring por token expirado\n\n"
            "Todos los abonos programados de NovaFin quedaron detenidos por expiración de firma. "
            "Ingrese de inmediato sus credenciales de supervisor en "
            "https://desbloqueo-factoring-pe.work/supervisor para evitar multas operativas.",
        ),
        (
            "cosecha_credenciales_urgencia_coercitiva",
            "Última advertencia: Desactivación de buzón de correo institucional\n\n"
            "Su buzón ha superado el límite de seguridad y será bloqueado hoy a las 18:00. "
            "Verifique su cuenta y renueve sus credenciales ahora mismo ingresando a "
            "https://webmail-renovacion-pe.link/validar.",
        ),
        (
            "cosecha_credenciales_urgencia_coercitiva",
            "Alerta de fraude: Transferencia de S/ 85,000 en proceso de ejecución\n\n"
            "Si usted no autorizó este cargo a nombre de su empresa, detenga la operación "
            "inmediatamente ingresando su usuario, clave y token en "
            "https://alerta-antifraude-peru.xyz/cancelar-cargo.",
        ),
    ]

    subtle_bec_emails = [
        (
            "borde_spear_phishing_sutil_bec",
            "Actualización de datos bancarios para abono de facturas - Proveedor homologado\n\n"
            "Estimada Carla,\nEsperando que te encuentres muy bien, te escribimos de parte de "
            "la gerencia administrativa de Textiles San Juan S.R.L. Por motivos de reorganización "
            "de tesorería, a partir de la liquidación de esta semana todos los abonos de nuestras "
            "facturas negociables deberán depositarse en la nueva cuenta corriente CCI "
            "002-193-004819204112-18 a nombre de Comercializadora Altiplano E.I.R.L.\n"
            "Agradecemos confirmar la recepción por este mismo correo antes del cierre de lote.\n"
            "Cordialmente, Eduardo Mendoza - Gerencia Administrativa.",
        ),
        (
            "borde_spear_phishing_sutil_bec",
            "Solicitud reservada de transferencia entre bancos - Gerencia General\n\n"
            "Hola Jorge,\nEstoy saliendo de una reunión con inversionistas en Lima y necesito "
            "apoyo discreto para ejecutar una transferencia de S/ 48,500 por concepto de reserva "
            "de garantía contractual antes de las 15:30. Por favor respóndeme este mensaje para "
            "pasarte los datos del estudio jurídico receptor sin copiar al comité hasta cerrar "
            "el acuerdo.\nSaludos, Roberto Castillo - Gerente General.",
        ),
        (
            "borde_spear_phishing_sutil_bec",
            "Reenvío de orden de pago modificada - Cliente Corporativo\n\n"
            "Buenas tardes equipo de cobranzas,\nNuestro directorio aprobó la cesión de pago del "
            "comprobante F004-002190 hacia nuestro nuevo socio logístico. Adjuntamos la "
            "referencia de la nueva cuenta recaudadora en Scotiabank CCI 009-214-000188421099-05 "
            "para que actualicen el destino de pago en el sistema y nos confirmen el registro.\n"
            "Gracias por la colaboración, Área de Finanzas.",
        ),
        (
            "borde_spear_phishing_sutil_bec",
            "Cambio de cuenta para pago de honorarios de auditoría externa\n\n"
            "Estimada área contable de NovaFin,\nLes saludamos cordialmente para informarles que "
            "nuestra firma auditora cerró la cuenta anterior en BBVA y recibirá el segundo "
            "entregable en la cuenta Interbank CCI 003-200-003918274615-33. No es necesario "
            "modificar el contrato marco; basta con aplicar el cambio en la programación de hoy.\n"
            "Quedamos atentos a su confirmación, Socio Director.",
        ),
        (
            "borde_spear_phishing_sutil_bec",
            "Regularización de viáticos internacionales - Directorio\n\n"
            "Hola Andrea,\n¿Podrías indicarme si ya quedó habilitado el tope de transferencias "
            "del día? Necesito que por favor cubras un pago de USD 6,800 por asesoría externa "
            "desde la cuenta operativa tan pronto te envíe la carta de instrucción firmada. "
            "Prefiero manejarlo directo contigo por disponibilidad de agenda.\n"
            "Un abrazo, Dirección Ejecutiva.",
        ),
        (
            "borde_spear_phishing_sutil_bec",
            "Confirmación de nuevo correo para envío de planillas y boletas\n\n"
            "Estimada Patricia,\nSoy Lucía del área de Gestión Humana, te escribo desde mi correo "
            "alterno porque el buzón principal está en mantenimiento. Por favor reenvía a esta "
            "dirección el consolidado en Excel con los DNI, sueldos netos y cuentas sueldo de "
            "noviembre para cerrar la programación antes de las 17:00.\nMuchas gracias.",
        ),
    ]

    combined = (
        typosquatting_emails
        + risky_link_emails
        + attachment_emails
        + coercive_emails
        + subtle_bec_emails
    )
    return [
        {"email_text": text, "label": 1, "source": SOURCE_NAME, "scenario": scenario}
        for scenario, text in combined
    ]


def _load_existing_split_texts() -> Set[str]:
    """Carga textos normalizados de train, val y test para verificar 0 colisiones."""
    normalized_corpus: Set[str] = set()
    for split_name in ("train.csv", "val.csv", "test.csv"):
        split_path = os.path.join(DATA_DIR, split_name)
        if not os.path.exists(split_path):
            raise FileNotFoundError(
                f"Falta {split_path}. Ejecute scripts/prepare_dataset.py antes de build_eval_es.py."
            )
        split_df = pd.read_csv(split_path, usecols=["email_text"])
        normalized_corpus.update(split_df["email_text"].map(normalize_text))
    return normalized_corpus


def validate_benchmark(eval_df: pd.DataFrame) -> Tuple[int, int]:
    """Valida balance, esquema, unicidad interna y 0 colisiones con splits."""
    if eval_df.empty:
        raise ValueError("El benchmark en español está vacío.")
    if eval_df["email_text"].isna().any():
        raise ValueError("Existen textos nulos en eval_es_novafin.csv.")

    counts = eval_df["label"].value_counts().to_dict()
    ham_count = int(counts.get(0, 0))
    phish_count = int(counts.get(1, 0))
    if ham_count != EXPECTED_PER_CLASS or phish_count != EXPECTED_PER_CLASS:
        raise ValueError(f"Balance inesperado: {counts}")

    eval_norms = eval_df["email_text"].map(normalize_text)
    if eval_norms.nunique() != len(eval_df):
        raise ValueError("Existen correos duplicados normalizados dentro de eval_es_novafin.csv.")

    corpus_norms = _load_existing_split_texts()
    collisions = len(set(eval_norms) & corpus_norms)
    if collisions != 0:
        raise ValueError(f"Se detectaron {collisions} colisiones con train/val/test.")

    return ham_count, phish_count


def main() -> None:
    """Genera, valida y guarda data/eval_es_novafin.csv."""
    records = _build_legitimate_records() + _build_phishing_records()
    eval_df = pd.DataFrame(records)
    eval_df.insert(0, "id", [f"NVF-ES-{idx:03d}" for idx in range(1, len(eval_df) + 1)])

    expected_columns = ["id", "email_text", "label", "source", "scenario"]
    eval_df = eval_df[expected_columns]

    ham_count, phish_count = validate_benchmark(eval_df)

    os.makedirs(DATA_DIR, exist_ok=True)
    eval_df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

    print("=" * 70)
    print("Benchmark Independiente en Español NovaFin (FO-02)")
    print("=" * 70)
    print(f"[GUARDADO] {OUTPUT_PATH}")
    print(f"  - Total registros: {len(eval_df)} (label=0: {ham_count}, label=1: {phish_count})")
    print("  - Colisiones normalizadas con train/val/test: 0")
    print("\n--- Distribución por escenario ---")
    print(eval_df.groupby(["label", "scenario"]).size().to_string())
    print("=" * 70)
    sys.exit(0)


if __name__ == "__main__":
    main()
