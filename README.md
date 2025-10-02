# Paper Reader 📄🤖

**Paper Reader** es una aplicación en Python que analiza papers científicos en formato PDF y genera resúmenes detallados en markdown destacando puntos importantes, metodologías y conclusiones.

## 🚀 Características

- **Extracción de texto avanzada**: Utiliza múltiples métodos (pdfplumber + PyPDF2) para extraer texto de PDFs
- **Análisis con IA**: Compatible con OpenAI GPT-4 y Anthropic Claude
- **Resúmenes detallados**: Genera reportes en español con estructura organizada
- **Formato markdown**: Salida en formato markdown para fácil lectura y edición
- **Interfaz de línea de comandos**: Fácil de usar desde la terminal

## 📋 Requisitos

- Python 3.7+
- Una API key de OpenAI o Anthropic
- Conexión a internet para el análisis con IA

## 🛠️ Instalación

1. **Clona o descarga este repositorio**

2. **Instala las dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configura tu API key**:
   - Copia el archivo `.env.example` a `.env`
   - Agrega tu API key de OpenAI o Anthropic:

   ```bash
   cp .env.example .env
   # Luego edita .env y agrega tu API key
   ```

   **Para OpenAI**:
   ```
   OPENAI_API_KEY=sk-your-openai-key-here
   ```

   **Para Anthropic**:
   ```
   ANTHROPIC_API_KEY=sk-ant-your-anthropic-key-here
   ```

## 🎯 Uso

### Uso básico
```bash
python paper_reader.py "ruta/al/paper.pdf"
```

### Especificar proveedor de IA
```bash
# Usar OpenAI GPT-4
python paper_reader.py "paper.pdf" --ai-provider openai

# Usar Anthropic Claude
python paper_reader.py "paper.pdf" --ai-provider anthropic

# Detección automática (default)
python paper_reader.py "paper.pdf" --ai-provider auto
```

### Ejemplos
```bash
# Analizar un paper local
python paper_reader.py "mi_paper_cientifico.pdf"

# Analizar con proveedor específico
python paper_reader.py "/home/usuario/documentos/research_paper.pdf" --ai-provider claude
```

## 📁 Estructura de archivos

```
PaperReader/
├── paper_reader.py          # Script principal
├── requirements.txt         # Dependencias Python
├── .env.example            # Plantilla de configuración
├── .env                    # Tu configuración (crear este archivo)
├── README.md               # Este archivo
└── results/                # Carpeta donde se guardan los análisis
    ├── paper1_analysis_20241002_143022.md
    ├── paper2_analysis_20241002_144155.md
    └── ...
```

## 📄 Formato del reporte generado

Cada análisis genera un archivo markdown con la siguiente estructura:

- **Título y Autores**
- **Resumen Ejecutivo**
- **Problema de Investigación**
- **Metodología**
- **Resultados Principales**
- **Puntos Clave** (innovaciones, limitaciones, implicaciones)
- **Conclusiones**
- **Impacto y Relevancia**
- **Referencias Importantes**
- **Recomendaciones para Investigación Futura**

## 🔧 Configuración avanzada

### Variables de entorno disponibles

| Variable | Descripción | Requerido |
|----------|-------------|-----------|
| `OPENAI_API_KEY` | API key de OpenAI para GPT-4 | Uno de los dos |
| `ANTHROPIC_API_KEY` | API key de Anthropic para Claude | Uno de los dos |

### Obtener API Keys

**OpenAI**:
1. Visita [platform.openai.com](https://platform.openai.com/api-keys)
2. Crea una cuenta y genera una API key
3. Agrega créditos a tu cuenta para usar GPT-4

**Anthropic**:
1. Visita [console.anthropic.com](https://console.anthropic.com/)
2. Crea una cuenta y genera una API key
3. Claude tiene un plan gratuito limitado

## ❌ Solución de problemas

### Error: "No AI service configured"
- Verifica que tu archivo `.env` existe y contiene una API key válida
- Asegúrate de que el archivo `.env` está en el mismo directorio que `paper_reader.py`

### Error: "Could not extract sufficient text from PDF"
- El PDF puede ser una imagen escaneada (necesitarías OCR)
- El PDF puede estar corrupto o protegido
- Intenta con otro PDF para verificar que el sistema funciona

### Error: "AI analysis failed"
- Verifica tu conexión a internet
- Verifica que tu API key es válida y tiene créditos disponibles
- El PDF puede ser demasiado largo para el modelo de IA

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una branch para tu feature
3. Commit tus cambios
4. Push a la branch
5. Crea un Pull Request

## 📜 Licencia

Este proyecto es de código abierto. Úsalo libremente para tus proyectos académicos y de investigación.

## 🆘 Soporte

Si encuentras algún problema o tienes sugerencias:

1. Revisa la sección de solución de problemas
2. Verifica que tienes todas las dependencias instaladas
3. Asegúrate de que tu API key está configurada correctamente

---

**¡Feliz análisis de papers! 📚✨**