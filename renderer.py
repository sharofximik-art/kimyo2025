# renderer.py

import os
import logging
from fpdf import FPDF
from fpdf.errors import FPDFException
import matplotlib.pyplot as plt
from config import WATERMARK_TEXT

logger = logging.getLogger(__name__)

# Bu funksiyalar AI orqali masala yechish uchun kerak bo'lishi mumkin
try:
    from rdkit import Chem
    from rdkit.Chem.Draw import MolToImage
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False
    logger.warning("RDKit kutubxonasi topilmadi. Molekula chizish funksiyasi ishlamaydi.")

def render_text_as_image(text: str, file_path: str):
    """Matndagi LaTeX qismini rasmga aylantiradi."""
    try:
        clean_text = text.strip()
        fig, ax = plt.subplots(figsize=(8, 1.5), dpi=200, facecolor='white')
        ax.text(0, 0.5, f'${clean_text}$', size=16, va='center', ma='left')
        ax.axis('off')
        plt.savefig(file_path, bbox_inches='tight', pad_inches=0.2)
        plt.close(fig)
        return True
    except Exception as e:
        logger.error(f"LaTeX'ni rasmga o'girishda xatolik: {e}")
        return False

def render_molecule_to_image(smiles: str, file_path: str):
    """SMILES kodidan molekula rasmini yaratadi."""
    if not RDKIT_AVAILABLE:
        return False
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None: return False
        img = MolToImage(mol, size=(400, 400))
        img.save(file_path)
        return True
    except Exception as e:
        logger.error(f"Molekulani chizishda xatolik: {e}")
        return False
# --- AI uchun funksiyalar tugadi ---


class PDF(FPDF):
    """
    Himoya belgisi (watermark) va nusxalashdan himoya funksiyalariga ega
    maxsus PDF klassi.
    """
    def __init__(self, orientation='P', unit='mm', format='A4', title=''):
        super().__init__(orientation, unit, format)
        self.set_auto_page_break(auto=True, margin=15)
        self.title_text = title
        try:
            # Bu fayllar loyiha papkasida bo'lishi kerak
            self.add_font('DejaVu', '', 'DejaVuSans.ttf', uni=True)
            self.add_font('DejaVu', 'B', 'DejaVuSans-Bold.ttf', uni=True)
            self.font_family = 'DejaVu'
        except (RuntimeError, FPDFException):
            logger.warning("DejaVu shrifti topilmadi. Standart shrift ishlatiladi.")
            self.font_family = 'Arial'

    def add_watermark(self):
        """Har bir sahifaga himoya belgisini qo'shadi."""
        self.set_font('Helvetica', 'B', 50)
        self.set_text_color(230, 230, 230) # Juda och kulrang
        self.rotate(45, x=self.w / 2, y=self.h / 2)
        text_width = self.get_string_width(WATERMARK_TEXT)
        self.text(x=(self.w - text_width) / 2, y=self.h / 2, txt=WATERMARK_TEXT)
        self.rotate(0)
        self.set_text_color(0, 0, 0) # Asosiy matn uchun qora rangga qaytarish

    def header(self):
        """Har bir sahifaning yuqori qismi (sarlavha)."""
        self.add_watermark()
        self.set_font(self.font_family, 'B', 14)
        self.cell(0, 10, self.title_text, 0, 1, 'C')
        self.ln(5)

    def footer(self):
        """Har bir sahifaning pastki qismi."""
        self.set_y(-15)
        self.set_font(self.font_family, 'I', 8)
        self.cell(0, 10, f'Sahifa {self.page_no()}', 0, 0, 'C')
        self.cell(0, 10, f'@{WATERMARK_TEXT} uchun maxsus', 0, 0, 'R')

def generate_pdf_from_questions(questions: list, file_path: str, title: str, show_answers: bool = False):
    """
    Savollar ro'yxatidan himoyalangan PDF fayl yaratadi.
    show_answers=True bo'lsa, kalitlar faylini yaratadi.
    """
    pdf = PDF(title=title)
    pdf.add_page()

    if not show_answers:
        # Savollar faylini yaratish
        for i, q_data in enumerate(questions):
            pdf.set_font(pdf.font_family, 'B', 11)
            # Savol matnini olish, 'full_text' kaliti bo'lishi shart
            question_text = q_data.get('full_text', 'Savol matni topilmadi')
            pdf.multi_cell(0, 6, f"{i+1}. {question_text}")
            pdf.ln(4)
    else:
        # Kalitlar faylini yaratish
        pdf.set_font(pdf.font_family, 'B', 14)
        pdf.cell(0, 10, "JAVOBLAR KALITI", 0, 1, 'C')
        pdf.ln(5)
        pdf.set_font(pdf.font_family, '', 12)
        
        answer_lines = []
        current_line = ""
        for i, q_data in enumerate(questions):
            answer = f"{i+1}-{q_data.get('answer', '?')};  "
            if len(current_line) + len(answer) > 80:
                answer_lines.append(current_line)
                current_line = answer
            else:
                current_line += answer
        if current_line:
            answer_lines.append(current_line)

        for line in answer_lines:
            pdf.cell(0, 8, line, 0, 1, 'L')

    # Nusxalashdan himoyalash (tahrirlash va nusxalashni taqiqlash)
    pdf.set_protection(permissions=("print", "high_res_print"))
    pdf.output(file_path)
    logger.info(f"'{file_path}' nomli himoyalangan PDF fayl yaratildi.")
