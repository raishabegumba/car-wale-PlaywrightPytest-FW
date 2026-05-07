import os
import logging
from typing import List, Any
import openpyxl
from utilities.LogUtil import Logger

log = Logger(__name__, logging.INFO)

def get_data(sheetName: str) -> List[List[Any]]:
    """
    Read test data from Excel sheet and return as list of lists
    
    Args:
        sheetName: Name of the Excel sheet to read
        
    Returns:
        List of lists containing test data
        
    Raises:
        FileNotFoundError: If Excel file doesn't exist
        KeyError: If sheet name doesn't exist
        Exception: For other errors during data reading
    """
    try:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        EXCEL_PATH = os.path.join(BASE_DIR, "..", "excel", "testdata.xlsx")
        
        if not os.path.exists(EXCEL_PATH):
            raise FileNotFoundError(f"Excel file not found at: {EXCEL_PATH}")
        
        workbook = openpyxl.load_workbook(EXCEL_PATH, read_only=True, data_only=True)
        
        if sheetName not in workbook.sheetnames:
            raise KeyError(f"Sheet '{sheetName}' not found in Excel file")
        
        sheet = workbook[sheetName]
        totalrows = sheet.max_row
        totalcols = sheet.max_column
        
        if totalrows < 2:
            log.logger.warning(f"Sheet '{sheetName}' has no data rows (only {totalrows} rows)")
            return []
        
        mainList = []
        
        for i in range(2, totalrows + 1):
            dataList = []
            row_has_data = False
            
            for j in range(1, totalcols + 1):
                data = sheet.cell(row=i, column=j).value
                dataList.append(data)
                if data is not None:
                    row_has_data = True
            
            if row_has_data:
                mainList.append(dataList)
        
        workbook.close()
        log.logger.info(f"Successfully read {len(mainList)} data rows from sheet '{sheetName}'")
        return mainList
        
    except Exception as e:
        log.logger.error(f"Error reading data from sheet '{sheetName}': {str(e)}")
        raise
