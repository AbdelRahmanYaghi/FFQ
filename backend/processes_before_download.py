import json
import io
import xlsxwriter
import math

food_stats = json.load(open("food_stats.json", encoding='utf-8'))
portions = json.load(open("portions.json", encoding='utf-8'))

ultraprocessed_foods = json.load(open("ultraprocessed_foods.json", encoding='utf-8'))
ultraprocessed_foods_ids = [id for id, data in ultraprocessed_foods.items() if data['ultraprocessed']]

FREQ_MAP = {
    "Per day": 1,
    "Per week": 7,
    "Per Month": 30,
}

def process_df_before_download(rows: list[dict]):
    ultraprocessed_foods_stats_sum: dict[str, float] = {}
    empty_template_row = {f"{stat_name}_day":0 for stat_name in food_stats[list(food_stats.keys())[0]].keys()}
    for row in rows:
        current_food_item_stats = food_stats.get(row['food_id'])
        if not current_food_item_stats:
            raise IndexError(f"Item with ID {row['food_id']} not found")
        if row['selected_portion_size'] is None or row['selected_portion_size'] == "":
            row.update(empty_template_row)                
            continue

        gram_per_portion = float(portions[row['food_id']]['portions'][row['selected_portion_size']])
        row.update({"gm_p": gram_per_portion})

        if row['frequency'] == "Never":
            portions_per_day = 0
        else:    
            portions_per_day = round((row['number_of_portions'] * row['frequency_count']) / FREQ_MAP[row['frequency']], 3)
        row.update({"p_day": portions_per_day})

        grams_per_day = round(gram_per_portion * portions_per_day, 3)
        row.update({"gm_day": grams_per_day})

        for stat_name, stat_value in current_food_item_stats.items():
            current_stat = round((stat_value/100) * grams_per_day, 3)
            row.update({stat_name: stat_value, f"{stat_name}_day": current_stat})

            if row['food_id'] in ultraprocessed_foods_ids:
                if f'{stat_name}_day' not in ultraprocessed_foods_stats_sum: 
                    ultraprocessed_foods_stats_sum[f'{stat_name}_day'] = current_stat
                else:
                    ultraprocessed_foods_stats_sum[f'{stat_name}_day'] += current_stat


def rows_to_workbook(rows: list[dict], pid: str) -> tuple[xlsxwriter.Workbook, io.BytesIO]:

    # Add participoant id
    for row in rows:
        row['ID'] = pid

    buf = io.BytesIO()
    workbook = xlsxwriter.Workbook(buf, {"in_memory": True})
    worksheet = workbook.add_worksheet()
    worksheet.freeze_panes(1, 0)
    worksheet.autofit()

    bold = workbook.add_format({"bold": True})
    text_type = workbook.add_format({'num_format': '@'})

    if not rows:
        workbook.close()
        buf.seek(0)
        return workbook, buf

    headers = ["ID"] + [i for i in rows[0] if i != "ID"]
    for col_num, header in enumerate(headers):
        worksheet.write(0, col_num, header, bold)
        
        if header == 'food_id':
            worksheet.set_column(col_num, col_num, 7, text_type)

        elif header == 'name':
            worksheet.set_column(col_num, col_num, 40, text_type)

    for row_num, row in enumerate(rows, start=1):
        if row.get('name') is None:
            continue

        for col_num, key in enumerate(headers):
            value = row.get(key)
            if isinstance(value, list):
                value = json.dumps(value, ensure_ascii=False)
            elif isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
                value = ""
            worksheet.write(row_num, col_num, value)

    workbook.close()
    buf.seek(0)
    return workbook, buf
