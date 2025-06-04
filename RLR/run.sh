python wvc_random_generator.py 15 --output_file dataset/random_generator/random_data.json
python wvc.py dataset/random_generator/random_data.json --mu 0.9 --max-rounds 10 > output.txt
python validation.py dataset/random_generator/random_data.json output.txt