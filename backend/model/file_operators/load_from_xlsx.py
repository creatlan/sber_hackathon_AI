from io import BytesIO

import openpyxl


class LoadFromExcel:
    def __init__(self, file_content: bytes):
        # Инициализация с переданным содержимым файла
        self.file_content = file_content
        self.wb = None
        self.sheet = None

    def load_file(self):
        # Преобразуем содержимое в BytesIO и загружаем Excel-файл
        file_like = BytesIO(self.file_content)
        self.wb = openpyxl.load_workbook(file_like)
        self.sheet = self.wb.active

    def get_rows(self, num_rows: int = 5):
        # Получаем первые несколько строк (по умолчанию 5)
        rows = []
        if self.sheet:
            for row in self.sheet.iter_rows(min_row=1, max_row=num_rows, values_only=True):
                rows.append(row)
        return rows