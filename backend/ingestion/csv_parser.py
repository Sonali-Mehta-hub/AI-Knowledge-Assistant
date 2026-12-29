from pathlib import Path
import pandas as pd


def parse_csv(file_path):
    file_path = Path(file_path)

    dataframe = pd.read_csv(file_path)

    records = []

    for index, row in dataframe.iterrows():

        row_content = []

        for column, value in row.items():
            row_content.append(f"{column}: {value}")

        text = "\n".join(row_content)

        records.append(
            {
                "text": text,
                "metadata": {
                    "source": file_path.name,
                    "file_type": "csv",
                    "section": None,
                    "page": None,
                    "row": index + 2,
                    "columns": list(dataframe.columns),
                },
            }
        )

    return records
