# Eggologic App — guía para Claude Code

App piloto de Eggologic (Nodo 1, Maldonado): registra el circuito residuo de restaurantes → larva BSF → gallinas → huevos, vende huevos y muestra el impacto. Informa a Hedera **solo a través de Guardian** (policy FLW Standard). La app nunca escribe a Hedera directo.

## Cómo trabajamos

- **Por etapas.** Al terminar cada etapa, entregá un resumen de checkpoint y **detenete** hasta que Ramón diga cómo seguir. El resumen tiene seis puntos:
  1. qué se construyó y qué quedó afuera;
  2. cómo correrlo;
  3. tests;
  4. SUPUESTOS;
  5. puntos para Marcel;
  6. preguntas.
- **SUPUESTO.** Toda decisión no confirmada por Ramón se marca `SUPUESTO`, en el código como comentario y en el doc de la etapa.
- **Código simple.** Marcel revisa todo a mano al final. Django convencional, vistas como funciones, pocas dependencias, comentarios solo para el "por qué".
- **Preguntá antes de inventar** si el dato cambia el diseño. Si es menor, decidí, marcalo SUPUESTO y seguí.

## Reglas

- **Interfaz en español rioplatense, sin jerga cripto.** Nada de "blockchain", "coin", "crypto" ni "crédito de carbono". Se dice "registro verificable" o "notaría digital del impacto".
  - El token de incentivos se llama **Eggos**.
  - El CIN es un certificado de impacto circular, no un crédito de carbono.
  - En el código y los docs técnicos sí se puede decir Hedera, HCS, HTS, token o NFT.
- **Solo testnet.**
- **Custodia de claves:** Eggologic administra las cuentas de Guardian; los usuarios no tienen wallet.
- **Secretos solo en variables de entorno** (`.env` local, o el entorno de Claude Code). Nunca en el código ni en commits: **el repo es público**.
- **Datos personales solo en la base de la app.** Lo que va a Guardian queda público en IPFS: se mandan códigos seudónimos (`R-001`), nunca nombres, emails ni direcciones.
- **Policy:** FLW Standard del hackathon de Guardian, con cada restaurante como entidad participante (rol PPE). Sin Groups, sin EWD-RB y sin gemelo digital por ahora (decisiones de Ramón, 05/10/2026).
- **Nivel D no se implementa:** programa de incentivos a escala, emisión del CIN, modelo no custodial.

## Estructura

- `cuentas/`: usuarios con rol, restaurantes (con código público) y clientes. Cada persona de campo ve solo su tarea (Ramón, 06/10): chofer (solo retiros), planta (clasificación y lotes), granja (registro diario); operador hace todo el campo; CarboSur ve todo sin editar.
- `captura/`:
  - retiros: el chofer carga kg, foto y GPS automático; la planta clasifica después;
  - larvas (carga semanal: huevos de larva y bateas) y granja (huevos por período y por granja);
  - panel y exportación CSV para CarboSur;
  - informe del circuito (trazabilidad, línea de base, números para ANDE), con código y nombre de cada restaurante (no va a Guardian);
  - fotos de los retiros guardadas en la base (`captura/almacen.py`).
- `tienda/`: productos y pedidos (pago contra entrega o transferencia).
- `impacto/`: "Mi impacto" de clientes y restaurantes. Todas las fórmulas están en `impacto/calculos.py`, incluido el factor provisorio de CO2e.
- `eggos/`, `mundo/`, `api/` y `eggo-world/`: **Eggo World**, la chacra en pixel art para clientes (se abre en `/mundo/`). Todos sus números están en `eggos/reglas.py`. Las apps de arriba no importan nada de estas. Se prende con `EGGO_WORLD_ACTIVO=True`. Qué se hizo y qué falta: `docs/eggo-world-etapa-1.md`. Desde el 15/11: tienda por pasos (rubros → cantidad → dirección → pago), recorrido de la primera vez, huevos para juntar y pantalla **Regalar o cargar** en Administración. Falta, por pedido de Ramón: cargar productos y liberar rubros desde Administración (plan maestro, punto 10).
- `guardian/`: cliente de la API de MGS, reporte mensual por restaurante (lo revisa una persona en **Reportes**) y los comandos `guardian_estado` y `guardian_enviar`.
- `docs/`:
  - propuesta aprobada (`etapa-0-propuesta.md`);
  - un doc por etapa, y uno por fase del plan de datos (`plan-datos-fase-0.md`);
  - guion de la demo del 19/10 (`demo-19-10.md`) y guía de revisión para Marcel (`para-marcel.md`);
  - análisis de la policy FLW (`guardian/analisis-policy-flw.md`);
  - respuestas sobre la API de Guardian/MGS (`guardian/respuestas-api-mgs.md`).

