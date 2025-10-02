#!/usr/bin/env python3
"""
Paper Reader - Scientific Paper Analyzer and Summarizer

This application reads scientific papers (PDF format) and generates detailed
markdown summaries highlighting key points, methodologies, and conclusions.
"""

import os
import sys
import re
import argparse
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# PDF processing
import PyPDF2
import pdfplumber

# AI services
import openai
from anthropic import Anthropic

class PaperReader:
    def __init__(self):
        """Initialize the Paper Reader with API configurations."""
        load_dotenv()
        self.openai_client = None
        self.anthropic_client = None

        # Initialize AI clients based on available API keys
        if os.getenv('OPENAI_API_KEY'):
            try:
                # Use the stable OpenAI v0.28.1 format
                import openai
                openai.api_key = os.getenv('OPENAI_API_KEY')
                self.openai_client = openai
            except Exception as e:
                print(f"Warning: Could not initialize OpenAI client: {e}")
                self.openai_client = None

        if os.getenv('ANTHROPIC_API_KEY'):
            try:
                self.anthropic_client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
            except Exception as e:
                print(f"Warning: Could not initialize Anthropic client: {e}")
                self.anthropic_client = None

        self.results_dir = Path("results")
        self.results_dir.mkdir(exist_ok=True)

    def extract_text_from_pdf(self, pdf_path):
        """
        Extract text from PDF using multiple methods for best results.

        Args:
            pdf_path (str): Path to the PDF file

        Returns:
            str: Extracted text content
        """
        text = ""
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        # Method 1: Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
        except Exception as e:
            print(f"Warning: pdfplumber failed: {e}")

        # Method 2: Fallback to PyPDF2 if pdfplumber fails or produces little text
        if len(text.strip()) < 100:
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n\n"
            except Exception as e:
                print(f"Warning: PyPDF2 also failed: {e}")

        if len(text.strip()) < 50:
            raise ValueError("Could not extract sufficient text from PDF. The file might be image-based or corrupted.")

        return text.strip()

    def chunk_text(self, text, max_chars=8000):
        """Split text into chunks that fit within token limits."""
        chunks = []
        sentences = text.split('. ')
        current_chunk = ""

        for sentence in sentences:
            if len(current_chunk + sentence) < max_chars:
                current_chunk += sentence + ". "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks

    def analyze_paper_with_ai(self, text, ai_provider="auto"):
        """
        Analyze the paper text using AI to generate a comprehensive summary.

        Args:
            text (str): The extracted paper text
            ai_provider (str): "openai", "anthropic", or "auto"

        Returns:
            str: AI-generated analysis and summary
        """

        # Check text length and split if necessary
        if len(text) > 10000:  # Roughly 2500-3000 tokens
            print(f"📄 Texto largo detectado ({len(text):,} caracteres), dividiendo en secciones...")
            chunks = self.chunk_text(text)
            summaries = []

            for i, chunk in enumerate(chunks):
                print(f"🔍 Procesando sección {i+1}/{len(chunks)}...")
                chunk_summary = self._analyze_chunk(chunk, ai_provider, i+1, len(chunks))
                if chunk_summary:
                    summaries.append(chunk_summary)

            # Combine summaries
            return self._combine_summaries(summaries, ai_provider)
        else:
            return self._analyze_chunk(text, ai_provider, 1, 1)

    def _analyze_chunk(self, text, ai_provider, chunk_num, total_chunks):
        """Analyze a single chunk of text."""
        if total_chunks > 1:
            prompt = f"""
            You are a scientific research analyst. Analyze this section ({chunk_num}/{total_chunks}) of a scientific paper and extract key information in Spanish:

            **Para esta sección, identifica:**
            - Conceptos clave y definiciones importantes
            - Metodologías mencionadas
            - Resultados o datos específicos
            - Conclusiones parciales
            - Autores y referencias mencionadas

            Sé conciso pero completo. Usa formato markdown.

            Texto de la sección:
            """
        else:
            prompt = """
            You are a scientific research analyst. Analyze the following scientific paper and create a comprehensive summary in Spanish that includes:

            1. **Título y Autores**: Título completo del paper y lista de autores principales
            2. **Resumen Ejecutivo**: Resumen conciso del propósito y hallazgos principales (2-3 párrafos)
            3. **Problema de Investigación**: Qué problema específico aborda el paper
            4. **Metodología**: Descripción detallada de los métodos utilizados
            5. **Resultados Principales**: Los hallazgos más importantes con datos específicos
            6. **Puntos Clave**:
               - Innovaciones o contribuciones principales
               - Limitaciones del estudio
               - Implicaciones prácticas
            7. **Conclusiones**: Las conclusiones principales de los autores
            8. **Impacto y Relevancia**: Cómo este trabajo contribuye al campo de estudio
            9. **Referencias Importantes**: Menciona algunos trabajos clave citados
            10. **Recomendaciones para Investigación Futura**: Qué sugieren los autores para trabajo futuro

            Usa formato markdown con encabezados apropiados. Sé detallado pero conciso, destacando la información más relevante e importante.

            Paper text:
            """

        full_prompt = prompt + text

        # Choose AI provider
        if ai_provider == "auto":
            if self.anthropic_client:
                ai_provider = "anthropic"
            elif self.openai_client:
                ai_provider = "openai"
            else:
                raise ValueError("No AI service configured. Please set OPENAI_API_KEY or ANTHROPIC_API_KEY")

        try:
            if ai_provider == "anthropic" and self.anthropic_client:
                response = self.anthropic_client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=4000,
                    messages=[{"role": "user", "content": full_prompt}]
                )
                return response.content[0].text

            elif ai_provider == "openai" and self.openai_client:
                # Use GPT-3.5-turbo for lower cost and rate limits
                response = self.openai_client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": full_prompt}],
                    max_tokens=2000,
                    temperature=0.3
                )
                return response.choices[0].message.content

            else:
                raise ValueError(f"AI provider '{ai_provider}' not available or not configured")

        except Exception as e:
            raise Exception(f"AI analysis failed: {str(e)}")

    def _combine_summaries(self, summaries, ai_provider):
        """Combine multiple chunk summaries into a comprehensive report."""
        combined_text = "\n\n---\n\n".join(summaries)

        combine_prompt = """
        You are a scientific research analyst. Below you have multiple analysis sections of a scientific paper.
        Combine them into a single, comprehensive summary in Spanish that includes:

        1. **Título y Autores**: Título completo del paper y lista de autores principales
        2. **Resumen Ejecutivo**: Resumen conciso del propósito y hallazgos principales (2-3 párrafos)
        3. **Problema de Investigación**: Qué problema específico aborda el paper
        4. **Metodología**: Descripción detallada de los métodos utilizados
        5. **Resultados Principales**: Los hallazgos más importantes con datos específicos
        6. **Puntos Clave**:
           - Innovaciones o contribuciones principales
           - Limitaciones del estudio
           - Implicaciones prácticas
        7. **Conclusiones**: Las conclusiones principales de los autores
        8. **Impacto y Relevancia**: Cómo este trabajo contribuye al campo de estudio
        9. **Referencias Importantes**: Menciona algunos trabajos clave citados
        10. **Recomendaciones para Investigación Futura**: Qué sugieren los autores para trabajo futuro

        Elimina información duplicada y organiza todo de manera coherente.

        Secciones del análisis:
        """ + combined_text

        try:
            if ai_provider == "anthropic" and self.anthropic_client:
                response = self.anthropic_client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=3000,
                    messages=[{"role": "user", "content": combine_prompt}]
                )
                return response.content[0].text

            elif ai_provider == "openai" and self.openai_client:
                response = self.openai_client.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": combine_prompt}],
                    max_tokens=2500,
                    temperature=0.3
                )
                return response.choices[0].message.content

        except Exception as e:
            print(f"Warning: Could not combine summaries: {e}")
            # Return concatenated summaries as fallback
            return "\n\n".join([f"## Sección {i+1}\n\n{summary}" for i, summary in enumerate(summaries)])

    def generate_markdown_report(self, paper_path, analysis, original_text):
        """
        Generate a markdown report and save it to the results directory.

        Args:
            paper_path (str): Path to the original PDF
            analysis (str): AI-generated analysis
            original_text (str): Original extracted text

        Returns:
            str: Path to the generated markdown file
        """
        paper_name = Path(paper_path).stem
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Create a clean filename
        clean_name = re.sub(r'[^\w\-_\.]', '_', paper_name)
        md_filename = f"{clean_name}_analysis_{timestamp}.md"
        md_path = self.results_dir / md_filename

        # Generate the markdown content
        markdown_content = f"""# Análisis de Paper Científico: {paper_name}

**Archivo Original**: `{Path(paper_path).name}`
**Fecha de Análisis**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Generado por**: Paper Reader v1.0

---

{analysis}

---

## Información Técnica

- **Caracteres extraídos del PDF**: {len(original_text):,}
- **Páginas procesadas**: Estimado {len(original_text) // 3000} páginas
- **Método de extracción**: pdfplumber + PyPDF2 (fallback)

---

## Notas

Este análisis fue generado automáticamente usando inteligencia artificial. Se recomienda revisar el paper original para obtener todos los detalles específicos y validar la información presentada.

*Generado por Paper Reader - Scientific Paper Analyzer*
"""

        # Save the markdown file
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        return str(md_path)

    def process_paper(self, pdf_path, ai_provider="auto"):
        """
        Complete pipeline to process a scientific paper.

        Args:
            pdf_path (str): Path to the PDF file
            ai_provider (str): AI provider to use

        Returns:
            str: Path to the generated markdown report
        """
        print(f"📄 Procesando paper: {pdf_path}")

        # Step 1: Extract text
        print("🔍 Extrayendo texto del PDF...")
        try:
            text = self.extract_text_from_pdf(pdf_path)
            print(f"✅ Texto extraído: {len(text):,} caracteres")
        except Exception as e:
            print(f"❌ Error extrayendo texto: {e}")
            return None

        # Step 2: AI Analysis
        print(f"🤖 Analizando con IA ({ai_provider})...")
        try:
            analysis = self.analyze_paper_with_ai(text, ai_provider)
            print("✅ Análisis completado")
        except Exception as e:
            print(f"❌ Error en análisis IA: {e}")
            return None

        # Step 3: Generate Report
        print("📝 Generando reporte markdown...")
        try:
            report_path = self.generate_markdown_report(pdf_path, analysis, text)
            print(f"✅ Reporte generado: {report_path}")
            return report_path
        except Exception as e:
            print(f"❌ Error generando reporte: {e}")
            return None


