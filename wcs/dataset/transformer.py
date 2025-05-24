import json
from collections import defaultdict
import sys

def parse_reviews(file_path):
    reviews = []
    current_review = {}
    
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
        for line in file:
            line = line.strip()
            if not line:
                if current_review:
                    if all(key in current_review for key in ['product/productId', 'review/helpfulness', 'review/score', 'review/time']):
                        reviews.append(current_review)
                    current_review = {}
                continue
            if line.startswith(('product/productId:', 'review/helpfulness:', 'review/score:', 'review/time:')):
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()

                if key == 'review/helpfulness':
                    if value == '0/0':
                        value = '0.5'
                    else:
                        try:
                            num, denom = value.split('/')
                            value = f"{float(num)/float(denom):.2f}"
                        except:
                            value = '0.5'
                current_review[key] = value
                
    if current_review and all(key in current_review for key in ['product/productId', 'review/helpfulness', 'review/score', 'review/time']):
        reviews.append(current_review)
        
    return reviews

def convert_to_set_cover(reviews):
    time_groups = defaultdict(lambda: {'elements': set(), 'weight': 0.0})
    
    for review in reviews:
        product_id = review['product/productId']
        score = float(review['review/score'])
        help_value = float(review['review/helpfulness'])
        weight_contribution = 1.0 / (score * (help_value + 1))
        time_str = review['review/time']
        time_groups[time_str]['elements'].add(product_id)
        time_groups[time_str]['weight'] += round(weight_contribution, 4)
        
    result = {}
    for i, (time_str, group) in enumerate(time_groups.items(), 1):
        result[f"S{i}"] = {
            'elements': list(group['elements']),
            'weight': round(group['weight'], 2)  # 最终权重保留两位小数
        }
        
    return result

def format_as_tab_separated(set_cover_data):
    formatted_lines = []
    for key, value in set_cover_data.items():
        value_str = json.dumps(value, separators=(',', ':'))
        formatted_lines.append(f'{key}\t{value_str}')
    return '\n'.join(formatted_lines)

def main():    
    input_file = "D:/Shanghaitech/2025Spring/CS240/Project/cs240_project/wcs/dataset/finefoods_original/test.txt"
    
    try:
        reviews = parse_reviews(input_file)
        set_cover_data = convert_to_set_cover(reviews)
        formatted_output = format_as_tab_separated(set_cover_data)
        output_file = 'D:/Shanghaitech/2025Spring/CS240/Project/cs240_project/wcs/dataset/foodreview_generate/foodreview_data.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(formatted_output)
        
        print(f"Successfully Handle {len(reviews)} reviews, generate {len(set_cover_data)} set")
        print(f"Transformation Complete, Results Saved in {output_file}")
        
    except Exception as e:
        print(f"Transformation Interrupt, Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()