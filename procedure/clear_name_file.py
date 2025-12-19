from config import bad_symbol


def clear_name_file(name_file):
    name_file = filter(lambda i: i not in bad_symbol, name_file)
    return "".join(name_file)
