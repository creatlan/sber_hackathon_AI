import pandas as pd
import openpyxl


class FileReader:
    def __init__(self, file_path):
        self.file_path = file_path

    def get_data(self):
        df = pd.read_excel(self.file_path)
        for index, row in df.iterrows():
            data = {col: row[col] for col in df.columns}
            yield data


file_path = "/Users/arthur/PycharmProjects/Track_1_Search_for_identical_products-CyberOS/backend/catalogs/Systeme_Electric.xlsx"
# FileReader(file_path).get_data()

for data in FileReader(file_path).get_data():
    print(data)
    break