## Comandos

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # completar DJANGO_SECRET_KEY
python manage.py migrate
python manage.py cargar_demo --password "<contraseña de prueba>"
python manage.py test
python manage.py runserver
EGGO_WORLD_ACTIVO=True python manage.py runserver   # con Eggo World prendido, en /mundo/
python eggo-world/arte/dibujar.py   # vuelve a dibujar los sprites (necesita Pillow)
python manage.py guardian_estado   # revisa la conexión con Guardian sin escribir nada
python manage.py guardian_enviar   # manda a Guardian los reportes revisados (escribe en el Guardian real)
```

## Estado (07/10/2026)

| Etapa | Contenido | Estado |
| --- | --- | --- |
| 0 | Propuesta | Aprobada |
| 1 | Captura | Aprobada |
| 2 | Tienda e impacto | Para revisar |
| 3 | Guardian | Para revisar; envío de prueba hecho |
| 4 | Entregables ANDE (demo 19/10/2026) | Para revisar |
| Datos | Plan de datos tras la auditoría (fases 0 a 5, hasta marzo de 2027) | Fase 0 para revisar y publicada en Render (`docs/plan-datos-fase-0.md`) |
| Arreglos | Errores y puntos flojos del estudio del 12/11 (`docs/arreglos-13-11.md`) | Para revisar, en la rama `claude/keen-heisenberg-xon3e4` |
| Bultos y entregas | Retiro por bultos, diferencia a impropios y registrar entrega (`docs/bultos-y-entregas.md`) | Para revisar, en el PR #12 |
| Larvas y granja | Carga semanal de larvas y huevos por período y por granja (`docs/larvas-y-granja.md`) | Para revisar, en el PR #12 |
| 5 | Experiencia de cliente y restaurante: más simple, clara y estética en el celular; que el cliente se arregle solo (recuperar contraseña por email, entrar con el email, registro más corto) | Después de la respuesta de Marcel |

| Eggo World | Chacra en pixel art para clientes: adoptar gallinas, juntar y pedir huevos, tienda con dos precios, Eggos, levantes de residuos (pedido de Ramón, 13/11). Reemplaza a la Etapa 5 | Primera construcción para revisar (`docs/eggo-world-etapa-1.md`), apagada hasta poner `EGGO_WORLD_ACTIVO`. Google y Mercado Pago sin probar de verdad |

Todas las etapas pasan a la revisión de Marcel (`docs/para-marcel.md`).

**Etapa 3 (Guardian).** Usa estas variables de entorno, cargadas según el instructivo que tiene Ramón:

- `GUARDIAN_URL`
- `GUARDIAN_POLICY_ID`
- `GUARDIAN_PROPONENTE_EMAIL` y `GUARDIAN_PROPONENTE_PASSWORD`
- `GUARDIAN_R001_EMAIL` y `GUARDIAN_R001_PASSWORD`

El MGS hace el login con `POST /accounts/loginByEmail`. Detalle de la API en `docs/guardian/analisis-policy-flw.md`.

Antes de escribir código, leé `docs/guardian/respuestas-api-mgs.md`, que trae lo que cambia el diseño:

- **Tokens:** el access token dura 60 s, así que el login se hace una vez por usuario y después solo se renueva el token.
- **Privacidad:** el mint publica los documentos de origen en IPFS, así que a Guardian van solo códigos seudónimos.
- **Versión nueva de la policy:** cada usuario vuelve a elegir su rol, salvo que se use la migración.
- **Dry Run:** no sirve para probar el login de varios usuarios.

Lo que Ramón dejó hecho en Guardian (MGS 1.6.1), según el instructivo, el 05/10/2026:

- Policy FLW (`FWLI001.policy`) importada y publicada con la cuenta Standard Registry `Eggologic_Standard`.
- Usuarios, cada uno con el rol de permisos `Default policy user` y la policy asignada:

  | Usuario | Rol en la policy |
  | --- | --- |
  | `Eggologic_Proponente` | Project_Proponent |
  | `Eggologic_vvb` | VVB (CarboSur) |
  | `Eggologic_r001` | Project_Participating_Entity. El alta quedó con el nombre comercial, no `R-001` (ver `docs/etapa-3.md`) |

- El Proponente aprobó al restaurante y el Standard Registry aprobó al VVB.
- Red del entorno: `guardianservice.app` y `testnet.mirrornode.hedera.com` permitidos.

Lo primero en la Etapa 3:

1. Comprobar que las seis variables existen. Mirar solo los nombres, nunca imprimir los valores.
2. Probar el login de los dos usuarios.
3. Confirmar que la policy corre en testnet.

Cosas de MGS que aprendimos:

- Las invitaciones se mandan desde la cuenta de administrador del tenant, no desde el Standard Registry.
- Un usuario sin el rol `Default policy user` recibe "Access Restricted" y errores 403.
- La policy no deja corregir un alta aprobada: si se revoca, vuelve a "esperando aprobación" con el mismo documento.
- El restaurante solo puede enviar reportes cuando hay un proyecto validado. El proyecto "Eggologic · FLW Nodo 1 (Maldonado)" quedó validado el 06/10/2026.
- Al validar un proyecto, Guardian guarda una copia (`approved_project`) además del original (`project`).
- Guardian procesa los envíos en segundo plano: un reporte recién enviado tarda en aparecerle al Proponente.
- La policy deja el reporte del restaurante en "Waiting for Verification" aunque ya esté aprobado. **No aprobar reportes desde MGS**: se mintearía dos veces. La app se fija en la copia `approved_entity_report`.
- Envío de prueba real hecho el 06/10: "PRUEBA · … R-001 2026-09", 0,21 FGET minteados a R-001.

**Reporte mensual (decisiones de Ramón, 06/10).** Un reporte por restaurante por mes. Lo revisa una persona de Eggologic, y la app lo manda como el restaurante y lo aprueba como Proponente, lo que mintea FGET. Las tCO2e usan un factor provisorio hasta que CarboSur dé el suyo. Detalle en `docs/etapa-3.md`.

**Hosting: Render, planes gratis** (decisiones de Ramón, 06/10). Configuración en `render.yaml`: web y PostgreSQL gratis. Sin cron (los reportes se mandan con el botón **Enviar al registro** de Reportes) y sin disco: las fotos de los retiros se guardan en la base (`captura/almacen.py`). En línea en https://eggologic.onrender.com desde el 06/10. **Desde el 13/10 Render publica la rama `main`**: todo lo que entra ahí sale en línea, así que se entra por PR con los tests en verde. La contraseña SMTP (`DJANGO_EMAIL_SMTP_PASSWORD`) está en el grupo `eggologic-guardian`. Ramón decidió pagar la base cerca del vencimiento, antes del 04/11. **La base gratis vence el 04/11/2026**: antes hay que pasarla a pago o exportar un respaldo. El primer admin lo crea `build.sh` con `crear_admin`. Las credenciales de Guardian van en el grupo de variables `eggologic-guardian` del panel, nunca en el repo. Pasos y cómo pasar a pago en `docs/etapa-3.md`.

**Plan de datos (decisiones de Ramón, 07/10).** El pesaje se hace en la planta, con una balanza DingQi DQEH01301 de plataforma de 300 kg. El chofer anota solo el restaurante y la cantidad de bultos, y sigue sacando la foto. Los bultos son cajones de leche de 2,2 kg vacíos: la tara es la cantidad de cajones por 2,2 kg. La base de Render pasa a un plan pago antes del 04/11/2026. En la app, la revisión de Eggologic se dice "revisado"; "verificado" queda para la verificación externa (UNIT).

**Respuestas a Marcel (decisiones de Ramón, 12/10).**
- Durante el piloto sigue la policy actual: FGET en tCO2e. La v2 por kg, con Eggos, llega cuando CarboSur dé sus factores.
- Mientras tanto, en la pantalla FGET se presenta como Eggos. Al migrar a la v2 se hace un mint compensatorio; la custodia es de Eggologic. La cifra de Eggos que ve el restaurante se calcula por kg en la app, no es el saldo de FGET en tCO2e, y el mint compensatorio usa ese número (Ramón, 12/10).
- El CIN queda para después del piloto (Nivel D).
- La dirección de envío se pide al hacer el primer pedido, no en el registro.
- Mails: dominio `eggologic.org`, casilla `info@eggologic.org` en Google Workspace. Kit se usa para campañas; falta elegir el servicio de mails transaccionales.
- Se esperan 5 restaurantes en los próximos meses: las credenciales de Guardian siguen en variables de entorno.
- Marcel decide la rama `main` con PRs y el login con usuario o email.

**En uso real desde el 14/10.** Primer retiro real de El Popu cargado por el chofer y clasificado por la planta. La web pasó a un plan pago de Render el 14/10 (en el gratis no salía el SMTP a Gmail) y la recuperación de contraseña funciona. Mañana (15/10): larvas (lotes BSF), granja y entregas de huevos a clientes.

**Pendientes (14/10).** Los PR #1, #2 y #4 de Marcel (login con email, recuperar contraseña, dirección en el primer pedido) entraron a `main` el 14/10. Prioridad de Ramón: registrar los retiros de El Popu y las entregas de huevos a El Popu y a otra clienta.
- **Pantalla "Registrar entrega"** para administración u operador: cliente o restaurante, producto, cantidad, fecha y forma de pago; queda como pedido entregado. Hoy un pedido solo lo crea el comprador desde la tienda, y desde el admin no se pueden cargar.
- **Arreglo de la tienda para restaurantes:** desde los PR de Marcel, un restaurante que entra a la tienda da error 500 (falta importar `Cliente`, y la redirección no contempla restaurantes).
- Falta la migración de `Cliente` (`telefono` y `direccion` opcionales), y hay 2 tests desactualizados (registro y `crear_admin`).
- Login con email: error 500 si dos usuarios comparten email. Registro con un email ya usado: error 500.
- **Pregunta abierta (Ramón, 14/10): ¿chofer y planta necesitan identidad (DID) en Guardian?** Hoy no: a Guardian solo va el reporte mensual por restaurante (usuario R-001) aprobado por el Proponente, y quién midió queda en la app. Firmar cada retiro con la identidad de quien lo midió sería un cambio de la policy (v2): decidir con CarboSur y Marcel.
- **Pregunta abierta (Ramón, 14/10): ¿cada retiro a Guardian el mismo día, o el reporte mensual?** Hoy van por mes y por restaurante (un mint por reporte). Registrar cada retiro sería un cambio de diseño, probablemente una policy v2 que acepte registros sin mintear. Decidir con Marcel y CarboSur.
- **Identidades en Guardian (16/10):** Standard Registry (`Eggologic_Standard`), Proponente, VVB (CarboSur), R-001 y, según Ramón, chofer y planta (creados el 16/10 para firmar por separado). La policy actual no tiene un rol para chofer ni planta: hasta que la v2 lo agregue, sus identidades no pueden firmar nada.
- **Decisión de Ramón (16/10): el envío a Guardian pasa a ser diario y automático.** A definir antes de programarlo: si se mantiene la revisión humana (P-5) o se reemplaza por alertas; cada envío mintea FGET, y un día de un restaurante puede dar tan pocas tCO2e que el mint redondee a cero según los decimales del token; el automático corre como Cron Job de Render con `guardian_enviar`.
- Usuarios en línea (14/10): `chofer`, `planta`, `granja`, `carbosur`, `ClienteTest1`, `ramon` e `info@eggologic.org`. `ramon` e `info@` comparten email: cambiar el de `ramon`. Falta el usuario Restaurante de El Popu.
- Mientras no exista la Fase 1: el chofer carga en kg el neto pesado en planta (bruto − cajones × 2,2 kg), y la planta anota cajones y bruto en observaciones.

**Hallazgos de uso real (Ramón, 24/10, tras dos semanas usando la app).** Decisiones:
1. **Guardian diario y automático, todos los días a las 18:00** (hora de Montevideo). Se reporta todo, aunque algún dato salga mal: los errores se corrigen con un reporte de corrección, nunca editando el original. Ramón no encontró en la app dónde se enviaba a mano.
2. **Retiro por bultos:** el chofer pesa de a un cajón (dos bolsas por cajón). Carga cada bulto con su peso, la app los suma, y al final saca una sola foto de todo y envía el retiro.
3. **Clasificación en planta con kg y foto:** la planta pesa kg de restos vegetales, de residuos de plato y de impropios, sube una foto y envía.
4. **Producción de huevos por período** (por ejemplo, del 1 al 30 de octubre, o 15 días), no por día. Ramón elige el período.
5. **Varios lotes de larva por período:** al cargar la producción del período se eligen los lotes que alimentaron a las gallinas.

**Eggo World y estructura descentralizada (Ramón, 13/11). Solo planes, nada construido.** Dos documentos: `docs/eggo-world-plan-maestro.md` y `docs/estructura-descentralizada.md`.
- Eggo World tiene dos objetivos: pagos adelantados (adoptar una gallina = pagar por adelantado su producción de 2 años) y educar. Juego liviano: un toque de color, nadie colgado jugando. El pixel art lo dibuja Claude.
- Datos de Ramón: producir un huevo cuesta $ 5 a $ 6; una gallina pone 200 a 250 huevos por año; los residuos hoy no le dan ganancia (las larvas comen sobre todo afrechillo): son inversión en educación.
- Los Eggos tienen valor real y se pueden comprar; pagos con Mercado Pago (tarjeta y suscripción). Los residuos no dan Eggos: el levante se paga con Eggos y devuelve larvas que suben la producción de la gallina.
- Propuestas sin confirmar (SUPUESTO): 1 Eggo = $ 1; gallina de 2 años a 3.600 Eggos con 400 huevos garantizados; 5 % de vuelta en compras; Eggos solo en la base de la app, no en Hedera (choca con la decisión del 12/10 de mostrar FGET como Eggos: decidir con Marcel y CarboSur).
- **Confirmado por Ramón (13/11):** gallina de 2 años a 3.600 (confirmar que son pesos); Eggos fuera de Hedera; unas 60 gallinas en postura; envíos gratis y baratos, solo en la zona (El Tesoro y La Barra). Esto reemplaza la decisión del 12/10 de mostrar FGET como "Eggos": falta el nombre nuevo del impacto verificado (propuesta de Claude: "Rescates", 1 por kg; Ramón sugirió "Waste Coins"). Avisar a Marcel y a CarboSur.
- **Empresa y socios (Ramón, 13/11):** Lucas 50 %; Ramón y Cami 50 %. Camino Verde presta la tierra y recibe el 10 % de la producción. La Nona invierte en infraestructura y recibe el 15 %. El gallinero nuevo (50 gallinas, 3.000, a confirmar si son dólares) lo paga un inversor que recibe el 15 %, con derecho de recompra para Eggologic.
- **Más confirmaciones de Ramón (13/11):** los 3.600 son pesos; 1 Eggo = $ 1; 5 % de vuelta en compras; levante a 60 Eggos y 1 huevo extra por kg; el impacto verificado en Hedera se llama **Rescates** (1 por kg; el token sigue siendo FGET hasta la policy v2); Lucas está de acuerdo con vender producción por adelantado.
- **Experiencia visual de Eggo World (Ramón, 13/11):** pantalla de carga con frases tipo Los Sims; una sola pantalla, la chacra, de la que nunca se sale; sin pestañas: los botones son objetos de la chacra y abren un panel encima; chacra vacía con pajarito y caracol; gallinas con comportamiento (caminan, comen bichitos) a las que se les da comida, agua y caricias. Poco código y fácil para Marcel.
- **Acuerdos con socios (Ramón, 13/11):** todo en pesos (gallinero nuevo: $ 120.000). El gallinero es del inversor; las gallinas y la reposición, de Eggologic; puede vender sus huevos; si quiere efectivo se le paga la ganancia (unos $ 4 por huevo); Ramón evalúa bajarle de 15 % a 10 %. La Nona presta la plata: 15 % de todo el predio hasta devolverle, después 10 %.
- **Ramón (13/11, última tanda):** Eggologic es una SAS ya constituida. El costo de $ 5 a $ 6 por huevo no incluye su tiempo. Todavía no habló con el inversor del gallinero. La Nona prestó 4.340 (a confirmar si son dólares). Cree tener cuenta de vendedor de Mercado Pago a nombre de la empresa. No quiere probar la adopción a mano: quiere construir Eggo World directamente cuando el plan esté cerrado. **Sigue sin construirse nada hasta que lo diga.**
- **Ramón (13/11, cierre del plan):** La Nona prestó USD 4.340; se esperan unos 60 huevos por día ahí y devolverle en 4 a 8 años; a ella no la apura. Gallinas de dos años, de un año y mensual (por suscripción). El código de Eggo World va en una carpeta `eggo-world/` de este repo (decisión delegada a Claude).
- **Ramón (13/11, después del cierre):** el abogado y el contador dijeron que no hay problema con la gallina prepaga. Cada huevo que recibe La Nona descuenta $ 10 de su deuda. La identidad visual la arma Ramón en Claude Design con el prompt de `docs/eggo-world-prompt-identidad.md`; cuando la traiga, se sigue con el código.
- **Arte de Eggo World (Ramón, 13/11):** primer paquete de Claude Design en `docs/eggo-world-arte/`: paleta de 16 colores (verde Eggologic `#1d583b`, yema `#f5b921`, contorno tinta `#0c2a1f`) y 15 sprites quietos en grilla de 16×16. Faltan animaciones, balde, maple, chacra vertical, tipografías y piezas de interfaz (lista en el plan, punto 8). El logo real es un huevo de línea blanca con espiral sobre verde oscuro, con la frase "Huevos regenerativos".
- **Precios y socios de Eggo World (Ramón, 13/11):** se puede usar solo para comprar huevos. Pagando con plata: precio lleno y 3 % de vuelta en Eggos (ya no 5 %). Pagando con Eggos: 5,5 % menos; 7,5 % menos con la insignia de socio. Recarga en paquetes de 500, 1.000 o 2.000. Socio = un mes entero con 1.000 Eggos o más: descuento mayor, prioridad de stock, acceso primero y precio congelado. Sin intereses. El arte que falta lo dibuja Claude en el estilo del paquete.
- **Últimas definiciones antes de construir (Ramón, 13/11):** disponibilidad como número fijo editable desde administración (arranca en 200 huevos); el chofer pesa el balde de hogares al retirarlo; larvas a los 14 días; cuenta regresiva de entrega (24 h por defecto) que administración puede reemplazar por día y hora exactos; Eggo World arranca solo para consumidores; las planillas de Ramón se conectan más adelante. El plan está cerrado; falta la orden de Ramón para empezar a construir.
- **Construcción (13/11):** Ramón pidió construir todo de una, sin revisiones intermedias. Quedó hecho y apagado; la lista de lo que falta está en `docs/eggo-world-etapa-1.md`. La chacra es HTML, CSS y JavaScript sin compilar, servida por Django en `/mundo/` (no React ni un sitio aparte).
- **Segunda tanda, mientras se espera el merge (Ramón, 14/11):** se agregó, en el mismo PR #13, que cancelar un pedido devuelva los Eggos y los huevos disponibles (pantalla en Administración), y dos páginas públicas de privacidad y de términos (`/privacidad/`, `/terminos/`), con un primer texto de Claude sin revisión legal todavía. 160 tests.
- **Puesta en marcha (Ramón, 13/11):** el merge del PR #13 lo hace Marcel. Google: proyecto "Eggo World" creado con `info@eggologic.org`, en modo prueba (solo entran los usuarios de prueba; falta publicarlo, y para eso hacen falta los textos de privacidad y términos). Mercado Pago: al principio se cobra con la cuenta personal de Ramón (avisó a Lucas y al contador); primero con credenciales de prueba. **Pendiente: abrir la cuenta de Mercado Pago de la SAS y cambiar el token antes de ofrecer gallinas en serio.**
- Nodos: incubadora (casa de Ramón), planta BSF (terreno lindero), Camino Verde (gallinas; viene otro gallinero con un socio inversor), La Nona / Iguzquiza / Miramar Acres (nuevo, con huerta); cerdos en unos meses. La app necesita un modelo `Nodo`, a sumar junto con la producción por período.
**Decisiones de Ramón (12 y 13/11).**
- **El envío a Guardian queda como está:** mensual, por restaurante, con el botón de Reportes. Reemplaza la decisión del envío diario automático. Octubre de R-001 quedó registrado el 12/11 (165,0 kg, 0,05 tCO2e).
- **A Guardian importa el residuo:** kg levantados e impropios, con vegetales y plato separados. Lotes, granja y ventas quedan en la app.
- **Tara:** Ramón tara la balanza con un cajón vacío, así que los pesos que se cargan ya son netos. No se descuenta la tara en la app.
- **App de clientes:** Ramón quiere una app nueva para vender y dar Eggos. Queda para después de los arreglos y de la captura, a diseñar con Marcel; antes hay que definir qué es un Eggo para un cliente. La tienda actual queda mínima.
- **Factor provisorio y credenciales por variable de entorno:** quedan así por ahora.
- **Render (reporte del 12/11):** web y base en planes pagos, sin vencimiento. Un solo respaldo, del 05/11. Sin Cron Job. El Blueprint sigue la rama `claude/peaceful-bardeen-4k285s` con sincronización automática, no `main`.
- **En línea (12/11):** 13 retiros de El Popu, sin lotes, sin registros de granja y sin pedidos. Cada bulto está cargado como un retiro aparte.
- **Diferencia en la clasificación:** si impropios + vegetales + plato suma menos que lo levantado, la diferencia se carga a impropios como estimación. Vale también para los retiros ya cargados.
- **Retiro por bultos:** un cajón por vez, cada uno con su peso y su foto, todos en un solo retiro del día. Los 13 retiros anteriores quedan como están.
- **PR #12** (rama `claude/keen-heisenberg-xon3e4`): arreglos, bultos y registrar entrega. Lo aprueba Marcel.
- **Dolor de Ramón (13/11):** cargar le lleva demasiado. Hay lotes, granja y entregas sin cargar, y residuos que procesó sin pesar. Lo que sigue tiene que hacer la carga más corta, no más completa.
- **Respuestas de Ramón (13/11):** lo que se procesó sin pesar no se carga, ni como estimación. La fecha del retiro es siempre la de la carga: se carga en el día. La clasificación sigue en su pantalla aparte.
- **Larvas y granja (13/11):** de las larvas se anota, por semana, los huevos de larva recibidos (en gramos) y las bateas armadas; cada batea lleva de 7 a 10 kg de residuo mezclado con afrechillo. De la granja, los huevos de un período y de qué granja vinieron. Camino Verde e Eguzquiza son las granjas donde están las gallinas; las larvas se crían en la planta de Ramón. Reemplaza los puntos 4 y 5 del 24/10.
- **Granjas:** Camino Verde y Eguzquiza (nombre de la ruta que pasa enfrente; también se le dice Miramar Acres, por el barrio, o La Nona). En "Mi impacto", los kg de larvas se estiman a 2 kg por batea.
- **Trazabilidad por lote:** se deja de anotar por ahora (retiros de cada lote, cosecha, kg de larvas a las gallinas). Los campos quedan en la base, sin uso.
- **Orden de lo que sigue:** foto en la clasificación; Eggos en pantalla para el restaurante.

**Restaurantes nuevos (resolución temporal, 06/10).** Se cargan en la app desde el primer día; el usuario en Guardian se crea cuando entran en serio al piloto, con el alta solo con el código. Mientras tanto sus meses esperan en **Reportes**. No habrá restaurantes nuevos antes del 19/10.
