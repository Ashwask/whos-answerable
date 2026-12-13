import sys,openpyxl
wb=openpyxl.load_workbook(sys.argv[1],read_only=True,data_only=True)
for ws in wb.worksheets:
    print('== sheet',ws.title,ws.max_row,ws.max_column)
    for i,row in enumerate(ws.iter_rows(values_only=True)):
        if i>=int(sys.argv[2]): break
        print([v for v in row if v is not None][:12])
