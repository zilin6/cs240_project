import json
import sys
import argparse

def parse_input_sets(file_path):

    S_set = set()
    
    try:
        with open(file_path, 'r') as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('\t', 1)
                if len(parts) != 2:
                    continue
                set_id, json_data = parts
                try:
                    data = json.loads(json_data)
                    elements = set(data.get('elements', []))
                    S_set.update(elements)
                except json.JSONDecodeError:
                    print(f"Error: {line}")
                    continue
    except FileNotFoundError:
        print(f"Error: File '{file_path}' Not Exist")
        sys.exit(1)
    except Exception as e:
        print(f"Error: Reading File '{file_path}' Error: {e}")
        sys.exit(1)
    
    return S_set

def parse_set_cover(file_path):
    set_cover = set()
    
    try:
        with open(file_path, 'r') as file:
            first_line = file.readline().strip()
            elements = first_line[1:-1].replace("'", "").replace('"', '').split(',')
            set_cover = {elem.strip() for elem in elements if elem.strip()}
    except FileNotFoundError:
        print(f"Error: File '{file_path}' Not Exist")
        sys.exit(1)
    except Exception as e:
        print(f"Error: Reading File '{file_path}' Error: {e}")
        sys.exit(1)
    
    return set_cover

def verify_set_cover(input_set, set_cover):
    if not any(item in set_cover for item in input_set):
        return False
    return True

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('set', type=str, help="Input set file")
    parser.add_argument('result', type=str, help="Output set cover file")
    args = parser.parse_args()
    
    input_file = args.set
    cover_file = args.result
    
    input_set = parse_input_sets(input_file)
    set_cover = parse_set_cover(cover_file)
    is_valid = verify_set_cover(input_set, set_cover)
    
    if is_valid:
        print("Pass")
    else:
        print("Fail")

if __name__ == "__main__":
    main()