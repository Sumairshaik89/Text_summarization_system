"""Script to generate test asset files (DOCX, PDF, PNG, WAV) for local testing."""

import os
import math
import struct
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DOCS_DIR = DATA_DIR / "sample_documents"
IMAGES_DIR = DATA_DIR / "sample_images"
AUDIO_DIR = DATA_DIR / "sample_audio"

os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)


def generate_sample_docx():
    """Generates sample Word document."""
    try:
        import docx
        doc = docx.Document()
        doc.add_heading("Quantum Computing and Post-Quantum Cryptography", level=1)
        doc.add_paragraph(
            "Quantum computing represents a paradigm shift in computational physics and information theory. "
            "Unlike classical binary computing architectures that encode information in discrete bits (0 or 1), "
            "quantum computers utilize quantum bits or qubits. Qubits exploit quantum mechanical phenomena such as "
            "superposition and quantum entanglement to evaluate vast combinatorial solution spaces simultaneously."
        )
        doc.add_heading("Algorithmic Breakthroughs", level=2)
        doc.add_paragraph(
            "Shor's algorithm demonstrates polynomial-time factorization of large prime integers, posing a mathematical "
            "threat to ubiquitous public-key encryption schemes such as RSA and Elliptic Curve Cryptography (ECC). "
            "Grover's algorithm provides quadratic speedup for unstructured database search queries, effectively halving "
            "the security strength of symmetric cryptographic ciphers like AES-256 unless key sizes are doubled."
        )
        doc.add_heading("Post-Quantum Cryptographic Standards", level=2)
        doc.add_paragraph(
            "In response to the advent of quantum advantage, standard-setting organizations such as the National Institute "
            "of Standards and Technology (NIST) have finalized post-quantum cryptographic standards. "
            "Lattice-based cryptography, code-based cryptography, and multivariate polynomial systems form the foundation "
            "of quantum-resistant encryption algorithms designed to safeguard secure digital communications."
        )
        table = doc.add_table(rows=1, cols=3)
        hdr_cells = table.rows[0].cells
        hdr_cells[0].text = "Algorithm"
        hdr_cells[1].text = "Type"
        hdr_cells[2].text = "Security Category"
        
        row_cells = table.add_row().cells
        row_cells[0].text = "CRYSTALS-Kyber"
        row_cells[1].text = "Lattice-based KEM"
        row_cells[2].text = "General Encryption"

        row_cells2 = table.add_row().cells
        row_cells2[0].text = "CRYSTALS-Dilithium"
        row_cells2[1].text = "Lattice-based Signature"
        row_cells2[2].text = "Digital Signatures"

        docx_path = DOCS_DIR / "sample_quantum_computing.docx"
        doc.save(str(docx_path))
        print(f"Generated DOCX: {docx_path}")
    except Exception as e:
        print(f"Could not generate DOCX: {e}")


def generate_sample_image():
    """Generates a clean newspaper/article style PNG image with clear text for OCR testing."""
    try:
        width, height = 900, 600
        img = Image.new("RGB", (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)

        # Draw header banner
        draw.rectangle([20, 20, width - 20, 75], fill=(30, 41, 59))
        draw.text((40, 32), "THE ACADEMIC NLP GAZETTE - SPECIAL EDITION", fill=(255, 255, 255))

        # Headline
        draw.text((40, 95), "ARTIFICIAL INTELLIGENCE IN EDUCATION", fill=(15, 23, 42))

        # Body text simulation
        lines = [
            "Natural Language Processing (NLP) is revolutionizing higher education across the globe.",
            "Intelligent tutoring systems and automated text summarization empower students to digest",
            "scholarly textbooks and research articles with enhanced speed and conceptual clarity.",
            "Semantic analysis models provide real-time formative feedback on analytical student essays,",
            "while neural machine translation fosters cross-lingual academic collaboration across nations.",
            "Educators and researchers emphasize that AI tools must be transparent and explainable.",
        ]
        y = 150
        for line in lines:
            draw.text((40, y), line, fill=(51, 65, 85))
            y += 36

        # Draw decorative separator lines
        draw.line([(40, y + 20), (width - 40, y + 20)], fill=(203, 213, 225), width=2)
        draw.text((40, y + 35), "Key Topics: Tokenization, Lemmatization, TF-IDF Scoring, Transformers", fill=(99, 102, 241))

        img_path = IMAGES_DIR / "sample_newspaper.png"
        img.save(str(img_path))
        print(f"Generated Image: {img_path}")
    except Exception as e:
        print(f"Could not generate Image: {e}")


def generate_sample_wav():
    """Generates a valid test WAV audio file."""
    try:
        wav_path = AUDIO_DIR / "sample_audio.wav"
        sample_rate = 16000
        duration = 3.0  # 3 seconds
        num_samples = int(sample_rate * duration)
        
        with wave.open(str(wav_path), "w") as wav_file:
            wav_file.setnchannels(1)      # Mono
            wav_file.setsampwidth(2)      # 16-bit
            wav_file.setframerate(sample_rate)
            
            # Generate modulated harmonic acoustic tone for speech testing
            for i in range(num_samples):
                t = float(i) / sample_rate
                # 440Hz + 880Hz envelope
                val = 0.5 * math.sin(2.0 * math.pi * 440.0 * t) * math.exp(-t * 0.5)
                sample = int(val * 32767.0)
                data = struct.pack("<h", sample)
                wav_file.writeframesraw(data)
                
        print(f"Generated WAV: {wav_path}")
    except Exception as e:
        print(f"Could not generate WAV: {e}")


def generate_sample_pdf():
    """Generates sample PDF file."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        pdf_path = DOCS_DIR / "sample_renewable_energy.pdf"
        doc = SimpleDocTemplate(str(pdf_path), pagesize=letter)
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "Title",
            parent=styles["Heading1"],
            fontSize=18,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=10,
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=11,
            leading=16,
            textColor=colors.HexColor("#334155"),
            spaceAfter=12,
        )

        story = [
            Paragraph("Renewable Energy Systems and Grid Modernization", title_style),
            Spacer(1, 10),
            Paragraph(
                "The global transition toward sustainable energy systems requires unprecedented modernization of electric grids. "
                "Photovoltaic solar arrays and offshore wind farms generate variable power that depends on atmospheric conditions. "
                "Consequently, artificial intelligence algorithms are deployed to forecast solar irradiance and wind velocity hours in advance.",
                body_style,
            ),
            Paragraph(
                "Smart grid management platforms leverage machine learning to optimize battery storage dispatch and prevent grid congestion. "
                "Decentralized microgrids provide localized resilience during extreme weather events, ensuring uninterruptible power supply for hospitals and emergency infrastructure.",
                body_style,
            ),
            Paragraph(
                "Integrating deep learning with power systems engineering guarantees reliable, zero-carbon electricity for future generations.",
                body_style,
            ),
        ]
        doc.build(story)
        print(f"Generated PDF: {pdf_path}")
    except Exception as e:
        print(f"Could not generate PDF: {e}")


if __name__ == "__main__":
    generate_sample_docx()
    generate_sample_image()
    generate_sample_wav()
    generate_sample_pdf()
