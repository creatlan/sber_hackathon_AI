from io import BytesIO

import openpyxl


import openpyxl
from io import BytesIO
import pandas as pd

class LoadFromExcel:
    def __init__(self, file_content: bytes):
        self.file_content = file_content
        self.wb = None
        self.sheet = None
        self.headers = None

    def load_file(self):
        file_like = BytesIO(self.file_content)
        self.wb = openpyxl.load_workbook(file_like)
        self.sheet = self.wb.active
        # Сохраняем заголовки
        self.headers = [cell.value for cell in next(self.sheet.iter_rows(min_row=1, max_row=1))]

    def get_rows(self, num_rows: int = 5):
        rows = []
        if self.sheet:
            for row in self.sheet.iter_rows(min_row=2, max_row=num_rows+1, values_only=True):
                rows.append(row)
        return rows

    def get_data(self):
        if self.sheet:
            data = list(self.sheet.values)
            df = pd.DataFrame(data[1:], columns=data[0])
            return df
        else:
            return pd.DataFrame()

    def __iter__(self):
        if not self.sheet:
            return
        for row in self.sheet.iter_rows(min_row=2, values_only=True):
            yield {self.headers[i]: row[i] for i in range(len(self.headers))}
