#!/usr/bin/env python3
import pandas as pd
from fpdf import FPDF
import os
import sys
from PIL import Image
import traceback


class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Rapport de Détection d\'Objets', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def object_entry(self, data, base_image_dir):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, f"Objet détecté : {data.get('ObjectName', 'N/A')}", 0, 1, 'L')

        self.set_font('Arial', '', 10)
        self.cell(0, 7, f"Confiance : {data.get('Confidence', 0.0):.2f}", 0, 1, 'L')
        self.cell(0, 7, f"Premier repérage (approx) : {data.get('Timestamp', 'N/A')}", 0, 1, 'L')

        relative_image_path = data.get('ImagePath', '')
        full_image_path = ""

        if relative_image_path:
             full_image_path = os.path.join(base_image_dir, relative_image_path)

        if full_image_path and os.path.exists(full_image_path):
            try:
                with Image.open(full_image_path) as img:
                     width_px, height_px = img.size
                     aspect_ratio = height_px / width_px

                pdf_display_width_mm = 60
                pdf_display_height_mm = pdf_display_width_mm * aspect_ratio
                remaining_height = self.page_break_trigger - self.get_y()

                if remaining_height < pdf_display_height_mm + 10:
                     self.add_page()


                x_position = self.get_x()
                y_position = self.get_y()

                self.image(full_image_path, x=x_position, y=y_position, w=pdf_display_width_mm, h=0)
                self.set_y(y_position + pdf_display_height_mm + 5) 

            except Exception as img_e:
                traceback.print_exc()
                self.set_font('Arial', 'I', 8)
                self.cell(0, 7, f"Erreur lors de l'ajout de l'image : {img_e}", 0, 1, 'L')
                self.set_font('Arial', '', 10)

        else:
            self.set_font('Arial', 'I', 8)
            msg_path = relative_image_path if relative_image_path else "Aucun chemin d'image enregistré"
            self.cell(0, 7, f"Image non disponible ou introuvable : {msg_path}", 0, 1, 'L')
            self.set_font('Arial', '', 10)

        self.ln(10)


def generate_pdf_report(csv_filename, pdf_filename):

    if not os.path.exists(csv_filename):
        return

    try:
        df = pd.read_csv(csv_filename)

    except Exception as e:
        traceback.print_exc()
        return

    csv_directory = os.path.dirname(csv_filename)

    pdf = PDF('P', 'mm', 'A4')
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    for index, row in df.iterrows():
        pdf.object_entry(row.to_dict(), csv_directory)

    try:
        pdf.output(pdf_filename)
        print(f"Rapport PDF généré avec succès : {pdf_filename}")
    except Exception as e:
        print(f"Erreur lors de la sauvegarde du fichier PDF '{pdf_filename}' : {e}")
        traceback.print_exc()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        input_csv_path_arg = sys.argv[1]
        if os.path.exists(input_csv_path_arg):
            output_pdf_path = os.path.splitext(input_csv_path_arg)[0] + ".pdf"
            generate_pdf_report(input_csv_path_arg, output_pdf_path)
        else:
            pass
    else:
        pass