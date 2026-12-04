import pandas as pd

OLD_TO_NEW_LETTER = {
    '1': 'a',  '2': 'b',  '3': 'c',  '4': 'd',  '5': 'e',
    '6': 'f',  '7': 'g',  '8': 'h',  '9': 'i',  '10': 'j',
    '11': 'k', '12': 'm', '13': 'n',
    '15': 'r', '16': 't', '17': 'v',
}

def convert_old_id(old_id):
    parts = old_id.split(".")
    new = OLD_TO_NEW_LETTER[parts[0]]          # first number -> letter (via mapping)
    if len(parts) > 1:
        new += parts[1]                        # second number stays a number
    if len(parts) > 2:
        new += OLD_TO_NEW_LETTER[parts[2]]     # third number -> letter (via mapping)
    return new