def main():
    """Main function to handle command line interface."""
    parser = argparse.ArgumentParser(description="Paper Reader - Analyze scientific papers and generate detailed summaries")
    parser.add_argument("pdf_path", help="Path to the PDF file to analyze")
    parser.add_argument("--ai-provider", choices=["openai", "anthropic", "auto"],
                        default="auto", help="AI provider to use (default: auto)")
    parser.add_argument("--version", action="version", version="Paper Reader 1.0")

    args = parser.parse_args()

    # Verify PDF file exists
    if not Path(args.pdf_path).exists():
        print(f"❌ Error: PDF file not found: {args.pdf_path}")
        sys.exit(1)

    # Initialize and run
    reader = PaperReader()

    # Check if AI services are configured
    if not reader.openai_client and not reader.anthropic_client:
        print("❌ Error: No AI service configured!")
        print("Please set one of the following environment variables:")
        print("  - OPENAI_API_KEY (for OpenAI GPT-4)")
        print("  - ANTHROPIC_API_KEY (for Claude)")
        print("\nCreate a .env file in the project directory with:")
        print("OPENAI_API_KEY=your_key_here")
        print("# or")
        print("ANTHROPIC_API_KEY=your_key_here")
        sys.exit(1)

    # Process the paper
    result = reader.process_paper(args.pdf_path, args.ai_provider)

    if result:
        print(f"\n🎉 ¡Proceso completado exitosamente!")
        print(f"📁 Archivo generado: {result}")
        print(f"📂 Carpeta de resultados: {Path('results').absolute()}")
    else:
        print("\n❌ El proceso falló. Revisa los errores anteriores.")
        sys.exit(1)


if __name__ == "__main__":
    main()