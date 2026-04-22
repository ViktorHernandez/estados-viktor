# Procesador de Estados de México
**Viktor Raúl Hernández Vargas** | Al03003728 | Universidad Tecmilenio

Pipeline AWS que lee `data.txt`, procesa estadísticas de los 32 estados de México, genera `resultado.txt` y despliega una página web en S3.

## Estructura del repositorio

```
estados-viktor/
  app/
      index.html      página web que muestra los resultados
      logo.png        logo Universidad Tecmilenio
  data.txt            datos de los 32 estados (entrada)
  procesar.py         script Python que filtra y procesa los datos
  buildspec.yml       instrucciones para AWS CodeBuild
  Dockerfile          imagen Docker para pruebas locales
  README.md
```

## Qué hace el programa

Lee `data.txt` con datos de temperatura, humedad, costos y tiempos de traslado de los 32 estados. Aplica los siguientes filtros:

- Estados con temperatura >= 28 grados
- Estados con humedad >= 70%
- Top 5 más económicos por costo total (alojamiento + transporte)
- Top 5 más caros
- Estados cercanos a CDMX (traslado <= 5 horas)

Genera `resultado.txt` con el reporte completo y actualiza `backup.log` con cada ejecución.

## Correr localmente con Python

```bash
python procesar.py
```

## Correr con Docker

```bash
docker build -t estados-viktor .
docker run estados-viktor
```

## Pipeline AWS

| Etapa | Servicio | Acción |
|-------|---------|--------|
| Source | GitHub App | Obtiene el código del repo |
| Build | AWS CodeBuild | Ejecuta procesar.py y valida resultado.txt |
| Deploy | Amazon S3 | Publica index.html y resultado.txt |

**Recursos AWS:**
- Bucket S3: `estados-viktor-2026`
- CodeBuild: `estados-viktor-build`
- Pipeline: `estados-viktor-pipeline`

## Columnas de data.txt

| Columna | Descripción |
|---------|-------------|
| Estado | Nombre del estado |
| Temperatura | Temperatura promedio en grados C |
| Humedad | Humedad relativa en % |
| Costo_Alojamiento | Costo por noche en MXN |
| Costo_Transporte | Costo de transporte en MXN |
| Dias_Promedio | Días recomendados de visita |
| Tiempo_Traslado | Horas de traslado desde CDMX |
